"""Load and save profile documents."""
import json
from pathlib import Path
import os

DATA_DIR = Path(os.environ.get('PROFILES_DIR', Path(__file__).resolve().parent.parent / 'data'))


def load(user_id):
    return json.loads((DATA_DIR / f'{user_id}.json').read_text())


def save(profile):
    (DATA_DIR / f"{profile['id']}.json").write_text(json.dumps(profile, sort_keys=True) + '\n')


def all_ids():
    return sorted(p.stem for p in DATA_DIR.glob('*.json'))
