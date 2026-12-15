"""Read-only preflight for Godot 4 text projects."""
import json
from pathlib import Path
import re
import sys


def validate(root):
    marker = root / 'project.godot'
    if root.is_symlink() or marker.is_symlink() or not marker.is_file():
        raise ValueError('project.godot: expected regular file')
    # Only parse format and application keys; other sections may contain
    # multiline Godot Variant values that are not INI.
    data = marker.read_text(encoding='utf-8-sig')
    section = ''
    keys = {}
    for raw in data.splitlines():
        line = raw.strip()
        if not line or line.startswith(';'):
            continue
        if line.startswith('['):
            if not line.endswith(']'):
                raise ValueError('project.godot: invalid section')
            section = line[1:-1]
            continue
        key, sep, value = line.partition('=')
        field = (section, key.strip())
        if field in (('', 'config_version'), ('application', 'run/main_scene')):
            if not sep or field in keys:
                raise ValueError('project.godot: malformed or duplicate key')
            keys[field] = value.strip()
    if keys.get(('', 'config_version')) != '5':
        raise ValueError('project.godot: expected config_version=5')
    scene = json.loads(keys.get(('application', 'run/main_scene'), '""'))
    if scene == '':
        print('No main scene; structural check only')
        return
    if not isinstance(scene, str):
        raise ValueError('Invalid main scene')
    if re.fullmatch(r'uid://[a-z0-9]+', scene):
        hits = []
        for path in root.rglob('*.tscn'):
            if path.is_symlink() or not path.is_file() or any(
                    part.startswith('.') for part in path.relative_to(root).parts):
                continue
            with path.open(encoding='utf-8-sig') as file:
                header = file.readline(4096)
            if header.startswith('[gd_scene ') and f'uid="{scene}"' in header:
                hits.append(path)
        if len(hits) != 1:
            raise ValueError('Expected one text scene for ' + scene)
        scene = 'res://' + hits[0].relative_to(root).as_posix()
    if not scene.startswith('res://') or not scene.endswith(('.tscn', '.scn')):
        raise ValueError('Expected local main scene')
    path = root
    for part in scene[6:].split('/'):
        if part in ('', '.', '..') or chr(92) in part or ':' in part:
            raise ValueError('Unsafe main scene')
        path /= part
        if path.is_symlink():
            raise ValueError('Linked main scene')
    if not path.is_file():
        raise ValueError('Missing main scene: ' + scene)


if __name__ == '__main__':
    try:
        validate(Path(sys.argv[1]))
    except (ValueError, OSError, IndexError) as error:
        sys.exit(str(error))
    print('Godot structure OK')
