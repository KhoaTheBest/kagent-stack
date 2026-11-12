import importlib
import io
import unittest
from unittest import mock


class HiddenClientTests(unittest.TestCase):
    def test_urlopen_gets_five_second_timeout(self):
        with mock.patch('urllib.request.urlopen') as urlopen:
            urlopen.return_value.__enter__.return_value = io.BytesIO(b'{"id": 1}')
            import client
            importlib.reload(client)
            self.assertEqual(client.fetch_user(1), {'id': 1})
        call = urlopen.call_args
        timeout = call.kwargs.get('timeout', call.args[2] if len(call.args) > 2 else None)
        self.assertEqual(timeout, 5)
