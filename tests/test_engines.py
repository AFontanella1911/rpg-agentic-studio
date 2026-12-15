import hashlib
import io
import json
import subprocess
import sys
import unittest
from PIL import Image
import test_distribution as base


class Engines(unittest.TestCase):
    setUp = base.Distribution.setUp
    history = base.Distribution.history
    git = base.Distribution.git

    def call(self, operation, engine='godot', ok=True):
        args = [sys.executable, self.repo/'tools/bootstrap.py', operation, self.game]
        if operation != 'check':
            args.extend(['--revision', self.rev, '--engine', engine])
        before = base.snapshot(self.game)
        r = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr)
        if not ok or operation != 'install':
            self.assertEqual(before, base.snapshot(self.game))
        return r.stdout

    def godot(self):
        self.history()
        (self.game/'game.rmmzproject').unlink()
        (self.game/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Test"\n')

    def test_select(self):
        self.godot()
        preview = self.call('preview')
        self.assertEqual(preview, self.call('install'))
        self.call('check')
        self.call('install', ok=False)
        record = json.loads((self.game/base.MANIFEST).read_text())
        self.assertEqual(record['engine'], 'godot')
        for path, digest in record['files'].items():
            self.assertNotRegex(path, 'mz|rpg-maker|package.json')
            self.assertEqual(hashlib.sha256((self.game/path).read_bytes()).hexdigest(), digest)
        for path, model in [('config','gpt-6.2-sol'), ('agents/qa-engineer','gpt-6-luna'),
                            ('agents/godot-engineer','gpt-6.2-sol')]:
            self.assertIn(model, (self.game/'.codex'/(path+'.toml')).read_text())
        (self.game/'AGENTS.md').write_text('edited')
        self.call('check', ok=False)

    def test_pinned(self):
        self.history()
        validator = self.repo/'distribution'/base.SCRIPT
        validator.write_text('raise SystemExit("revision B")')
        self.git('commit','-qam','reject all')
        b = self.git('rev-parse','HEAD')
        self.call('preview','rpg-maker-mz')
        self.call('install','rpg-maker-mz')
        self.call('check')
        self.assertEqual((self.game/base.SCRIPT).read_bytes(), self.sources[base.SCRIPT])
        self.rev = b
        validator.write_text('pass')
        other = self.base/'other'
        other.mkdir()
        (other/'game.rmmzproject').touch()
        self.game = other
        self.call('preview','rpg-maker-mz',False)

    def test_reject(self):
        self.godot()
        marker = self.game/'project.godot'
        (self.game/'game.rmmzproject').touch()
        for engine in ('godot','rpg-maker-mz'):
            self.call('install',engine,False)
        (self.game/'game.rmmzproject').unlink()
        for scene in ['res://missing.tscn','res://../escape.tscn','uid://unknown']:
            marker.write_text(f'config_version=5\n[application]\nrun/main_scene="{scene}"\n')
            self.call('install',ok=False)

    def test_grid(self):
        import runpy
        process = runpy.run_path(str(base.ROOT/'distribution/studio/asset-studio/studio.py'))['process']
        stream = io.BytesIO()
        Image.new('RGBA',(12,8),'red').save(stream,'PNG')
        opts = dict(grid=[3,2],cell=[4,4],pad=1)
        result,_ = process(stream.getvalue(),opts)
        self.assertEqual(result.size,(18,12))
        self.assertEqual(result.getpixel((6,1))[3],0)
        self.assertEqual(result.getpixel((7,1)),(255,0,0,255))
        with self.assertRaises(ValueError):
            process(stream.getvalue(),dict(opts,grid=[4,2]))

    def test_uid_and_launcher(self):
        self.godot()
        marker = self.game/'project.godot'
        marker.write_text('config_version=5\n[application]\nrun/main_scene="uid://abc"\n')
        scene = self.game/'main.tscn'
        scene.write_text('[gd_scene format=3 uid="uid://abc"]\n')
        self.call('preview')
        other = self.game/'other.tscn'
        other.write_bytes(scene.read_bytes())
        self.call('preview',ok=False)
        other.unlink()
        self.call('install')
        run = subprocess.run([sys.executable, self.game/'studio/mcp/launch.py'],
                             cwd=self.base, capture_output=True, text=True)
        self.assertNotEqual(run.returncode,0)
        self.assertIn('Wrong project',run.stderr)
        marker.write_text('config_version=5\n[application]\nrun/main_scene="res://other.tscn"\n')
        other.symlink_to(scene)
        self.call('check')
        run = subprocess.run([sys.executable,self.game/'.agents/skills/validate-godot-project/scripts/validate.py',self.game],
                             capture_output=True,text=True)
        self.assertNotEqual(run.returncode,0)
        self.assertIn('Linked main scene',run.stderr)

    def test_routing(self):
        self.godot()
        self.call('install')
        for path, model, effort in [('config','gpt-6.2-sol','medium'),
                                   ('agents/godot-engineer','gpt-6.2-sol','medium'),
                                   ('agents/qa-engineer','gpt-6-luna','high')]:
            data = (self.game/'.codex'/(path+'.toml')).read_text()
            self.assertIn(f'model = "{model}"',data)
            self.assertIn(f'model_reasoning_effort = "{effort}"',data)
            if effort == 'high':
                self.assertIn('sandbox_mode = "read-only"',data)
        self.assertIn('enabled = false',(self.game/'.codex/config.toml').read_text())

    def test_foreign_engine_artifacts(self):
        self.history()
        for engine, foreign, skill in [
            ('rpg-maker-mz', 'godot', 'validate-godot-project'),
            ('godot', 'rpg-maker', 'validate-mz-project'),
        ]:
            if engine == 'godot':
                self.game = self.base/'godot'
                self.game.mkdir()
                (self.game/'project.godot').write_text('config_version=5\n')
            for path in [self.game/'.codex/agents'/(foreign+'-engineer.toml'),
                         self.game/'.agents/skills'/skill/'SKILL.md']:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('preserve')
                for op in ('preview', 'install'):
                    self.call(op, engine, False)
                path.unlink()
            self.call('install', engine)
            path.write_text('preserve')
            self.call('check', ok=False)
            path.unlink()
            self.call('check')

    def test_installed_delivery_contract(self):
        self.godot()
        self.call('install')
        guide = 'studio/docs/starting-a-project.md'
        for file in ('AGENTS.md', '.codex/agents/godot-engineer.toml'):
            self.assertIn(guide, (self.game/file).read_text())
        workflow = (self.game/guide).read_text()
        for item in ('godot --headless', 'Optional MCP', 'read-only parent',
                     'two repair rounds', 'UNVERIFIED', 'owner review'):
            self.assertIn(item, workflow)
        self.assertIn('enabled = false', (self.game/'.codex/config.toml').read_text())
        self.call('check')

    def test_engineering_upgrade(self):
        self.godot()
        self.call('install')
        for path in ('AGENTS.md', '.agents/skills/game-engineering/SKILL.md',
                     '.agents/skills/discover-resources/SKILL.md',
                     'studio/templates/architecture.md', '.codex/agents/godot-engineer.toml'):
            contents = (self.game/path).read_text()
            self.assertNotRegex(contents, 'RPG Maker|plugin_checks.py|self switch')
        (self.repo/'distribution/godot/AGENTS.md').write_text('new version')
        self.git('commit', '-qam', 'new version')
        self.rev = self.git('rev-parse', 'HEAD')
        self.call('preview-update', 'rpg-maker-mz', False)
        self.call('preview-update')
        (self.game/'project.godot').write_text('config_version=3')
        self.call('update', ok=False)
        (self.game/'project.godot').write_text('config_version=5')
        result = subprocess.run([sys.executable, self.repo/'tools/bootstrap.py', 'update',
                                 self.game, '--revision', self.rev], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.call('check')
        self.assertEqual((self.game/'AGENTS.md').read_text(), 'new version')
        self.assertEqual(json.loads((self.game/base.MANIFEST).read_text())['engine'], 'godot')
