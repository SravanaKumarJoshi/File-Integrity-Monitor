import json
import tempfile
from pathlib import Path
import unittest

from fim.alert import AlertManager


class TestAlertManager(unittest.TestCase):
    def test_log_event_writes_json_and_log(self):
        with tempfile.TemporaryDirectory() as td:
            log_path = Path(td) / "fim_alerts.json"
            am = AlertManager(log_path=log_path)
            event = {"timestamp": 123.0, "file": "a.txt", "change_type": "modified", "details": {"size": {"old": 1, "new": 2}}}
            am.log_event(event)
            # read json
            data = json.loads(log_path.read_text())
            self.assertIn("events", data)
            self.assertTrue(any(e.get("file") == "a.txt" for e in data["events"]))
            # check human readable log
            human_log = log_path.parent / (log_path.stem + ".log")
            self.assertTrue(human_log.exists())
            txt = human_log.read_text()
            self.assertIn("MODIFIED", txt.upper())
