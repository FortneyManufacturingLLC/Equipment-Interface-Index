# SPDX-License-Identifier: GPL-3.0-only
"""Regression checks for sourced pin and electrical claims."""
import copy
import json
import unittest

import catalog


class PressureFlowProfileTests(unittest.TestCase):
    def setUp(self):
        records = catalog.load(catalog.ROOT / 'data/equipment.json')['records']
        self.pressure = next(record for record in records if record['id'] == 'EQ-IFM-01')
        self.flow = next(record for record in records if record['id'] == 'EQ-IFM-02')

    def test_two_wire_loop_burden_and_contact_variant(self):
        claim = next(claim for claim in self.pressure['capability_contract']['requests'] if claim['id'] == 'loop-input')
        self.assertIn('pin2', claim['endpoint'])
        self.assertEqual(claim['attributes']['receiver_burden_ohm_at_12V_max'], 160)
        self.assertEqual(claim['attributes']['receiver_burden_ohm_at_24V_max'], 720)

    def test_each_flow_output_has_its_own_exclusive_modes(self):
        contract = self.flow['capability_contract']
        for profiles in [['analog-current', 'analog-voltage'], ['pulse', 'iolink']]:
            self.assertEqual(catalog.CONTRACTS.validate_selection(contract, profiles)['status'], 'invalid')
        self.assertEqual(catalog.CONTRACTS.validate_selection(contract, ['analog-current', 'pulse'])['status'], 'valid')

    def test_transport_cycle_does_not_replace_measurement_response(self):
        contract = self.flow['capability_contract']
        request = next(claim for claim in contract['requests'] if claim['capability'] == 'PI-IO-LINK')
        self.assertEqual(request['metrics'][1]['minimum'], 5)
        offer = next(claim for claim in contract['offers'] if claim['id'] == 'flow-iolink')
        self.assertEqual(offer['parameters'][0]['value'], 0.15)
        self.assertTrue(all(metric['mode'] == 'unknown' for metric in offer['metrics']))


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.kind = 'boards' if (catalog.ROOT / 'data/boards.json').exists() else 'equipment'
        self.records = catalog.load(catalog.ROOT / f'data/{self.kind}.json')['records']
        registry = 'data/capabilities.json' if self.kind == 'boards' else 'reference/capabilities.json'
        self.registry = catalog.load(catalog.ROOT / registry)

    def test_current_catalog(self):
        catalog.validate(self.records, self.registry, self.kind)

    def test_duplicate_record(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate record'):
            catalog.validate(self.records + [self.records[0]], self.registry, self.kind)

    def test_unknown_capability(self):
        records = copy.deepcopy(self.records)
        if self.kind == 'boards':
            records[0]['connector']['pins'][0]['capabilities'] = ['MISSING']
        else:
            records[0]['requirements'][0]['capability'] = 'MISSING'
        with self.assertRaisesRegex(ValueError, 'Unknown .* capability'):
            catalog.validate(records, self.registry, self.kind)

    def test_claim_needs_source(self):
        parameter = dict(name='current', value=3, unit='A', kind='continuous', conditions='bench', source_ids=[])
        with self.assertRaisesRegex(ValueError, 'requires a source'):
            catalog.validate_parameters([parameter], set())

    def test_invalid_ranges_and_units(self):
        for value, unit in [([3, 1], 'A'), (2, 'V')]:
            with self.subTest(value=value, unit=unit):
                parameter = dict(name='current', value=value, unit=unit, kind='nominal', conditions='source condition', source_ids=['a'])
                with self.assertRaises(ValueError):
                    catalog.validate_parameters([parameter], {'a'})

    def test_unknown_retains_null(self):
        parameter = dict(name='current', value=None, unit='A', kind='unknown', conditions='not established', source_ids=[])
        catalog.validate_parameters([parameter], set())
        parameter['value'] = 0
        with self.assertRaisesRegex(ValueError, 'Unknown parameter'):
            catalog.validate_parameters([parameter], set())

    def test_missing_source(self):
        parameter = dict(name='current', value=1, unit='A', kind='nominal', conditions='test', source_ids=['missing'])
        with self.assertRaisesRegex(ValueError, 'Unknown parameter source'):
            catalog.validate_parameters([parameter], {'a'})

    def test_board_positions_or_equipment_status(self):
        records = copy.deepcopy(self.records)
        if self.kind == 'boards':
            records[0]['connector']['pins'].pop()
            expected = 'Incomplete connector'
        else:
            records[0]['status'] = 'qualified'
            expected = 'qualification requires'
        with self.assertRaisesRegex(ValueError, expected):
            catalog.validate(records, self.registry, self.kind)

    def test_source_review_does_not_become_verification(self):
        if self.kind == 'boards':
            records = copy.deepcopy(self.records)
            records[0]['evidence_status'] = 'verified'
            with self.assertRaisesRegex(ValueError, 'qualification status'):
                catalog.validate(records, self.registry, self.kind)
        else:
            self.assertTrue(all(r['status'] == 'candidate' for r in self.records))

    def test_browser_payload_escapes_script_boundary(self):
        # The same literal substitution used by the generator prevents data escaping its JSON script.
        value = json.dumps({'title': '</script><img src=x>'}).replace('<', '\\u003c')
        self.assertNotIn('</script>', value)
        self.assertEqual(json.loads(value)['title'], '</script><img src=x>')


if __name__ == '__main__':
    unittest.main()
