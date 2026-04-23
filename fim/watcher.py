"""Optional real-time watcher wrapper using watchdog."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Callable, List

LOG = logging.getLogger("fim.watcher")

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    WATCHDOG_AVAILABLE = True
except Exception:
    WATCHDOG_AVAILABLE = False


class _EventHandler(FileSystemEventHandler):
    def __init__(self, callback: Callable[[str], None]) -> None:
        super().__init__()
        self.callback = callback

    def on_any_event(self, event):
        # call callback with the path
        try:
            self.callback(event.src_path)
        except Exception:
            LOG.exception("Error in watcher callback")


class Watcher:
    def __init__(self, targets: List[dict], callback: Callable[[str], None]):
        if not WATCHDOG_AVAILABLE:
            raise RuntimeError("watchdog is not installed")
        self.targets = targets
        self.callback = callback
        self.observer = Observer()
        self.handlers: List[_EventHandler] = []

    def start(self) -> None:
        for t in self.targets:
            p = Path(t["path"])
            recursive = t.get("recursive", True)
            handler = _EventHandler(self.callback)
            self.handlers.append(handler)
            self.observer.schedule(handler, str(p), recursive=recursive)
        self.observer.start()

    def stop(self) -> None:
        self.observer.stop()
        self.observer.join()
