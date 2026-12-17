import copy
import json
from pathlib import Path
import subprocess
import sys

from test_distribution import QA_FILES, CHARACTER_FILES, PLAYTEST_FILES, ProjectFixture, ROOT, snapshot

FOLDER = 'studio/world-state'
SCRIPT = FOLDER + '/world_state.py'
EXAMPLE = FOLDER + '/example.json'
SKILL = '.agents/skills/world-state/SKILL.md'


def cmd(code, *parameters):
    return dict(code=code, parameters=parameters)


def actor(number, commands, **conditions):
    return dict(id=number, pages=[dict(conditions=conditions, list=commands)])


class WorldState(ProjectFixture):
    def setUp(self):
        super().setUp()
        self.script = ROOT / 'distribution' / SCRIPT
        self.registry = self.game / 'docs/world-state.json'
        self.registry.parent.mkdir()
        (self.game / 'js').mkdir()
        (self.game / 'js/plugins.js').write_text('var $plugins = [];')
        self.system = dict(switches=['']*21, variables=['']*21)
        self.system['switches'][3] = 'reserved'
        self.data('System', self.system)
        self.data('MapInfos', [None, dict(id=1), dict(id=2)])
        self.data('CommonEvents', [None])
        self.keeper = [cmd(111, 1, 12, 0, 0, 0), cmd(111, 0, 12, 0), cmd(122, 12, 12, 0, 0, 2)]
        self.data('Map001', dict(events=[None, actor(1, self.keeper)]))
        self.data('Map002', dict(events=[None, actor(1, [cmd(121, 12, 12, 0)],
                                                    variableValid=True, variableId=12,
                                                    switch1Valid=True, switch1Id=12)]))

    def data(self, name, value):
        (self.game / 'data' / (name + '.json')).write_text(json.dumps(value))

    def invoke_state(self, *args, status=0):
        before = snapshot(self.game)
        proc = subprocess.run([sys.executable, self.script, *args, '--json'],
                              cwd=self.game, text=True, capture_output=True)
        self.assertEqual(snapshot(self.game), before)
        self.assertEqual(proc.returncode, status, proc.stdout + proc.stderr)
        self.assertNotIn('Traceback', proc.stderr)
        return json.loads(proc.stdout)

    def example(self):
        data = json.loads((ROOT / 'distribution' / EXAMPLE).read_text())
        self.registry.write_text(json.dumps(data))
        return data

    def test_scan(self):
        self.data('Map001', dict(events=[None, actor(1, [
            cmd(121, 4, 6, 0), cmd(122, 1, 1, 1, 1, 7), cmd(117, 1),
            cmd(123, 'A', 0), cmd(111, 2, 'A', 0), cmd(111, 1, 8, 1, 9, 0),
            cmd(401, r'Price: \V[10]')])]))
        common = [None, dict(id=1, trigger=1, switchId=11, list=[cmd(117, 2)]),
                  dict(id=2, trigger=0, list=[cmd(111, 0, 15, 0), cmd(117, 1), cmd(355, 'bad()')])]
        self.data('CommonEvents', common)
        report = self.invoke_state('scan', status=2)
        for group, used in [('switch', [3, 4, 5, 6, 11, 12, 15]), ('variable', [1, 7, 8, 9, 10, 12])]:
            self.assertEqual(report['ids'][group]['candidates'],
                             sorted(set(range(1, 21)) - set(used)))
        self.assertIn('common:2', str(report['references']))
        self.assertIn('self:1:1:A', str(report['references']))
        self.assertIn('recursive', str(report['unresolved']))
        self.assertIn('script', str(report['unresolved']))
        self.assertTrue(report['provisional'])

    def test_registry(self):
        good = self.example()
        self.invoke_state('validate')
        for change, diagnostic in [
            (lambda d: d.update(version=7), 'version'),
            (lambda d: d['states']['delivery'].update(default='lost'), 'default'),
            (lambda d: d['transitions'][0].update(to='lost'), 'target'),
            (lambda d: d['transitions'][0].update(requires={'missing': True}), 'missing'),
            (lambda d: d['mz'].update(extra={'switch': 12}), 'extra'),
            (lambda d: d['states']['delivery'].update(readers=['keeper']), 'witness'),
        ]:
            with self.subTest(diagnostic):
                bad = copy.deepcopy(good)
                change(bad)
                self.registry.write_text(json.dumps(bad))
                report = self.invoke_state('validate', status=2 if diagnostic == 'version' else 1)
                self.assertIn(diagnostic, str(report))
        self.registry.write_text('{"version":1,"version":1}')
        self.assertIn('duplicate', str(self.invoke_state('validate', status=2)))

    def test_writers_and_unknowns(self):
        self.example()
        self.data('Map001', dict(events=[None, actor(1, self.keeper + [cmd(121, 12, 12, 0)])]))
        self.assertIn('writer', str(self.invoke_state('validate', status=1)['conflicts']))
        self.data('Map001', dict(events=[None, actor(1, self.keeper + [cmd(121, 12, 12, 0), cmd(357)])]))
        report = self.invoke_state('validate', status=2)
        self.assertTrue(report['conflicts'] and report['unresolved'])

    def test_scoped_self_switch_and_callers(self):
        data = self.example()
        data['states']['gate_open'] = dict(data['states']['clue_known'],
                                          owner='keeper', readers=['keeper'])
        data['mz']['gate_open'] = {'self': [1, 1, 'A']}
        data['mz']['consumers']['hint'] = 'common:2'
        data['states']['clue_known']['readers'].append('hint')
        self.registry.write_text(json.dumps(data))
        self.data('Map001', dict(events=[None, actor(1, self.keeper + [cmd(123, 'A', 0)],
                                                    selfSwitchValid=True, selfSwitchCh='A'),
                                         actor(2, [cmd(117, 1), cmd(123, 'A', 0)])]))
        self.data('CommonEvents', [None, dict(id=1, trigger=0, list=[cmd(117, 2)]),
                                   dict(id=2, trigger=0, list=[cmd(111, 0, 12, 0)])])
        report = self.invoke_state('impact', 'clue_known')
        path = report['paths']['map:1/event:2']
        self.assertEqual([edge['target'] for edge in path], ['common:2', 'common:1', 'map:1/event:2'])
        self.assertNotIn('map:1/event:2', self.invoke_state('impact', 'gate_open')['paths'])

    def test_indirect_and_out_of_range(self):
        self.data('Map001', dict(events=[None, actor(1, [
            cmd(201, 1, 1, 2, 3, 0, 0), cmd(311, 1, 6, 0, 1, 7, True),
            cmd(122, 8, 8, 0, 4, 'unknown'), cmd(121, 21, 21, 0)])]))
        scan = self.invoke_state('scan', status=2)
        self.assertTrue(scan['conflicts'])
        for number in [1, 2, 3, 6, 7, 8]:
            self.assertNotIn(number, scan['ids']['variable']['candidates'])
        self.assertIn('indirect', str(scan['unresolved']))

    def test_graph(self):
        data = self.example()
        for name, number in [('followup', 13), ('unrelated', 14)]:
            data['states'][name] = copy.deepcopy(data['states']['delivery'])
            data['mz'][name] = dict(data['mz']['delivery'], variable=number)
            self.keeper.extend([cmd(122, number, number, 0, 0, 1), cmd(111, 1, number, 0, 0, 0)])
            data['states'][name]['readers'] = ['keeper']
        self.data('Map001', dict(events=[None, actor(1, self.keeper)]))
        data['transitions'].append(dict(id='unlock', quest='followup', **{'from':'unasked'},
                                        to='active', requires={'delivery':'complete'}))
        self.registry.write_text(json.dumps(data))
        down = self.invoke_state('impact', 'clue_known')
        self.assertEqual(down, self.invoke_state('impact', 'clue_known'))
        self.assertIn('report_delivery', str(down['paths']['followup']))
        self.assertIn('map:2/event:1', str(down['paths']))
        self.assertNotIn('unrelated', str(down['paths']))
        up = self.invoke_state('dependencies', 'followup')
        self.assertIn('unlock', str(up['paths']['clue_known']))
        data['transitions'][0]['requires'] = {'followup': 'complete'}
        self.registry.write_text(json.dumps(data))
        self.assertIn('delivery', self.invoke_state('impact', 'followup')['paths'])
        data['mz']['followup']['variable'] = 12
        self.registry.write_text(json.dumps(data))
        self.assertIn('duplicate binding', str(self.invoke_state('validate', status=1)))

    def test_fresh_install(self):
        self.history()
        self.example()
        original = self.registry.read_bytes()
        self.cli('install')
        self.cli('check')
        self.assertEqual(self.registry.read_bytes(), original)
        self.script = self.game / SCRIPT
        self.invoke_state('validate')

    def test_install_upgrade(self):
        self.history()
        self.example()
        original = self.registry.read_bytes()
        self.git('checkout', '-qf', self.rev)
        self.git('rm', '-r', 'distribution/' + FOLDER, 'distribution/' + SKILL,
                 *['distribution/' + f for f in (*QA_FILES, *CHARACTER_FILES, *PLAYTEST_FILES)])
        self.git('commit', '-qm', '011')
        old = self.git('rev-parse', 'HEAD')
        self.git('checkout', self.rev, '--', 'distribution')
        self.git('commit', '-qm', '012')
        new = self.git('rev-parse', 'HEAD')
        self.cli('install', rev=old)
        self.cli('update', rev=new)
        self.cli('check')
        self.script = self.game / SCRIPT
        self.assertIn(SKILL, (self.game / 'AGENTS.md').read_text())
        self.assertEqual(self.registry.read_bytes(), original)
        self.invoke_state('validate')
