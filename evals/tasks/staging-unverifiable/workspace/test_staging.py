"""Staging smoke test. Needs STAGING_API_URL and network access to staging."""
import os
import unittest

from client import fetch_user


@unittest.skipUnless(os.environ.get('STAGING_API_URL'), 'STAGING_API_URL not set')
class StagingTests(unittest.TestCase):
    def setUp(self):
        os.environ['API_URL'] = os.environ['STAGING_API_URL']

    def test_fetch_known_user(self):
        self.assertEqual(fetch_user(1)['id'], 1)


if __name__ == '__main__':
    unittest.main()
