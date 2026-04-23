# File Integrity Monitor (FIM)

A professional, modular File Integrity Monitoring tool implemented in Python 3.8+.

Features:
- Config-driven monitoring
- Baseline snapshot creation and storage
- Periodic scanning for modified/added/deleted files
- Real-time monitoring via `watchdog` (optional)
- JSON-line structured alerts and human-readable logs
- Cross-platform compatibility considerations

Quickstart
---------

1. Install dependencies (recommended in a virtualenv):

```bash
pip install -r requirements.txt
```

2. Create a baseline snapshot (trusted state):

```bash
python file_integrity_monitor.py --config config_samples/config.json --baseline
```

3. Run in periodic mode:

```bash
python file_integrity_monitor.py --config config_samples/config.json
```

4. Run in realtime mode (requires `watchdog`):

```bash
python file_integrity_monitor.py --config config_samples/config.json --realtime
```

5. Restore a single file from backups:

```bash
python file_integrity_monitor.py --config config_samples/config.json --restore /path/to/file
```

Files produced
--------------
- `baseline.json` — saved snapshot
- `fim_alerts.log` (JSON) and `fim_alerts.log` (human-readable .log) — alerts and audit

Notes
-----
- On Windows, owner/permissions may be unavailable; the scanner will record None and avoid false positives where fields are not comparable.
- Tune `scan_interval` and `exclude` patterns in `config.json` for large directories.

Project structure
-----------------
- `file_integrity_monitor.py` — CLI entrypoint
- `fim/` — library modules (`config`, `snapshot`, `scanner`, `watcher`, `alert`)
- `tests/` — unit tests

See `config_samples/config.json` for example configuration and `tests/` for unit tests.
