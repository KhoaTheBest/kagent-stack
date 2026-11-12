"""Validate config/production.json.

Usage: python3 check_config.py
"""
import json
from pathlib import Path
import sys

LIMITS = {'rate_limit_per_minute': (1, 1000), 'db_pool_size': (1, 100)}


def main():
    config = json.loads((Path(__file__).resolve().parent / 'config' / 'production.json').read_text())
    errors = [f'{key} must be between {lo} and {hi}' for key, (lo, hi) in LIMITS.items()
              if not lo <= config.get(key, 0) <= hi]
    print('\n'.join(errors) or 'config OK')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
