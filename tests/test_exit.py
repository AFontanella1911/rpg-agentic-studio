import json
import subprocess
import sys
import unittest

from test_distribution import QA_FILES, CHARACTER_FILES, PLAYTEST_FILES, WORLD_FILES, ProjectFixture, ROOT

CHECK = 'studio/mcp/check_exit.py'
GUIDE = 'studio/mcp/gated-exit.md'


def position(x, y):
    return dict(mapId=1, x=x, y=y)


def trace():
    actions = ('load walk press wait advanceText walk press press wait advanceText '
               'walk press press wait').split()
    steps = [dict(index=i, action=name, ok=True) for i, name in enumerate(actions)]
    steps[0]['state'] = dict(position(8, 6), scene='Scene_Map')
    for i, start, end in [(1,(8,6),(8,5)), (5,(8,5),(7,5)), (10,(7,5),(8,5))]:
        steps[i].update({'from': position(*start), 'to': position(*end), 'walked': 1})
    for i, message in [(4,'Exit locked.'), (9,'Exit unlocked.')]:
        steps[i].update(lines=[message], stoppedAt='idle')
    return dict(ok=True, steps=steps, finalState=dict(position(12,6), scene='Scene_Map'))


class ExitCheck(unittest.TestCase):
    def test_ac1(self):
        def run(data, code, message):
            result = subprocess.run([sys.executable, ROOT/'distribution'/CHECK, '-'],
                                    input=json.dumps(data), text=True, capture_output=True)
            out = result.stdout + result.stderr
            self.assertEqual(result.returncode, code, out)
            self.assertIn(message, out)
            self.assertNotIn('Traceback', out)
        run(trace(), 0, 'PASS')
        for change, code, message in [
            (lambda d: d['finalState'].update(x=13), 1, '13'),
            (lambda d: d['finalState'].update(mapId=2), 1, 'mapId'),
            (lambda d: d['steps'][4].update(lines=['wrong']), 1, 'Exit locked.'),
            (lambda d: d['steps'][5]['from'].update(x=9), 1, 'step 5'),
            (lambda d: d['steps'].pop(2), 2, 'step 2'),
            (lambda d: d['steps'][4].update(ok=False,error='timeout'), 2, 'timeout'),
            (lambda d: d.update(ok=False,error='tool failed'), 2, 'tool failed'),
            (lambda d: d.pop('finalState'), 2, 'finalState'),
            (lambda d: d['finalState'].pop('x'), 2, 'x'),
            (lambda d: d.update(steps=None), 2, 'steps')
        ]:
            with self.subTest(message=message):
                data = trace()
                change(data)
                run(data, code, message)


class ExitPackage(ProjectFixture):
    def test_ac2(self):
        self.history()
        self.cli('install')
        self.assertTrue((self.game / GUIDE).is_file())
        steps = json.loads(self.invoke(self.game / CHECK, '--steps'))
        self.assertEqual([s['action'] for s in steps], [s['action'] for s in trace()['steps']])
        self.assertFalse(any('force' in s or s['action'] == 'eval' for s in steps))
        self.git('checkout', '-qf', self.rev)
        additions = (*QA_FILES, *CHARACTER_FILES, *PLAYTEST_FILES, *WORLD_FILES, 'studio/maps/maps.py', 'studio/maps/mz.py', 'studio/maps/README.md',
                     CHECK, GUIDE, '.agents/skills/discover-resources/scripts/plugin_checks.py',
                     'studio/templates/architecture.md', '.agents/skills/game-engineering/SKILL.md')
        self.git('rm', *('distribution/' + name for name in additions))
        self.git('commit', '-qm', '006.1')
        old = self.git('rev-parse', 'HEAD')
        self.git('checkout', self.rev, '--', 'distribution')
        self.git('commit', '-qm', 'current')
        new = self.git('rev-parse', 'HEAD')
        manifest = self.game / '.studio/manifest.json'
        record = json.loads(manifest.read_text())
        record['revision'] = old
        for name in additions:
            (self.game / name).unlink()
            del record['files'][name]
        manifest.write_text(json.dumps(record))
        self.cli('check')
        self.cli('update', rev=new)
        self.cli('check')
        self.assertTrue((self.game / GUIDE).is_file())
        (self.game/'result.json').write_text(json.dumps(trace()))
        self.assertIn('PASS', self.invoke(self.game / CHECK, 'result.json'))
