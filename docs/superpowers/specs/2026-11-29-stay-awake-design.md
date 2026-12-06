# Stay Awake Panel Module — Design

## Intent
The user wants a cup icon in the GNOME top bar, like Omarchy's stay-awake control. One click must make the machine never sleep; another click restores normal sleep behaviour. State must survive shell restarts and reboots.

## Goals
- Panel cup indicator visible in GNOME Shell 51 top bar.
- Left click toggles stay-awake on/off immediately.
- While on, a blocking logind inhibitor covers `sleep`, `idle`, and `handle-lid-switch`.
- State persists via GSettings; reboot and shell restart restore previous state.
- Simple installer, unit/contract tests, integration test, README, GitHub repo.

## Non-goals
- No GNOME quick settings tile (panel button only).
- No GUI preferences window.
- No support for non-GNOME desktops or GNOME Shell < 45.
- No changing global gsettings power settings; the inhibitor alone is authoritative.

## Constraints
- GNOME Shell 51 ESM extension API.
- Extension UUID `stay-awake@hermes.local`.
- Schema `org.gnome.shell.extensions.stay-awake`, key `enabled`, boolean, default true.
- Extension must not leave orphan `systemd-inhibit`/`sleep` processes after disable or uninstall.
- Tests use Python stdlib unittest; no new Python dependencies.

## Parts
1. `extension.js` — indicator, click handler, state sync, subprocess lifecycle, watchdog.
2. `metadata.json` — UUID, shell version, settings schema.
3. `schemas/org.gnome.shell.extensions.stay-awake.gschema.xml` + compiled `gschemas.compiled`.
4. `bin/stay-awake-toggle` — CLI toggle for tests and scripted users.
5. `scripts/install.sh` — install, enable, uninstall support.
6. `tests/` — contract tests and integration toggle test.
7. `README.md`, `LICENSE`, `CHANGELOG.md`.

## Revision 2026-11-29

GNOME Shell caches its extension list at startup and cannot rescan a newly
installed extension on this Wayland session without a re-login. To keep the
core behaviour testable immediately and independent of shell restarts, the
inhibitor moved into a Python user service (`stay-awake.service` +
`stay-awake-daemon.py`). The extension is now a thin panel UI that writes the
same GSettings key. The daemon holds a `systemd-inhibit` lock around `/bin/cat`
with stdin held open; closing stdin releases it without orphan processes.

The watchdog from the original extension design is implemented in the daemon
instead, as a 20-second health check that restarts a dead inhibitor child and
cleans up its process group.

## Revision 2026-12-06 — Panel button fix

- Root cause: `PanelMenu.Button` is a `Clutter.Actor` and does not emit a
  `clicked` signal. The old handler threw `No signal 'clicked'` and left the
  extension in `State: ERROR`, so the button did not appear.
- Replaced the unicode label with a 24px SVG cup icon so the button aligns with
  the GNOME status area.
- Added primary-button filtering, hover/accessible state text, and an installer
  `reload` command.

## Builder's calls

- Use a 24px SVG cup icon so the button aligns with the GNOME status area; the
  old unicode label was too small.
- Keep the inhibitor process owned by the extension; no separate daemon.
- Default `enabled=true` because the user's standing preference is a machine that never sleeps while working.
