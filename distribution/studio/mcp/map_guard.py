"""Check an expected map checksum before applying or undoing an edit."""
import argparse
import hashlib
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def guard(operation, target, backup, expected):
    if target.is_symlink() or digest(target) != expected:
        raise SystemExit("Map changed. Preserve local edits and stop.")
    if operation == 'restore':
        original = backup.read_bytes()
        with target.open('r+b') as out:
            if hashlib.sha256(out.read()).hexdigest() != expected:
                raise SystemExit("Map changed during restore")
            out.seek(0)
            out.write(original)
            out.truncate()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['check', 'restore'])
    parser.add_argument('map', type=Path)
    parser.add_argument('expected')
    parser.add_argument('--backup', type=Path)
    args = parser.parse_args()
    if args.map.parent.resolve() != Path.cwd() / 'data' or not args.map.match('Map[0-9]*.json'):
        parser.error('Expected an existing project map under data/')
    if args.operation == 'restore' and not args.backup:
        parser.error('Restore requires --backup')
    guard(args.operation, args.map, args.backup, args.expected)
