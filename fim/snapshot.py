"""Snapshot management: create, save, load, compare snapshots."""
from __future__ import annotations

import json
import os
import stat
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .utils import sha256_of_file


@dataclass
class FileState:
    path: str
    size: Optional[int]
    permissions: Optional[str]
    owner: Optional[str]
    mtime: Optional[float]
    sha256: Optional[str]

    def to_dict(self) -> Dict:
        return asdict(self)


class SnapshotManager:
    def create_snapshot(self, cfg: Dict) -> Dict[str, FileState]:
        targets = cfg.get("targets", [])
        attrs = cfg.get("attributes", [])
        excludes = cfg.get("exclude", [])
        files: Dict[str, FileState] = {}
        for t in targets:
            path = Path(t["path"])
            recursive = t.get("recursive", True)
            if path.is_dir():
                for root, _, filenames in os.walk(path):
                    rootp = Path(root)
                    for fname in filenames:
                        fpath = rootp / fname
                        if self._excluded(fpath, excludes):
                            continue
                        files[str(fpath)] = self._stat_file(fpath, attrs)
                    if not recursive:
                        break
            elif path.is_file():
                if not self._excluded(path, excludes):
                    files[str(path)] = self._stat_file(path, attrs)
        return files

    def _excluded(self, path: Path, patterns: List[str]) -> bool:
        # simple pattern matching using fnmatch
        import fnmatch

        for p in patterns:
            if fnmatch.fnmatch(str(path), p):
                return True
        return False

    def _stat_file(self, path: Path, attrs: List[str]) -> FileState:
        try:
            st = path.stat()
        except (PermissionError, FileNotFoundError):
            return FileState(str(path), None, None, None, None, None)

        size = st.st_size if "size" in attrs else None
        permissions = None
        if "permissions" in attrs:
            try:
                permissions = oct(st.st_mode & 0o777)[-3:]
            except Exception:
                permissions = None
        owner = None
        if "owner" in attrs:
            try:
                owner = getattr(st, "st_uid", None)
            except Exception:
                owner = None
        mtime = st.st_mtime if "mtime" in attrs else None
        sha = None
        if "sha256" in attrs or "hash" in attrs:
            sha = sha256_of_file(path)
        return FileState(str(path), size, permissions, owner, mtime, sha)

    def save(self, snapshot: Dict[str, FileState], path: Path) -> None:
        obj = {p: s.to_dict() for p, s in snapshot.items()}
        path.write_text(json.dumps(obj, indent=2))

    def backup_files(self, snapshot: Dict[str, FileState], backup_dir: Path) -> None:
        """Create timestamped backups for files in the snapshot under backup_dir.

        Backups are stored at: <backup_dir>/<relative_path>/<filename>.<timestamp>.bak
        """
        import shutil
        import time

        backup_dir.mkdir(parents=True, exist_ok=True)
        for p, state in snapshot.items():
            # skip files that couldn't be stat-ed
            if state.size is None:
                continue
            src = Path(p)
            if not src.exists():
                continue
            rel = src.as_posix().lstrip("/")
            # build target path
            ts = int(time.time())
            tar_dir = backup_dir.joinpath(Path(rel).parent)
            tar_dir.mkdir(parents=True, exist_ok=True)
            tar_name = f"{src.name}.{ts}.bak"
            tar_path = tar_dir / tar_name
            try:
                shutil.copy2(src, tar_path)
            except Exception:
                # best-effort: skip unreadable files
                continue

    def load(self, path: Path) -> Dict[str, FileState]:
        raw = json.loads(path.read_text())
        return {p: FileState(**v) for p, v in raw.items()}

    def compare(self, baseline: Dict[str, FileState], current: Dict[str, FileState]) -> List[Dict]:
        events: List[Dict] = []
        bs_keys = set(baseline.keys())
        cur_keys = set(current.keys())

        added = cur_keys - bs_keys
        deleted = bs_keys - cur_keys
        common = bs_keys & cur_keys

        for p in added:
            events.append({"timestamp": time.time(), "file": p, "change_type": "added", "details": current[p].to_dict()})

        for p in deleted:
            events.append({"timestamp": time.time(), "file": p, "change_type": "deleted", "details": baseline[p].to_dict()})

        for p in common:
            diffs = {}
            a = baseline[p]
            b = current[p]
            if a.size != b.size:
                diffs["size"] = {"old": a.size, "new": b.size}
            if a.permissions != b.permissions:
                diffs["permissions"] = {"old": a.permissions, "new": b.permissions}
            if a.owner != b.owner:
                diffs["owner"] = {"old": a.owner, "new": b.owner}
            if a.mtime != b.mtime:
                diffs["mtime"] = {"old": a.mtime, "new": b.mtime}
            if a.sha256 != b.sha256:
                diffs["sha256"] = {"old": a.sha256, "new": b.sha256}
            if diffs:
                events.append({"timestamp": time.time(), "file": p, "change_type": "modified", "details": diffs})
        return events
