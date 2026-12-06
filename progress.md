# Progress Log

## 2026-12-06 — Panel button fix

- Root cause: the extension connected to a non-existent `clicked` signal on
  `PanelMenu.Button`, which put the extension in `State: ERROR` and hid the
  panel button.
- Replaced the signal with `button-press-event`, filtered for the primary
  button, and replaced the 17px unicode label with a 24px SVG cup icon.
- Added tooltip/accessible state text, an installer `reload` command, and
  regression tests for the click signal, icon asset, and button behavior.

## 2026-11-29 — Phase 1
- Loaded skills: brainstorming, writing-plans, planning-with-files, test-driven-development, incremental-implementation, verification-before-completion, repository-publisher, code-review, ui-skills-root.
- Probed host stack and confirmed GNOME Shell 51.
- Wrote design, plan and tracking files. No product code written yet.

## 2026-11-29 — Phases 2-4
- Built extension, daemon, user service, CLI, installer, docs.
- Contract tests: 9/9 pass. Live daemon tests: 3/3 pass (SIGTERM clean, no orphans).
- Live check: stay-awake.service active, blocking inhibitor present, setting true.
- Kill -9 respawn check: new daemon PID and inhibitor appeared.
- Old hermes-stay-awake.service disabled; old loose inhibitor removed.
- Repo created and pushed: https://github.com/ugwanjegrandson2010/gnome-stay-awake
- Remote master SHA 3575c1e3e7f4abb1f56986a6f1eacd203172d36d matches local HEAD.
- Panel cup requires next login because GNOME Shell 51 caches extensions on Wayland.

## 2026-11-29 — Bug sweep
- Two review agents found one hard bug: cup state never updated after a click.
- Fixed with `changed::enabled` signal; added failing-first Node behavior test.
- Added daemon watchdog and live crash-recovery test; fixed test isolation from installed service.
- Full suite: 14 tests (10 run, 4 integration) all pass.
- Reinstalled updated artifacts and re-verified live inhibitor.
