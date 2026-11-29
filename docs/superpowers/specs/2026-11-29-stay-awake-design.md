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

## Builder's calls
- Use a unicode cup glyph instead of an SVG because no suitable symbolic cup icon exists locally.
- Keep the inhibitor process owned by the extension; no separate daemon.
- Default `enabled=true` because the user's standing preference is a machine that never sleeps while working.
