#!/usr/bin/env python3
"""CLI entrypoint for the File Integrity Monitor (FIM)."""
from __future__ import annotations

import argparse
import logging
import sys
import time
from pathlib import Path
from fim.config import ConfigLoader
from fim.snapshot import SnapshotManager
from fim.alert import AlertManager

LOG = logging.getLogger("fim")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="File Integrity Monitor (FIM)")
    parser.add_argument("--config", "-c", required=True, help="Path to config.json")
    parser.add_argument("--realtime", action="store_true", help="Enable realtime monitoring (watchdog)")
    parser.add_argument("--baseline", action="store_true", help="Create baseline snapshot and exit")
    parser.add_argument("--restore", type=str, default=None, help="Restore a file from backups: --restore <path>")
    parser.add_argument("--scan-interval", type=int, default=None, help="Override scan interval in seconds")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="[%(asctime)s] %(levelname)s: %(message)s")

    cfg_path = Path(args.config)
    if not cfg_path.exists():
        LOG.error("Config file not found: %s", cfg_path)
        sys.exit(2)

    cfg = ConfigLoader(str(cfg_path)).load()

    if args.scan_interval is not None:
        cfg["scan_interval"] = args.scan_interval

    alert_mgr = AlertManager(log_path=Path("fim_alerts.log"))
    snapshot_mgr = SnapshotManager()

    if args.baseline:
        LOG.info("Creating baseline snapshot...")
        snapshot = snapshot_mgr.create_snapshot(cfg)
        snapshot_mgr.save(snapshot, Path("baseline.json"))
        # optionally backup files to backup_dir
        backup_dir = cfg.get("backup_dir")
        if backup_dir:
            from pathlib import Path as _P

            try:
                snapshot_mgr.backup_files(snapshot, _P(backup_dir))
                LOG.info("Backups created under %s", backup_dir)
            except Exception as e:
                LOG.warning("Failed to create backups: %s", e)
        LOG.info("Baseline saved to baseline.json")
        return

    # handle restore request
    if args.restore:
        from fim.restorer import Restorer

        restorer = Restorer(cfg.get("backup_dir"))
        target = Path(args.restore)
        LOG.info("Attempting restore for %s...", target)
        ok = restorer.restore(target)
        if ok:
            LOG.info("Restored %s from backups", target)
        else:
            LOG.error("Restore failed for %s", target)
        return

    # load baseline
    baseline = {}
    baseline_path = Path("baseline.json")
    if baseline_path.exists():
        try:
            baseline = snapshot_mgr.load(baseline_path)
        except Exception as e:
            LOG.error("Failed to load baseline: %s", e)
            baseline = {}
    else:
        LOG.warning("No baseline found. Consider running with --baseline to create a trusted snapshot.")

    # create scanner
    from fim.scanner import Scanner
    scanner = Scanner(snapshot_mgr, alert_mgr, cfg)

    if args.realtime:
        try:
            from fim.watcher import Watcher

            def cb(_path: str) -> None:
                LOG.info("Watcher triggered for %s, running quick scan", _path)
                scanner.run_once(baseline)

            watcher = Watcher(cfg.get("targets", []), cb)
            LOG.info("Starting realtime watcher...")
            watcher.start()
        except Exception as e:  # watchdog not installed or init error
            LOG.warning("Realtime watcher unavailable: %s", e)

    # periodic scanning loop (runs until interrupted)
    LOG.info("Starting periodic scans (interval=%s seconds)", cfg.get("scan_interval", 60))
    try:
        while True:
            events = scanner.run_once(baseline)
            if events:
                LOG.info("Detected %d events", len(events))
            time.sleep(cfg.get("scan_interval", 60))
    except KeyboardInterrupt:
        LOG.info("Shutting down...")
        try:
            watcher.stop()  # type: ignore
        except Exception:
            pass


if __name__ == "__main__":
    main()
