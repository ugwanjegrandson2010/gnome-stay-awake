# Stay Awake Module — Task Plan

Goal: bugless GNOME Shell 51 panel indicator (cup) that toggles an always-on sleep inhibitor for this machine, with tests, installer, docs, GitHub repo, commit and push.

## Phases
1. PLAN (in progress) — design doc, implementation plan, findings/progress files.
2. BUILD — schema + metadata + indicator + inhibitor + watchdog, TDD slice by slice.
3. VERIFY — unit/contract tests, integration toggle test, live panel check, journal errors.
4. PUBLISH — git init, commit, create remote repo, push, verify remote.
5. BUG SWEEP — edge cases, fixes with regression tests, final verification.

## Decisions
- Platform: GNOME Shell 51 extension (ESM), JavaScript/GJS.
- UUID: stay-awake@hermes.local
- State: GSettings key `enabled` (default true), schema compiled inside extension dir.
- Inhibitor: `systemd-inhibit --what=sleep:idle:handle-lid-switch --mode=block`, spawned by extension via Gio.Subprocess.
- Icon: ☕ label in panel; left-click toggles.
- Old loose `hermes-stay-awake.service` on this host will be disabled after extension verified.

## Errors Encountered
| Error | Attempt | Resolution |
|-------|---------|------------|
| npx ui-skills categories timed out (150s) | 1 | Skipped; used native GNOME panel API and gjs.guide docs |
| pytest module missing | 1 | Use Python stdlib unittest |
