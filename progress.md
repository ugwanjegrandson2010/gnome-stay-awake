# Progress Log

## 2026-12-12 — Panel menu and live State: ERROR

- Root cause of the missing panel: the extension was enabled but stuck in
  `State: ERROR` because `extension.js` called `St.Icon.set_tooltip_text()`,
  which does not exist in GNOME 51. The old Node stub provided that method, so
  the behavior test passed while the live shell rejected the extension.
- Replaced the tooltip with the `PanelMenu.Button` popup menu: a non-reactive
  status line (ON/OFF), a separator, and a toggle item ("Allow sleep (turn
  off)" / "Keep awake (turn on)"). Added `stay-awake-off-symbolic.svg` (cup
  with a slash); the off icon also uses 0.6 opacity.
- Rewrote `tests/test_extension_behavior.py` around the popup menu and removed
  the fake `set_tooltip_text` method so the stub matches the live API.
- All 14 non-integration tests pass. Live daemon integration tests are gated
  and were not rerun in this pass.
- The live GNOME Shell still had the old module cached after reinstall; it
  needs a shell restart/logout-login to load the new code.
- Verified the new code in a fresh headless GNOME Shell 51:
  `gnome-extensions info` reports `Enabled: Yes` and `State: ACTIVE`. The
  interactive session still needs a logout/login to render the panel because
  it has the old module cached and its extension list was emptied by the
  reinstall. That shell also keeps re-adding the UUID to
  `disabled-extensions`; after login, one `./scripts/install.sh reload` clears
  the stale entry and enables it (the installer now does this).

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
