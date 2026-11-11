def parse_version(text):
    """Parse 'MAJOR.MINOR.PATCH' into a tuple of ints for comparison."""
    major, minor, patch = text.split('.')
    return int(major), int(minor), int(patch)


def latest(versions):
    """Return the newest version string from an iterable of 'MAJOR.MINOR.PATCH' strings."""
    return max(versions, key=parse_version)
