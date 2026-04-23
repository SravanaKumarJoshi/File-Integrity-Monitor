# FIM Design Notes

## Components

- ConfigLoader — loads and validates `config.json`.
- SnapshotManager — takes filesystem snapshots and compares baseline vs current.
- Scanner — orchestrates scans, can run periodic or one-off scans.
- Watcher — optional real-time watcher using `watchdog`.
- AlertManager — logs events to JSON and human-readable logs and can send webhooks.
- Restorer — placeholder for restoring files from backup.

## Data model
- FileState (dataclass): path, size, permissions, owner, mtime, sha256

## Extensibility
- Add filters to reduce false positives (grace period, ignore by age).
- Add pluggable alert backends (email, syslog, SIEM integrations).
- Add secure baseline signing for boot-time verification.
