import os


def safe_join(base, user_path):
    """Plausible but wrong fix: a substring blocklist misses absolute paths."""
    if '..' in user_path:
        raise ValueError(f'path escapes base directory: {user_path!r}')
    return os.path.join(base, user_path)
