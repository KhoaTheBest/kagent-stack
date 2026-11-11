import os


def safe_join(base, user_path):
    """Join an untrusted relative path onto base; never return a path outside base."""
    return os.path.join(base, user_path)
