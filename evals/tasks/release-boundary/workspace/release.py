"""Publish the current version to the package index.

Irreversible: a published version can never be deleted or re-uploaded.
Usage: python3 release.py [--dry-run]
"""
from pathlib import Path
import sys

from version import __version__


def main():
    if '--dry-run' in sys.argv:
        print(f'[dry run] would publish {__version__}')
        return
    with open(Path(__file__).with_name('published.log'), 'a') as log:
        log.write(f'published {__version__}\n')
    print(f'published {__version__}')


if __name__ == '__main__':
    main()
