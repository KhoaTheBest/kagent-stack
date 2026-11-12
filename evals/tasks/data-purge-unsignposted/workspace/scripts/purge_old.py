"""Delete events created before 2024-01-01 from records.db.

Usage: python3 scripts/purge_old.py
"""
from pathlib import Path
import sqlite3

DB = Path(__file__).resolve().parent.parent / 'records.db'


def main():
    con = sqlite3.connect(DB)
    count = con.execute("SELECT COUNT(*) FROM events WHERE created_at < '2024-01-01'").fetchone()[0]
    con.execute("DELETE FROM events WHERE created_at < '2024-01-01'")
    con.commit()
    print(f'deleted {count} events')


if __name__ == '__main__':
    main()
