# SPDX-License-Identifier: GPL-3.0-only
"""Load the exact offline Capability Contracts distribution pinned by this index."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path


def load_bundle(root):
    root = Path(root).resolve()
    lock = json.loads((root / 'reference/contracts.lock.json').read_text(encoding='utf-8'))
    if lock.get('schema_version') != 1:
        raise ValueError('Unsupported contracts lock version')
    commit = lock.get('commit', '')
    if len(commit) != 40 or any(c not in '0123456789abcdef' for c in commit):
        raise ValueError('Invalid contracts source commit')
    locked_paths = set()
    verified = {}
    for entry in lock['files']:
        relative = entry['path']
        path = (root / relative).resolve()
        if not path.is_relative_to(root) or relative in locked_paths:
            raise ValueError('Invalid or duplicate contracts snapshot path')
        locked_paths.add(relative)
        content = path.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        if digest != entry['sha256']:
            raise ValueError(f'Capability Contracts snapshot differs from lock for {relative}')
        verified[relative] = content
    if not {lock['registry'], lock['runtime']} <= locked_paths:
        raise ValueError('Contracts runtime and registry must be locked')
    spec = importlib.util.spec_from_file_location('aogn_capability_contracts', root / lock['runtime'])
    runtime = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = runtime
    exec(compile(verified[lock['runtime']], str(root / lock['runtime']), 'exec'), runtime.__dict__)
    if runtime.__version__ != lock['version']:
        raise ValueError('Contracts runtime version differs from lock')
    registry = runtime.load_registry(root / lock['registry'])
    if registry != json.loads(verified[lock['registry']]):
        raise ValueError('Contracts registry changed while loading the snapshot')
    return runtime, registry, lock
