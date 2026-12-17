import json

from test_distribution import QA_FILES, CHARACTER_FILES, PLAYTEST_FILES, WORLD_FILES, MANIFEST, PROFILE, ProjectFixture

SKILL = '.agents/skills/game-engineering/SKILL.md'
TEMPLATE = 'studio/templates/architecture.md'
ENGINEER = '.codex/agents/rpg-maker-engineer.toml'


class EngineeringPackage(ProjectFixture):
    def assert_package(self):
        self.cli('check')
        instructions = (self.game / 'AGENTS.md').read_text()
        for name in (SKILL, TEMPLATE):
            self.assertIn('](' + name + ')', instructions)
        for name in (SKILL, TEMPLATE, PROFILE, ENGINEER):
            self.assertEqual((self.game / name).read_bytes(), self.sources[name])
        self.assertNotIn('docs/architecture.md', json.loads(
            (self.game / MANIFEST).read_text())['files'])

    def test_ac1_fresh(self):
        self.history()
        self.cli('install')
        self.assert_package()
        self.assertFalse((self.game / 'docs/architecture.md').exists())

    def test_ac1_upgrade_and_conflict(self):
        self.history()
        notes = self.game / 'docs/architecture.md'
        notes.parent.mkdir()
        notes.write_bytes(b'local design')
        self.cli('install')
        self.assert_package()
        self.git('checkout', '-qf', self.rev)
        legacy_missing = (*QA_FILES, *CHARACTER_FILES, *PLAYTEST_FILES, *WORLD_FILES, SKILL, TEMPLATE, 'studio/maps/maps.py', 'studio/maps/mz.py', 'studio/maps/README.md')
        self.git('rm', *('distribution/' + name for name in legacy_missing))
        manifest = self.game / MANIFEST
        record = json.loads(manifest.read_text())
        for name in legacy_missing:
            (self.game / name).unlink()
            del record['files'][name]
        self.git('commit', '-qm', '008 layout')
        record['revision'] = self.git('rev-parse', 'HEAD')
        manifest.write_text(json.dumps(record))
        self.git('checkout', self.rev, '--', 'distribution')
        self.git('commit', '-qm', 'restore engineering package')
        target = self.git('rev-parse', 'HEAD')
        self.cli('check')
        (self.game / TEMPLATE).write_text('occupied')
        self.cli('update', TEMPLATE, target)
        (self.game / TEMPLATE).unlink()
        self.cli('update', rev=target)
        self.assert_package()
        self.assertEqual(notes.read_bytes(), b'local design')
