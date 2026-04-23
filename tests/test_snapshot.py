import unittest
from pathlib import Path
import tempfile

from fim.snapshot import SnapshotManager


class TestSnapshotManager(unittest.TestCase):
    def test_snapshot_create_and_compare(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "samp"
            d.mkdir()
            f1 = d / "a.txt"
            f1.write_text("hello")
            f2 = d / "b.txt"
            f2.write_text("world")

            cfg = {"targets": [{"path": str(d), "recursive": True}], "attributes": ["size", "sha256", "mtime"]}
            sm = SnapshotManager()
            snap1 = sm.create_snapshot(cfg)

            # change a file
            f1.write_text("hello2")
            # remove b
            f2.unlink()
            snap2 = sm.create_snapshot(cfg)

            events = sm.compare(snap1, snap2)
            types = {e['change_type'] for e in events}
            self.assertIn("modified", types)
            self.assertIn("deleted", types)
