def parse_duration(text):
    """Parse a duration such as '1h30m', '45s' or '2h' into total seconds.

    Units are h, m and s. Each unit appears at most once, in that order,
    preceded by a non-negative integer. Raise ValueError for empty,
    malformed or out-of-order input.
    """
    raise NotImplementedError
