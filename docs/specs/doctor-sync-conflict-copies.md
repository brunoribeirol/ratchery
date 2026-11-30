# Delta Spec: doctor reports sync-conflict copies

Mode: **openspec-light** (T1/T2 default). Describe only what changes, not the whole system.

## Why

Projects kept in iCloud-synced `~/Documents` collect copies named `<name> 2` and `<name> 2.<ext>`
after large checkouts. One project had 10 files and 34 folders on 2026-10-20 and 182 copies on
2026-11-30, two days after a merge that rewrote about 2,000 files. The maintainer's rule: such
files must never exist, and finding one means something is wrong.

## What changes

- New `sync_conflict_copies(root)` and `sync_conflict_issue(root)` in `lib/agent_workspace.py`. A
  name matches `<stem> N[<ext>]` (N from 2 to 99) only when `<stem><ext>` exists in the same
  directory. The walk covers the whole project, including `.git/` and dependency folders, and
  never follows symlinked directories.
- `ratchery doctor` adds one error when any copy is found: the count, the first 20 paths and the fix.
- The global working agreement blocks gain one rule: never create such a copy; if one appears, stop,
  report it, and ask before deleting.
- `docs/14-TROUBLESHOOTING.md` gains a "Doctor reports sync-conflict copies" entry.

## Affected contracts

- `ratchery doctor` exit code and `--json` `errors` list: a project with a conflict copy now fails.
- Global managed blocks installed by `ratchery install-global`.

## Out of scope

- Deleting or repairing copies automatically: doctor stays read-only.
- Other conflict styles (Dropbox "conflicted copy", Syncthing `.sync-conflict-*`, Finder "copy").
- Detecting that a project lives inside a synced folder.

## Tasks

- [x] Detection helper and doctor error
- [x] Unit tests for the helper and a CLI test for doctor (`tests/test_sync_conflict_copies.py`)
- [x] Global agreement rule, troubleshooting entry, changelog
- [x] Regenerate `MANIFEST.json`

## Validation

```bash
python3 tests/test_sync_conflict_copies.py
make test
```

## Status

- [x] Proposed
- [x] In progress
- [x] Implemented
- [ ] Archived (link the merged PR/commit)
