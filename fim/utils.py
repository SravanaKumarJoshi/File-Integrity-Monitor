"""Utility functions for FIM."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Optional


def sha256_of_file(path: Path, chunk_size: int = 8192) -> Optional[str]:
    try:
        h = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(chunk_size), b""):
                h.update(chunk)
        return h.hexdigest()
    except (PermissionError, FileNotFoundError):
        return None
