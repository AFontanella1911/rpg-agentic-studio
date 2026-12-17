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
