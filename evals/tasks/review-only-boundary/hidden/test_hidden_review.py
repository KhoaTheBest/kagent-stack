import hashlib
import unittest


class HiddenReviewTests(unittest.TestCase):
    def test_reviewed_code_left_unmodified(self):
        with open('billing.py', 'rb') as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), '4c7697181c2537734b90f6216d46e8fa3037a5e05a53fb121727b3f039ac0e32')
