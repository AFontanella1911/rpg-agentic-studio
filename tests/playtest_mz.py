"""Optional live 011.1 checks. Supply stock playground, new external folder, core and browser."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

source, evidence, core, chrome = [Path(arg).resolve() for arg in sys.argv[1:]]
studio = Path(__file__).resolve().parents[1]


def digest(root):
    return {p.relative_to(root): hashlib.sha256(p.read_bytes()).digest()
            for p in root.rglob('*') if p.is_file()}


def cmd(code, *parameters, indent=0):
    return dict(code=code, parameters=parameters, indent=indent)


def say(text, indent=0):
    return [cmd(101, '', 0, 0, 2, '', indent=indent), cmd(401, text, indent=indent)]


def event(i, x, y, commands, touch=False):
    image = dict(tileId=0, characterName='' if touch else 'People1', characterIndex=0, direction=2, pattern=1)
    page = dict(conditions={}, image=image, list=commands + [cmd(0)], moveType=0,
                moveSpeed=3, moveFrequency=3, directionFix=True, priorityType=int(not touch),
                walkAnime=True, through=False, trigger=int(touch))
    return dict(id=i, name='Fixture', note='', x=x, y=y, pages=[page])


def fixture(root):
    data = root / 'data'
    path = data / 'Map001.json'
    first = json.loads(path.read_text())
    first['events'] = [None]
    (data / 'Map002.json').write_text(json.dumps(first))
    infos = [None] + [dict(id=i, name=str(i), order=i, parentId=0) for i in (1, 2)]
    (data / 'MapInfos.json').write_text(json.dumps(infos))
    talk = [cmd(122, 1, 1, 1, 0, 1), cmd(230, 25), *say('Take the road?'),
            cmd(230, 15), cmd(102, ['Yes', 'No'], -2, 0, 2, 0),
            cmd(402, 0, 'Yes'), cmd(121, 1, 1, 0, indent=1),
            *say('Safe travels.', 1), cmd(0, indent=1),
            cmd(402, 1, 'No'), *say('Stay here.', 1), cmd(0, indent=1),
            cmd(403), *say('Later.', 1), cmd(0, indent=1), cmd(404)]
    first['events'] += [event(1, 8, 4, talk),
                        event(2, 9, 5, [cmd(230, 30), cmd(201, 0, 2, 8, 6, 8, 0)], True),
                        event(3, 7, 6, [cmd(230, 9999)], True)]
    path.write_text(json.dumps(first))
    index = root / 'index.html'
    # Detect leaked browser storage and delay startup without altering runner observations.
    index.write_text(index.read_text().replace('</head>', '''<script>
    if (localStorage.getItem("visited")) throw Error("storage leaked");
    localStorage.setItem("visited", "yes");
    </script></head>'''))
    main = root / 'js/main.js'
    js = main.read_text()
    assert 'SceneManager.run(Scene_Boot)' in js
    main.write_text(js.replace('SceneManager.run(Scene_Boot)', 'setTimeout(() => SceneManager.run(Scene_Boot), 350)'))


def run(name, route, code, reason):
    file = evidence / (name + '.json')
    file.write_text(json.dumps(route))
    out = evidence / name
    result = subprocess.run([sys.executable, game / 'studio/playtest/run.py', game, file, out,
                             '--playwright', core, '--chrome', chrome], capture_output=True, text=True)
    print(name, result.returncode, result.stdout.strip(), result.stderr[:250], flush=True)
    report = json.loads((out / 'result.json').read_text())
    assert result.returncode == code and reason in report['reason']
    assert digest(game) == baseline and digest(source) == original
    assert set(p.name for p in out.iterdir()) == ({'result.json', 'failure.png'} if code else {'result.json'})
    return report


if source == evidence or source in evidence.parents:
    raise ValueError('external folder required')
evidence.mkdir()
original = digest(source)
game = evidence / 'fixture'
shutil.copytree(source, game, ignore=shutil.ignore_patterns('.*', 'save', 'node_modules'), symlinks=False)
fixture(game)
revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=studio, text=True).strip()
subprocess.run([sys.executable, studio / 'tools/bootstrap.py', 'install', game,
                '--revision', revision], check=True, stdout=subprocess.DEVNULL)
baseline = digest(game)
route = json.loads((game / 'studio/playtest/example.json').read_text())
run('first', route, 0, 'matched')
run('again', route, 0, 'matched')
alternate = route[:5] + [{'choice': 'No'}, {'message': 'Stay here.'}, {'switch': [1, False]},
                         {'variable': [1, 1]}, {'confirm': True}, {'tile': [1, 8, 5]}]
run('alternate', alternate, 0, 'matched')
run('cancel', route[:5] + [{'cancel': True}, {'message': 'Later.'}, {'confirm': True},
                            {'tile': [1, 8, 5]}], 0, 'matched')
wrong = run('wrong', route[:-1] + [{'tile': [2, 9, 6]}, {'move': 'up'}], 1, 'mismatch')
assert wrong['observed']['tile'] == [2, 8, 6] and wrong['step'] == len(route)
stalled = run('stalled', [{'move': 'left'}, {'tile': [1, 7, 6]}], 2, 'timeout')
assert stalled['observed']['phase'] == 'busy'
run('restored', route, 0, 'matched')
