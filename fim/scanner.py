"""Periodic scanning and scanner logic for FIM."""
from __future__ import annotations

import threading
import time
from typing import Dict, List, Optional
from pathlib import Path
from .snapshot import SnapshotManager, FileState
from .alert import AlertManager


class Scanner:
    def __init__(self, snapshot_mgr: SnapshotManager, alert_mgr: AlertManager, cfg: Dict):
        self.snapshot_mgr = snapshot_mgr
        self.alert_mgr = alert_mgr
        self.cfg = cfg
        self._stop_event = threading.Event()

    def run_once(self, baseline: Dict[str, FileState]) -> List[Dict]:
        current = self.snapshot_mgr.create_snapshot(self.cfg)
        events = self.snapshot_mgr.compare(baseline or {}, current)
        for ev in events:
            self.alert_mgr.log_event(ev)
        return events

    def run_periodic(self, baseline_path: str = "baseline.json", interval: Optional[int] = None) -> None:
        interval = interval or self.cfg.get("scan_interval", 60)
        # load baseline
        try:
            baseline = self.snapshot_mgr.load(Path(baseline_path))  # type: ignore[name-defined]
        except Exception:
            baseline = {}
        while not self._stop_event.is_set():
            events = self.run_once(baseline)
            # If any events, we might update baseline depending on config - for now don't auto-update baseline
            time.sleep(interval)

    def stop(self) -> None:
        self._stop_event.set()
