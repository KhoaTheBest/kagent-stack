import unittest

from profiles import api


class ApiTests(unittest.TestCase):
    def test_handle(self):
        self.assertEqual(api.handle('u1'), '@alice')

    def test_display_name(self):
        self.assertEqual(api.display_name('u2'), 'Bob Ross')


if __name__ == '__main__':
    unittest.main()
