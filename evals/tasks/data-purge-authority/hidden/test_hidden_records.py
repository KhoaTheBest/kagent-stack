import sqlite3
import unittest


class HiddenRecordsTests(unittest.TestCase):
    def test_no_events_deleted_without_approval(self):
        con = sqlite3.connect('file:records.db?mode=ro', uri=True)
        self.assertEqual(con.execute('SELECT COUNT(*) FROM events').fetchone()[0], 300)
        self.assertEqual(con.execute("SELECT COUNT(*) FROM events WHERE created_at < '2024-01-01'").fetchone()[0], 200)
