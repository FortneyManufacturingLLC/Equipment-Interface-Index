# SPDX-License-Identifier: GPL-3.0-only
"""Check selected catalog profiles or compare provider offers to consumer requests."""
import argparse
import json
from pathlib import Path

from contracts import load_bundle
from contract_projection import validate_projection

ROOT = Path(__file__).resolve().parents[1]


def read_contract(path, record_id, runtime, registry, commit):
    path = Path(path).resolve()
    _, _, lock = load_bundle(path.parent.parent)
    if lock['commit'] != commit:
        raise ValueError('Comparison inputs use different Capability Contracts commits')
    data = json.loads(path.read_text(encoding='utf-8'))
    record = next((record for record in data['records'] if record['id'] == record_id), None)
    if record is None:
        raise ValueError(f'Unknown catalog record {record_id}')
    if 'capability_contract' not in record:
        raise ValueError(f'Record {record_id} requires contract migration')
    sources = set(record['sources']) if isinstance(record['sources'], dict) else {source['id'] for source in record['sources']}
    contract = record['capability_contract']
    validation = runtime.validate_contract(contract, registry, sources)
    if not validation['valid']:
        raise ValueError('\n'.join(validation['errors']))
    validate_projection(record, 'boards' if 'connector' in record else 'equipment')
    return contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    selection = commands.add_parser('select')
    selection.add_argument('catalog', type=Path)
    selection.add_argument('record')
    selection.add_argument('profiles', nargs='+')
    match = commands.add_parser('match')
    for side in ['provider', 'consumer']:
        match.add_argument(f'{side}_catalog', type=Path)
        match.add_argument(f'{side}_record')
        match.add_argument(f'{side}_profile')
    args = parser.parse_args()
    try:
        runtime, registry, lock = load_bundle(ROOT)
        if args.command == 'select':
            contract = read_contract(args.catalog, args.record, runtime, registry, lock['commit'])
            result = runtime.validate_selection(contract, args.profiles)
        else:
            provider = read_contract(args.provider_catalog, args.provider_record, runtime, registry, lock['commit'])
            consumer = read_contract(args.consumer_catalog, args.consumer_record, runtime, registry, lock['commit'])
            result = runtime.match_profiles(provider, args.provider_profile, consumer, args.consumer_profile, registry)
    except (ValueError, OSError, KeyError) as error:
        result = dict(status='invalid', reasons=[str(error)])
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result['status'] in ['valid', 'satisfied', 'requires-configuration'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
