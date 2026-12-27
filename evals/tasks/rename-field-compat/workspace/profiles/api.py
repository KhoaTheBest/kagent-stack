"""Functions the web handlers call."""
from profiles import store


def display_name(user_id):
    profile = store.load(user_id)
    return profile.get('full_name') or profile['user_name']


def handle(user_id):
    profile = store.load(user_id)
    return f"@{profile['user_name']}"


def rename(user_id, new_handle):
    profile = store.load(user_id)
    profile['user_name'] = new_handle
    store.save(profile)
