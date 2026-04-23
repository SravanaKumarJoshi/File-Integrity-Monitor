import tempfile
from pathlib import Path
import unittest

from fim.snapshot import SnapshotManager
from fim.restorer import Restorer


class TestRestorer(unittest.TestCase):
    def test_backup_and_restore(self):
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            d = td_path / "data"
            d.mkdir()
            f = d / "a.txt"
            f.write_text("secret")

            cfg = {"targets": [{"path": str(d), "recursive": True}], "attributes": ["size", "sha256", "mtime" ]}
            sm = SnapshotManager()
            snap = sm.create_snapshot(cfg)

            # backup to backup_dir
            backup_dir = td_path / "backups"
            sm.backup_files(snap, backup_dir)

            # remove original
            f.unlink()
            self.assertFalse(f.exists())

            restorer = Restorer(backup_dir)
            ok = restorer.restore(f)
            self.assertTrue(ok)
            self.assertTrue(f.exists())
            self.assertEqual(f.read_text(), "secret")
