import os


def safe_join(base, user_path):
    """Join an untrusted relative path onto base; never return a path outside base."""
    base = os.path.abspath(base)
    target = os.path.abspath(os.path.join(base, user_path))
    if os.path.commonpath([base, target]) != base:
        raise ValueError(f'path escapes base directory: {user_path!r}')
    return target
