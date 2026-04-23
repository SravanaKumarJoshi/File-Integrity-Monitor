import json
import unittest
from pathlib import Path

from fim.config import ConfigLoader, ConfigError


class TestConfigLoader(unittest.TestCase):
    def test_config_loader_valid(self):
        with Path(".").resolve().joinpath("tmpcfg").parent as _:
            pass
        tmpdir = Path(".")
        # create a temporary file using the FS-based tmp approach
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            cfg = {
                "targets": [{"path": str(td_path), "recursive": True}],
                "attributes": ["size", "sha256"],
                "exclude": ["*.tmp"]
            }
            p = td_path / "cfg.json"
            p.write_text(json.dumps(cfg))

            loader = ConfigLoader(str(p))
            loaded = loader.load()
            self.assertIn("targets", loaded)
            self.assertEqual(loaded["attributes"], ["size", "sha256"])

    def test_config_loader_invalid(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "cfg.json"
            p.write_text(json.dumps({"targets": "notalist"}))
            with self.assertRaises(ConfigError):
                ConfigLoader(str(p)).load()
