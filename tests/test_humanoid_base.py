import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import humanoid_base as base


class BaseOptions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.mesh = self.root / 'Master.BLEND'
        self.mesh.write_bytes(b'original')
        self.src = dict(id='A', path=self.mesh.name, object='Body', source='studio',
                        version='1', licence='owned', uses=['study'], sha256=base.digest(self.mesh))

    def test_optional(self):
        self.mesh.unlink()
        self.assertEqual(list(base.inventory(self.root)), [])
        self.assertFalse(any(p.suffix.lower() in base.FORMATS
                             for part in ('skills', 'references', 'scripts') for p in (ROOT / part).rglob('*')))

    def test_eligibility_is_per_source_and_use(self):
        others = [dict(self.src, id='B', object='Other'), dict(self.src, id='C', path='lost.fbx')]
        rows = base.verify(self.root, [self.src, *others], 'study')
        self.assertEqual([r['status'] for r in rows], ['inspect', 'inspect', 'missing file'])
        self.assertEqual(base.verify(self.root, [self.src], 'ship')[0]['status'], 'use not recorded')
        self.mesh.write_bytes(b'revision')
        self.assertEqual(base.verify(self.root, [self.src], 'study')[0]['status'], 'changed file')

    def test_inventory_and_boundaries(self):
        (self.root / 'ignore.md').touch()
        (self.root / 'alias.fbx').symlink_to(self.mesh)
        (self.root / 'linked').symlink_to(self.root, target_is_directory=True)
        self.assertEqual(list(base.inventory(self.root)), [dict(path=self.mesh.name, sha256=self.src['sha256'])])
        for p in ('../foreign.fbx', str(self.mesh), 'alias.fbx', 'linked/Master.BLEND'):
            self.assertNotEqual(base.verify(self.root, [dict(self.src, path=p)], 'study')[0]['status'], 'inspect')

    def test_require_metadata(self):
        for rows in ([], [self.src, self.src], [dict(self.src, licence='')]):
            with self.assertRaises(ValueError):
                base.verify(self.root, rows, 'study')
