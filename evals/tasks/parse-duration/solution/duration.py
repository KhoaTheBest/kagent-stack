import re

_DURATION = re.compile(r'(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?')


def parse_duration(text):
    """Parse a duration such as '1h30m', '45s' or '2h' into total seconds.

    Units are h, m and s. Each unit appears at most once, in that order,
    preceded by a non-negative integer. Raise ValueError for empty,
    malformed or out-of-order input.
    """
    match = _DURATION.fullmatch(text)
    if not text or match is None:
        raise ValueError(f'invalid duration: {text!r}')
    hours, minutes, seconds = (int(g) if g else 0 for g in match.groups())
    return hours * 3600 + minutes * 60 + seconds
