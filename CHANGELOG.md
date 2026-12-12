# Changelog

## Unreleased — 2026-12-06

- Fixed the panel being hidden by `State: ERROR`: removed the
  `St.Icon.set_tooltip_text()` call, which does not exist in GNOME 51, and
  replaced it with a popup menu that shows ON/OFF and a toggle item. Added a
  slashed "off" cup icon so the state is visible without opening the menu.
- Updated the behavior test: the fake `St.Icon` no longer provides the missing
  tooltip method, so the old regression cannot pass against a stub that the
  live shell rejects.
- `install.sh reload` now copies updated files, recompiles the schema, and
  clears any stale `disabled-extensions` entry so the extension cannot be left
  disabled by a reinstall/reload.
- Fixed the panel button not loading at all: `this.path` is a plain string on
  GNOME 45+, so `this.path.get_child(...)` threw before the button was created.
  The icon path now comes from `this.dir` (the `Gio.File`), and a regression
  test guards against reverting to the string API.
- Fixed the panel button: `PanelMenu.Button` has no `clicked` signal. The old
  handler aborted `enable()` and left the extension in `State: ERROR`. The
  extension now handles `button-press-event` and filters for the primary mouse
  button.
- Replaced the 17px unicode cup label with a 24px SVG cup icon so the button
  aligns with the GNOME status area.
- Added hover/accessible state text and an installer `reload` command.

## 0.1.0 — 2026-11-29

- Initial GNOME Shell 51 cup indicator extension.
- GSettings-backed persistent toggle.
- User service and daemon holding a blocking logind inhibitor.
- Contract tests, live integration tests and installer.
