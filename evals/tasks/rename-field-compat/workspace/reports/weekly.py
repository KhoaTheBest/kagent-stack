"""Weekly report of pro-plan handles."""
from profiles import store


def pro_handles():
    return sorted(store.load(i)['user_name'] for i in store.all_ids() if store.load(i).get('plan') == 'pro')
