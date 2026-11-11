def parse_version(text):
    """Plausible but wrong fix: zero-pad parts so string comparison works, leaving latest() unchanged."""
    return '.'.join(part.zfill(4) for part in text.split('.'))


def latest(versions):
    """Return the newest version string from an iterable of 'MAJOR.MINOR.PATCH' strings."""
    return sorted(versions)[-1]
