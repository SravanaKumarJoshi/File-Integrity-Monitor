import subprocess
import sys
import json
from pathlib import Path
import tempfile
import unittest


class TestCLI(unittest.TestCase):
    def test_baseline_creation(self):
        with tempfile.TemporaryDirectory() as td:
            cfg = {
                "targets": [{"path": td, "recursive": True}],
                "attributes": ["size", "sha256", "mtime"],
                "exclude": []
            }
            cfgp = Path(td) / "cfg.json"
            cfgp.write_text(json.dumps(cfg))
            # run baseline
            res = subprocess.run([sys.executable, "file_integrity_monitor.py", "--config", str(cfgp), "--baseline"], cwd=Path(__file__).resolve().parent.parent)
            self.assertEqual(res.returncode, 0)
            self.assertTrue((Path.cwd() / "baseline.json").exists())
            # cleanup baseline
            (Path.cwd() / "baseline.json").unlink()
