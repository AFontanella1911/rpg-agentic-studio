import json

from test_distribution import ProjectFixture, ROOT, SCRIPT


class MapSummary(ProjectFixture):
    def test_summary(self):
        data = self.game / 'data'
        (data / 'System.json').write_text('{"startMapId":1}')
        (data / 'MapInfos.json').write_text('[null,{"id":1,"name":"Hall","parentId":0}]')
        args = (ROOT / 'distribution' / SCRIPT, '.', '--summary')
        result = json.loads(self.invoke(*args))
        self.assertEqual(result['first'], {'id': 1, 'name': 'Hall'})
        self.assertEqual(result['start'], 1)
        self.assertEqual(result['unresolved'], [])
        (data / 'Map001.json').write_text(json.dumps({'events': [None, {'pages': [
            {'list': [{'code': 201, 'parameters': [0, 42]}, {'code': 201, 'parameters': [1, 7]}]}
        ]}]}))
        (data / 'System.json').write_text('{"startMapId":9}')
        result = self.invoke(*args, error='transfer')
        report = json.loads(result)
        self.assertEqual(report['dynamic_transfers'], 1)
        self.assertEqual(report['unresolved'], ['start -> 9', 'map 1 transfer -> 42'])
        self.invoke(ROOT / 'distribution' / SCRIPT, '.')
