"""Config loading and validation for FIM."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


class ConfigError(RuntimeError):
    pass


class ConfigLoader:
    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self._cfg: Dict[str, Any] = {}

    def load(self) -> Dict[str, Any]:
        raw = json.loads(self.path.read_text())
        self._cfg = raw
        self._apply_defaults()
        self.validate()
        return self._cfg

    def _apply_defaults(self) -> None:
        self._cfg.setdefault("attributes", ["size", "permissions", "owner", "sha256", "mtime"])
        self._cfg.setdefault("exclude", [])
        self._cfg.setdefault("scan_interval", 60)
        self._cfg.setdefault("grace_period_seconds", 2)

    def validate(self) -> None:
        if not isinstance(self._cfg.get("targets"), list):
            raise ConfigError("'targets' must be a list of {path, recursive} entries")
        for t in self._cfg["targets"]:
            if "path" not in t:
                raise ConfigError("Each target must include a 'path' key")
            # allow strings or dicts
        # attributes must be a list of strings
        if not all(isinstance(a, str) for a in self._cfg.get("attributes", [])):
            raise ConfigError("'attributes' must be a list of strings")
