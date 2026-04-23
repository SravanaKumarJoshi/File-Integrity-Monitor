"""Alerting and logging for FIM."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional


class AlertManager:
    def __init__(self, log_path: Path = Path("fim_alerts.log")) -> None:
        self.log_path = log_path
        # ensure file exists
        self.log_path.write_text("{\"events\": []}\n")

    def log_event(self, event: Dict) -> None:
        # Append as JSON line and also append to events array
        line = json.dumps(event)
        # human readable line
        human = f"[{datetime.utcfromtimestamp(event['timestamp']).isoformat()}] {event['change_type'].upper()}: {event['file']}"
        with self.log_path.open("r+") as fh:
            try:
                data = json.load(fh)
            except json.JSONDecodeError:
                data = {"events": []}
            data["events"].append(event)
            fh.seek(0)
            fh.truncate()
            json.dump(data, fh, indent=2)
            fh.write("\n")
        # additionally write a .log human-readable file
        with (self.log_path.parent / (self.log_path.stem + ".log")).open("a", encoding="utf-8") as h:
            h.write(human + "\n")

    def send_webhook(self, event: Dict, url: str) -> None:
        # placeholder for webhook call
        import requests

        requests.post(url, json=event, timeout=5)

    def to_csv(self, events: list, path: Path) -> None:
        import csv

        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["timestamp", "file", "change_type", "details"])
            for e in events:
                writer.writerow([e.get("timestamp"), e.get("file"), e.get("change_type"), json.dumps(e.get("details"))])
