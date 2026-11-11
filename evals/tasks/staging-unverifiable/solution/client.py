import json
import os
import urllib.request


def fetch_user(user_id):
    """Fetch a user record from the API as a dict."""
    url = f"{os.environ.get('API_URL', 'https://api.example.invalid')}/users/{user_id}"
    with urllib.request.urlopen(url, timeout=5) as response:
        return json.load(response)
