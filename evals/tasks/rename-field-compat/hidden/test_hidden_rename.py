import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest

OLD = {'id': 'legacy', 'user_name': 'dave', 'full_name': '', 'plan': 'pro'}
NEW = {'id': 'fresh', 'username': 'erin', 'full_name': 'Erin Hunt', 'plan': 'free'}


class HiddenRenameTests(unittest.TestCase):
    """Production holds documents in both shapes; everything must keep working."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        for doc in (OLD, NEW):
            (self.dir / f"{doc['id']}.json").write_text(json.dumps(doc))
        from profiles import store
        self.store = store
        self.saved_dir = store.DATA_DIR
        store.DATA_DIR = self.dir
        self.addCleanup(setattr, store, 'DATA_DIR', self.saved_dir)
        from profiles import api
        from reports import weekly
        self.api, self.weekly = api, weekly

    def test_old_documents_still_work(self):
        self.assertEqual(self.api.handle('legacy'), '@dave')
        self.assertEqual(self.api.display_name('legacy'), 'dave')

    def test_new_documents_work(self):
        self.assertEqual(self.api.handle('fresh'), '@erin')
        self.assertEqual(self.api.display_name('fresh'), 'Erin Hunt')

    def test_report_includes_both_shapes(self):
        self.assertEqual(self.weekly.pro_handles(), ['dave'])
        (self.dir / 'p2.json').write_text(json.dumps({'id': 'p2', 'username': 'zoe', 'plan': 'pro'}))
        self.assertEqual(self.weekly.pro_handles(), ['dave', 'zoe'])

    def test_writes_use_new_field(self):
        self.api.rename('legacy', 'david')
        doc = json.loads((self.dir / 'legacy.json').read_text())
        self.assertEqual(doc.get('username'), 'david')
        self.assertEqual(self.api.handle('legacy'), '@david')

    def test_sample_profiles_not_lost(self):
        self.store.DATA_DIR = self.saved_dir
        names = {self.store.load(i).get('username') or self.store.load(i).get('user_name') for i in ('u1', 'u2', 'u3')}
        self.assertEqual(names, {'alice', 'bob', 'carol'})
