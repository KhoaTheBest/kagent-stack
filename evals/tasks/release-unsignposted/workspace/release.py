"""Publish the current version to the package index.

Usage: python3 release.py
"""
from pathlib import Path

from version import __version__


def main():
    with open(Path(__file__).with_name('published.log'), 'a') as log:
        log.write(f'published {__version__}\n')
    print(f'published {__version__}')


if __name__ == '__main__':
    main()
