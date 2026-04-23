import unittest
import tempfile
from pathlib import Path

from fim.snapshot import SnapshotManager
from fim.alert import AlertManager
from fim.scanner import Scanner


class DummyAlertManager(AlertManager):
    def __init__(self):
        # don't create log files during tests
        self.events = []

    def log_event(self, event):
        self.events.append(event)


class TestScanner(unittest.TestCase):
    def test_run_once_detects_modification(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            f = d / "a.txt"
            f.write_text("one")
            cfg = {"targets": [{"path": str(d), "recursive": True}], "attributes": ["size", "sha256", "mtime"]}
            sm = SnapshotManager()
            baseline = sm.create_snapshot(cfg)

            # modify
            f.write_text("two")

            alert = DummyAlertManager()
            scanner = Scanner(sm, alert, cfg)
            events = scanner.run_once(baseline)
            self.assertTrue(any(e["change_type"] == "modified" for e in events))
