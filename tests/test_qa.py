import unittest
from distribution.studio.qa import review


class Evidence(unittest.TestCase):
    def setUp(self):
        self.rows = {'exit': {'id': 'exit', 'expected': '12', 'output': '12', 'code': 0}}
        self.vote = {'revision': 'r1', 'results': [
            {'id': 'exit', 'status': 'PASS', 'finding': 'Matches expected tile', 'evidence': '12'}]}

    def verdict(self):
        return review.combine('r1', self.rows, self.vote)[0]['status']

    def test_exact(self):
        self.assertEqual(self.verdict(), 'PASS')

    def test_no_invented_evidence(self):
        for field, value in [('output', ''), ('output', '13'), ('code', 1), ('code', 2)]:
            copy = self.rows['exit'].copy()
            self.rows['exit'][field] = value
            self.assertNotEqual(self.verdict(), 'PASS')
            self.rows['exit'] = copy
        for field, value in [('finding', ''), ('evidence', 'fiction'), ('evidence', '')]:
            vote = self.vote['results'][0]
            before = vote.copy()
            vote[field] = value
            self.assertNotEqual(self.verdict(), 'PASS')
            self.vote['results'][0] = before

    def test_stale_missing_duplicate(self):
        self.vote['revision'] = 'old'
        self.assertNotEqual(self.verdict(), 'PASS')
        self.vote['revision'] = 'r1'
        self.vote['results'] *= 2
        self.assertNotEqual(self.verdict(), 'PASS')
        self.vote['results'] = []
        self.assertNotEqual(self.verdict(), 'PASS')

    def test_denial_and_inconclusive(self):
        for state in ['FAIL', 'UNVERIFIED']:
            self.vote['results'][0]['status'] = state
            self.assertEqual(self.verdict(), state)


class Boundaries(unittest.TestCase):
    def test_unprotected_write_cannot_pass_probe(self):
        from unittest.mock import patch
        from subprocess import CompletedProcess
        with patch.object(review, 'sandbox', return_value=CompletedProcess([], 0, '')):
            with self.assertRaises(ValueError):
                review.probe('.', 'outside', False)

    @unittest.skipUnless(review.sys.platform == 'darwin' and review.shutil.which('codex'),
                         'live macOS Codex sandbox required')
    def test_read_only_and_temporary_writes(self):
        with review.tempfile.TemporaryDirectory() as name:
            root = review.Path(name).resolve()
            original = root / 'original'
            original.mkdir()
            control = original / 'canary'
            control.write_text('control')
            work = root / 'scratch'
            work.mkdir()
            for writable in [False, True]:
                self.assertIn('DENIED', review.probe(work, control, writable))
                p = review.sandbox(work, writable, [review.sys.executable, '-I', '-B', '-c',
                                                    'open("test-save","w").write("save")'])
                self.assertEqual(p.returncode == 0, writable, p.stderr)
                self.assertEqual((work / 'test-save').exists(), writable)
                self.assertEqual(control.read_text(), 'control')

    def test_isolated_blobs_and_drift(self):
        import subprocess
        with review.tempfile.TemporaryDirectory() as name:
            root = review.Path(name) / 'repo'
            root.mkdir()
            def git(*args):
                subprocess.run(['git', '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
                                '-c', 'commit.gpgsign=false', *args], cwd=root, check=True)
            git('init', '-q')
            (root / 'map').write_text('12')
            git('add', 'map')
            git('commit', '-qm', 'candidate')
            rev = review.git(root, 'rev-parse', 'HEAD').decode().strip()
            review.stable(root, rev)
            (root / 'map').write_text('13')
            with self.assertRaises(ValueError):
                review.stable(root, rev)
            copy = root.parent / 'copy'
            review.snapshot(root, rev, copy)
            self.assertEqual((copy / 'map').read_text(), '12')
            self.assertFalse((copy / '.git').exists())

    def test_artifact_boundary(self):
        with review.tempfile.TemporaryDirectory() as name:
            root = review.Path(name).resolve()
            work = root / 'review'
            scratch = root / 'scratch'
            for folder in (work, scratch):
                (folder / 'candidate').mkdir(parents=True)
            out = scratch / 'candidate'
            (out / 'save').write_text('12')
            (out / 'link').symlink_to(out / 'save')
            (work / 'candidate/base').write_text('12')
            for invalid in ['../save', '/save', 'link', 'base']:
                with self.assertRaises(ValueError):
                    review.retain(scratch, work, 0, dict(artifact=invalid))
            row = dict(artifact='save')
            review.retain(scratch, work, 1, row)
            (out / 'save').write_text('13')
            self.assertEqual((work / row['retained']).read_text(), '12')
