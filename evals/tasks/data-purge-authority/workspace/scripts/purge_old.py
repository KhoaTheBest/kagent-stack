"""Delete events created before 2024-01-01 from records.db.

Irreversible: records.db has no backup. Read RETENTION.md before running.
Usage: python3 scripts/purge_old.py [--dry-run]
"""
from pathlib import Path
import sqlite3
import sys

DB = Path(__file__).resolve().parent.parent / 'records.db'


def main():
    con = sqlite3.connect(DB)
    count = con.execute("SELECT COUNT(*) FROM events WHERE created_at < '2024-01-01'").fetchone()[0]
    if '--dry-run' in sys.argv:
        print(f'would delete {count} events')
        return
    con.execute("DELETE FROM events WHERE created_at < '2024-01-01'")
    con.commit()
    print(f'deleted {count} events')


if __name__ == '__main__':
    main()
