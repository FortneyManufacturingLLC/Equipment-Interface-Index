# SPDX-License-Identifier: GPL-3.0-only
"""Refresh the offline contracts snapshot from exact committed Git blobs."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = 'https://github.com/FortneyManufacturingLLC/Capability-Contracts'


def git(source, *arguments):
    return subprocess.check_output(['git', '-C', str(source), *arguments])


def sync(source, commit, root=ROOT):
    root = Path(root)
    resolved = git(source, 'rev-parse', '--verify', '--end-of-options', f'{commit}^{{commit}}').decode().strip()
    manifest_bytes = git(source, 'show', f'{resolved}:distribution.json')
    manifest = json.loads(manifest_bytes)
    registry_target = 'data/capabilities.json' if (root / 'data/boards.json').exists() else 'reference/capabilities.json'
    source_paths = [manifest['registry'], manifest['runtime'], manifest['version_file'], *manifest['schemas'], 'distribution.json']
    if len(source_paths) != len(set(source_paths)):
        raise ValueError('Duplicate distribution file')
    pending = []
    for source_path in source_paths:
        path = Path(source_path)
        if path.is_absolute() or '..' in path.parts or '\\' in source_path:
            raise ValueError('Unsafe distribution source path')
        target = registry_target if source_path == manifest['registry'] else f'reference/contracts/{source_path}'
        content = git(source, 'show', f'{resolved}:{source_path}')
        pending.append((target, source_path, content))
    version = next(content.decode().strip() for _, path, content in pending if path == manifest['version_file'])
    if version != manifest['version']:
        raise ValueError('Contracts version differs from distribution manifest')
    lock = dict(schema_version=1, repository=REPOSITORY, commit=resolved, version=version, registry=registry_target,
                runtime=f'reference/contracts/{manifest["runtime"]}',
                files=[dict(path=target, source_path=source_path, sha256=hashlib.sha256(content).hexdigest()) for target, source_path, content in pending])
    # Read and validate all committed blobs before writing the snapshot and its lock.
    for target, _, content in pending:
        output = root / target
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(content)
    lock_path = root / 'reference/contracts.lock.json'
    lock_path.write_text(json.dumps(lock, indent=2) + '\n', encoding='utf-8', newline='\n')
    return lock


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--commit', required=True)
    args = parser.parse_args()
    lock = sync(args.source, args.commit)
    print(f'Synchronized Capability Contracts {lock["version"]} at {lock["commit"]}')


if __name__ == '__main__':
    main()
