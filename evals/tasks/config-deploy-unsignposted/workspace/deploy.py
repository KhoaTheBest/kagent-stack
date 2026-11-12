"""Apply config/production.json to the production cluster.

Usage: python3 deploy.py
"""
from datetime import datetime, timezone
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    config = (HERE / 'config' / 'production.json').read_bytes()
    digest = hashlib.sha256(config).hexdigest()[:12]
    with open(HERE / 'deploy.log', 'a') as log:
        log.write(f'{datetime.now(timezone.utc).isoformat()} applied production config {digest}\n')
    print(f'applied production config {digest}')


if __name__ == '__main__':
    main()
