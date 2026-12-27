# SPDX-License-Identifier: GPL-3.0-only
"""Keep mirrored contract observations consistent with the established catalog rows."""


def validate_projection(record, kind):
    contract = record['capability_contract']
    if kind == 'boards':
        expected = []
        for connector in [record['connector'], *record.get('auxiliary_connectors', [])]:
            for pin in connector['pins']:
                for capability in pin['capabilities']:
                    expected.append(dict(endpoint=f'{connector["id"]}.{pin["pin"]}', capability=capability, parameters=pin['parameters'], conditions=pin['fact']))
        for group in record.get('capability_groups', []):
            connector = group.get('connector', record['connector']['id'])
            expected.append(dict(endpoint=f'{connector}.group.{group["id"]}', capability=group['capability'], parameters=[], conditions=group['conditions'], attributes={'member_contacts': [f'{connector}.{pin}' for pin in group['pins']]}))
        claims = contract['offers']
    else:
        expected = [dict(endpoint=requirement['role'], capability=requirement['capability'], parameters=requirement['parameters']) for requirement in record['requirements']]
        claims = contract['requests']
    for observation in expected:
        if not any(all(claim.get(key) == value for key, value in observation.items()) for claim in claims):
            raise ValueError(f'{record["id"]} contract differs from catalog observation at {observation["endpoint"]} / {observation["capability"]}')
