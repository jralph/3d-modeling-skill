"""Discover project-local mesh files or verify a pinned comparison shortlist."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path

FORMATS = {'.blend', '.fbx', '.obj', '.glb', '.gltf', '.usd', '.usda', '.usdc'}
FIELDS = ('id', 'path', 'object', 'source', 'version', 'licence', 'sha256')


def digest(path):
    h = sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def inventory(root):
    for base, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not d.startswith('.') and not (Path(base) / d).is_symlink())
        for name in sorted(files):
            p = Path(base) / name
            if p.suffix.lower() in FORMATS and not name.startswith('.') and not p.is_symlink() and p.is_file():
                yield {'path': p.relative_to(root).as_posix(), 'sha256': digest(p)}


def verify(root, records, use):
    if not isinstance(records, list) or not records or not use.strip():
        raise ValueError('Supply a non-empty source list and use')
    results, seen, hashes = [], set(), {}
    for record in records:
        if not isinstance(record, dict) or any(not isinstance(record.get(k), str)
                                              or not record[k].strip() for k in FIELDS):
            raise ValueError('Missing source metadata')
        key = record['id']
        if key in seen:
            raise ValueError('Duplicate source ID ' + key)
        seen.add(key)
        path = Path(record['path'])
        file = root / path
        uses = record.get('uses')
        if path.is_absolute() or '..' in path.parts or path.suffix.lower() not in FORMATS:
            status = 'invalid path or format'
        elif not isinstance(uses, list) or use not in uses:
            status = 'use not recorded'
        elif any((root / parent).is_symlink() for parent in [path, *path.parents]):
            status = 'linked path'
        elif not file.is_file():
            status = 'missing file'
        else:
            if file not in hashes:
                hashes[file] = digest(file)
            status = 'inspect' if hashes[file] == record['sha256'] else 'changed file'
        results.append({'id': key, 'object': record['object'], 'status': status, 'use': use})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--manifest', type=Path)
    parser.add_argument('--use')
    args = parser.parse_args()
    if not args.root.is_dir() or args.root.is_symlink():
        parser.error('Select a local asset directory')
    if (args.manifest is None) != (args.use is None):
        parser.error('Use --manifest and --use together')
    try:
        if args.manifest:
            records = json.loads(args.manifest.read_text(encoding='utf-8'))
            results = verify(args.root, records, args.use)
        else:
            results = list(inventory(args.root))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(results, indent=2))
    return int(bool(args.manifest) and any(r['status'] != 'inspect' for r in results))


if __name__ == '__main__':
    raise SystemExit(main())
