# SPDX-License-Identifier: GPL-3.0-only
"""Validate a reference catalog and build its offline browser."""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
from pathlib import Path
from urllib.parse import urlparse

from contracts import load_bundle
from contract_projection import validate_projection

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS, CONTRACT_REGISTRY, CONTRACT_LOCK = load_bundle(ROOT)


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(values, context):
    require(len(values) == len(set(values)), f'Duplicate {context}')


def validate_parameters(parameters, sources):
    result = CONTRACTS.validate_parameters(parameters, sources)
    require(result['valid'], '\n'.join(result['errors']))


def source_ids(record):
    sources = record['sources']
    if isinstance(sources, dict):
        return set(sources)
    unique([s['id'] for s in sources], 'source ID')
    return {s['id'] for s in sources}


def validate(records, registry, kind):
    require(registry['schema_version'] == 1, 'Unsupported registry version')
    capability_ids = [c['id'] for c in registry['capabilities']]
    unique(capability_ids, 'capability ID')
    known = set(capability_ids)
    unique([r['id'] for r in records], 'record ID')
    for record in records:
        require(record['title'].strip(), 'Record needs a title')
        require('/' not in record['id'] and '\\' not in record['id'] and '..' not in record['id'], 'Unsafe record ID')
        sources = source_ids(record)
        source_list = record['sources'].values() if isinstance(record['sources'], dict) else record['sources']
        for source in source_list:
            require(urlparse(source['url']).scheme == 'https', 'Source must have an HTTPS URL')
            if source.get('sha256'):
                require(len(source['sha256']) == 64 and all(c in '0123456789abcdef' for c in source['sha256']), 'Invalid source hash')
        if kind == 'boards':
            require(record['evidence_status'] == 'source-reviewed', 'Board qualification status requires separate evidence model')
            connector = record['connector']
            pins = connector['pins']
            numbers = [p['pin'] for p in pins]
            unique(numbers, 'pin number')
            require(set(numbers) == set(range(1, connector['positions'] + 1)), 'Incomplete connector position map')
            require(connector.get('orientation'), 'Missing connector orientation status')
            groups = record.get('capability_groups', [])
            unique([g['id'] for g in groups], 'group ID')
            for group in groups:
                require(group['capability'] in known, 'Unknown group capability')
                require(group['pins'] and set(group['pins']) <= set(numbers), 'Invalid group members')
                require(group['conditions'] and set(group['source_ids']) <= sources, 'Invalid group conditions or source')
            for pin in pins:
                require(pin['capabilities'] and set(pin['capabilities']) <= known, 'Unknown pin capability')
                require(pin.get('fact') and pin.get('evidence'), 'Pin needs evidence and explanation')
                require(all(e['source'] in sources and e['locator'] for e in pin['evidence']), 'Unknown pin source or missing locator')
                validate_parameters(pin['parameters'], sources)
        else:
            require(record['status'] == 'candidate', 'Equipment qualification requires separate evidence model')
            require(record['requirements'], 'Equipment needs at least one connection role')
            for requirement in record['requirements']:
                require(requirement['capability'] in known, 'Unknown equipment capability')
                require(requirement['role'], 'Missing connection role')
                validate_parameters(requirement['parameters'], sources)
        if 'capability_contract' in record:
            result = CONTRACTS.validate_contract(record['capability_contract'], registry, sources)
            require(result['valid'], record['id'] + '\n' + '\n'.join(result['errors']))
            validate_projection(record, kind)


def render_pinouts(records, registry, standards):
    lock = load(ROOT / 'tools/standards.json')
    commit = subprocess.check_output(['git', '-C', str(standards), 'rev-parse', 'HEAD'], text=True).strip()
    require(commit == lock['commit'], 'Renderer checkout differs from pinned commit')
    renderer_path = standards / lock['renderer']
    relative_path = lock['renderer']
    changed = subprocess.check_output(['git', '-C', str(standards), 'status', '--porcelain', '--', relative_path], text=True).strip()
    require(not changed, 'Renderer source has local changes')
    spec = importlib.util.spec_from_file_location('pinout_renderer', renderer_path)
    renderer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(renderer)
    definitions = {c['id']: c for c in registry['capabilities']}
    colors = {'power': '#527ca1', 'analog': '#855cb2', 'input': '#1b8c82', 'output': '#b87822', 'communications': '#497cad', 'special': '#717f8b', 'group': '#855cb2'}
    outputs = {}
    for board in records:
        capabilities = []
        pins = []
        for pin in board['connector']['pins']:
            aliases = []
            for cid in pin['capabilities']:
                definition = definitions[cid]
                alias = f'{cid}@{pin["pin"]}'
                aliases.append(alias)
                values = [f'{p["value"]} {p["unit"]} {p["kind"]}' for p in pin['parameters'] if p['value'] is not None]
                source = board['sources'][pin['evidence'][0]['source']]['url']
                capabilities.append(dict(id=alias, label=definition['label'], short_label=definition['label'], category=definition['category'], rating=' / '.join(values) or 'limits unknown', color=colors[definition['category']], srs=source, requirements=[]))
            pins.append(dict(number=str(pin['pin']), name=pin['label'], capabilities=aliases))
        manifest = dict(title=board['title'], subtitle='Source-reviewed allocation. Electrical qualification and connector viewing face remain open.', views=['ordered'], connectors=[dict(id=board['connector']['id'], label=board['connector']['type'], columns=2, pins=pins)])
        statuses = {c['id']: dict(status='documented', requirements=[], missing=[], waived=[]) for c in capabilities}
        view, config = renderer.resolve_views(manifest)[0]
        svg = renderer.render_view_svg(view, config, capabilities, manifest, statuses, True, include_key=False)
        outputs[f'pinouts/{board["id"]}.svg'] = svg
    return outputs


def build_outputs(records, registry, kind, standards=None):
    payload = json.dumps(dict(kind=kind, records=records, capabilities=registry['capabilities'], contracts={key: CONTRACT_LOCK[key] for key in ['version', 'repository', 'commit']}), ensure_ascii=False).replace('<', '\\u003c')
    template = (ROOT / 'tools/browser.html').read_text(encoding='utf-8')
    outputs = {'index.html': template.replace('__CATALOG_DATA__', payload)}
    if kind == 'boards':
        require(standards is not None, 'Board generation needs --standards checkout')
        outputs.update(render_pinouts(records, registry, standards))
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--validate-only', action='store_true')
    parser.add_argument('--standards', type=Path)
    args = parser.parse_args()
    kind = 'boards' if (ROOT / 'data/boards.json').exists() else 'equipment'
    data = load(ROOT / f'data/{kind}.json')
    require(data['schema_version'] == 1, 'Unsupported catalog version')
    registry = CONTRACT_REGISTRY
    if 'contracts_schema_version' in data:
        require(type(data['contracts_schema_version']) is int and data['contracts_schema_version'] == 1, 'Unsupported catalog contracts version')
        require(all('capability_contract' in record for record in data['records']), 'Missing migrated capability contract')
    validate(data['records'], registry, kind)
    if not args.validate_only:
        outputs = build_outputs(data['records'], registry, kind, args.standards)
        for relative, content in outputs.items():
            target = ROOT / 'site' / relative
            if args.check:
                require(target.exists() and target.read_text(encoding='utf-8') == content, f'Stale generated file {relative}')
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding='utf-8', newline='\n')
    print(f'Validated {len(data["records"])} {kind} records')


if __name__ == '__main__':
    main()
