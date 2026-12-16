"""Run one trusted local MZ project against a data-only route."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


def number(value, lower=0):
    return type(value) is int and lower <= value <= 9007199254740991


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate key")
    return dict(pairs)


def scenario(path):
    try:
        with path.open('rb') as stream:
            raw = stream.read(65537)
        if len(raw) > 65536:
            raise ValueError("over 64 KiB")
        steps = json.loads(raw.decode('utf8'), object_pairs_hook=unique)
    except (ValueError, RecursionError, OSError) as exc:
        raise ValueError(f"invalid scenario: {exc}") from exc
    if not isinstance(steps, list) or not 1 <= len(steps) <= 200:
        raise ValueError("scenario needs 1 to 200 steps")
    for index, step in enumerate(steps, 1):
        if not isinstance(step, dict) or len(step) != 1:
            raise ValueError(f"invalid scenario step {index}")
        key, value = next(iter(step.items()))
        pair = isinstance(value, list) and len(value) == 2 and number(value[0], 1)
        if key == 'move':
            valid = value in ('up', 'down', 'left', 'right')
        elif key in ('confirm', 'cancel'):
            valid = value is True
        elif key in ('message', 'choice'):
            valid = isinstance(value, str) and 0 < len(value) <= 2048
        elif key == 'tile':
            valid = (isinstance(value, list) and len(value) == 3 and
                     number(value[0], 1) and all(number(n) for n in value[1:]))
        elif key == 'switch':
            valid = pair and type(value[1]) is bool
        elif key == 'variable':
            valid = pair and number(value[1], -9007199254740991)
        else:
            valid = False
        if not valid:
            raise ValueError(f"invalid scenario step {index}")
    return steps


def copy_game(source, target):
    def ignore(folder, names):
        return [name for name in names if name.startswith('.') or
                name.lower() in ('save', 'saves', 'node_modules', 'studio') or
                (Path(folder) / name).is_symlink()]
    shutil.copytree(source, target, ignore=ignore)


def launch(args, root, output):
    steps = scenario(args.route)
    if not (root / 'index.html').is_file() or not (root / 'data/System.json').is_file():
        raise ValueError('expected an MZ project with index.html and data/System.json')
    core = (args.playwright or root / 'studio/mcp/node_modules/playwright-core').resolve()
    if not (core / 'package.json').is_file():
        raise ValueError('provide the installed playwright-core directory with --playwright')
    node = shutil.which('node')
    if not node:
        raise ValueError('Node.js required on PATH')
    chrome = args.chrome or shutil.which('chromium') or shutil.which('google-chrome')
    if not chrome or not Path(chrome).is_file():
        raise ValueError('provide a Chromium executable with --chrome')
    driver = Path(__file__).with_name('driver.cjs').resolve()
    with tempfile.TemporaryDirectory(dir=output) as temp:
        game = Path(temp) / 'game'
        copy_game(root, game)
        result = subprocess.run([node, driver, game, core, Path(chrome).resolve(), output],
                                input=json.dumps(steps), capture_output=True, text=True,
                                timeout=240, cwd=temp)
        if result.returncode not in (0, 1, 2) or not result.stdout:
            raise ValueError('browser driver unavailable: ' + result.stderr[:300])
        return result.returncode, json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('game', 'route', 'output', '--playwright', '--chrome'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    output = None
    try:
        root = args.game.resolve(strict=True)
        dest = args.output.resolve()
        if (dest.exists() or args.output.is_symlink() or
                any(parent.exists() and parent.samefile(root) for parent in dest.parents)):
            raise ValueError('output must be a new directory outside the game')
        dest.mkdir(parents=True)
        output = dest
        code, report = launch(args, root, dest)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
        code = 2
        report = dict(step=0, expected=None, observed=None, reason=str(exc)[:500])
    data = json.dumps(report)
    if output:
        try:
            (output / 'result.json').write_text(data + '\n')
        except OSError as exc:
            code = 2
            data = json.dumps(dict(report, reason=f"output error: {exc}"))
    print(data)
    return code


if __name__ == '__main__':
    raise SystemExit(main())
