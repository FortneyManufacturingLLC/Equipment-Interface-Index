# SPDX-License-Identifier: GPL-3.0-only
"""Exercise the locked shared contracts through the index's normal entry points."""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import catalog
import contract_query
from contracts import load_bundle


class ContractIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.kind = 'boards' if (catalog.ROOT / 'data/boards.json').exists() else 'equipment'
        self.data_path = catalog.ROOT / f'data/{self.kind}.json'
        self.records = catalog.load(self.data_path)['records']

    def test_all_current_records_use_the_locked_contract(self):
        for record in self.records:
            with self.subTest(record=record['id']):
                result = catalog.CONTRACTS.validate_contract(record['capability_contract'], catalog.CONTRACT_REGISTRY, catalog.source_ids(record))
                self.assertTrue(result['valid'], result['errors'])

    def test_dangling_profile_is_rejected_by_catalog_validation(self):
        self.records[0]['capability_contract']['operating_profiles'][0]['offer_ids'].append('missing-offer')
        with self.assertRaisesRegex(ValueError, 'dangling references'):
            catalog.validate(self.records, catalog.CONTRACT_REGISTRY, self.kind)

    def test_unknown_claim_source_is_rejected(self):
        contract = self.records[0]['capability_contract']
        claim = (contract['offers'] or contract['requests'])[0]
        claim['source_ids'] = ['missing-source']
        with self.assertRaisesRegex(ValueError, 'unknown sources'):
            catalog.validate(self.records, catalog.CONTRACT_REGISTRY, self.kind)

    def test_shared_selection_rejects_exclusive_profiles(self):
        contract = copy.deepcopy(self.records[0]['capability_contract'])
        alternative = copy.deepcopy(contract['operating_profiles'][0])
        alternative['id'] = 'integration-alternative'
        contract['operating_profiles'].append(alternative)
        selected = [contract['operating_profiles'][0]['id'], alternative['id']]
        contract['constraints']['exclusive_sets'].append(dict(id='integration-exclusive', profile_ids=selected, max_selected=1))
        result = catalog.CONTRACTS.validate_contract(contract, catalog.CONTRACT_REGISTRY, catalog.source_ids(self.records[0]))
        self.assertTrue(result['valid'], result['errors'])
        self.assertEqual(catalog.CONTRACTS.validate_selection(contract, selected)['status'], 'invalid')

    def test_modified_registry_or_runtime_fails_integrity_check(self):
        for field in ['registry', 'runtime']:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                (root / 'reference').mkdir()
                shutil.copy2(catalog.ROOT / 'reference/contracts.lock.json', root / 'reference/contracts.lock.json')
                for entry in catalog.CONTRACT_LOCK['files']:
                    target = root / entry['path']
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(catalog.ROOT / entry['path'], target)
                target = root / catalog.CONTRACT_LOCK[field]
                target.write_bytes(target.read_bytes() + b'\n')
                with self.assertRaisesRegex(ValueError, 'differs from lock'):
                    load_bundle(root)

    def test_profile_query_entrypoint(self):
        record = self.records[0]
        profile = record['capability_contract']['operating_profiles'][0]['id']
        process = subprocess.run([sys.executable, str(catalog.ROOT / 'tools/contract_query.py'), 'select', str(self.data_path), record['id'], profile], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(process.stdout)['status'], 'valid')

    def test_mirrored_electrical_facts_cannot_drift(self):
        record = self.records[0]
        parameters = record['connector']['pins'][0]['parameters'] if self.kind == 'boards' else record['requirements'][0]['parameters']
        parameters[0]['value'] += 1
        with self.assertRaisesRegex(ValueError, 'contract differs from catalog observation'):
            catalog.validate(self.records, catalog.CONTRACT_REGISTRY, self.kind)

    def test_legacy_record_callers_remain_supported(self):
        for record in self.records:
            record.pop('capability_contract')
        catalog.validate(self.records, catalog.CONTRACT_REGISTRY, self.kind)

    def test_query_rejects_stale_mirrored_facts(self):
        record = self.records[0]
        parameters = record['connector']['pins'][0]['parameters'] if self.kind == 'boards' else record['requirements'][0]['parameters']
        parameters[0]['value'] += 1
        bundle = (catalog.CONTRACTS, catalog.CONTRACT_REGISTRY, catalog.CONTRACT_LOCK)
        with patch.object(contract_query, 'load_bundle', return_value=bundle), patch.object(Path, 'read_text', return_value=json.dumps(dict(records=self.records))):
            with self.assertRaisesRegex(ValueError, 'contract differs from catalog observation'):
                contract_query.read_contract(self.data_path, record['id'], *bundle[:2], catalog.CONTRACT_LOCK['commit'])


if __name__ == '__main__':
    unittest.main()
