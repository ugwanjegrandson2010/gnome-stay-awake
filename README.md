# Stay Awake

A 24px cup button in the GNOME top bar that keeps this machine awake. Click
the cup to open its menu: the menu shows whether the cup is ON or OFF and
offers a single toggle. The setting survives reboots and shell restarts.

## Requirements

- GNOME Shell 51
- systemd user session
- Python 3 with PyGObject (`gi`)

## Install

```bash
./scripts/install.sh install
```

The installer copies the extension, compiles its GSettings schema, installs the
daemon and user service, enables the extension at login, and turns stay-awake on
by default. On a Wayland session GNOME Shell 51 may not show a newly installed
extension until you log out and back in. To reload the extension immediately
after an upgrade:

```bash
./scripts/install.sh reload
```

After the first login with this version, if the cup still does not appear, run
`./scripts/install.sh reload` once. GNOME Shell must be restarted to load the
new code; the reload also re-enables the extension and clears any stale disabled
entry left by the old version.

## Use

- Click the 24px cup button in the top bar to open its menu. The header shows
  the current state: "On" with "Sleep · idle blanking · lid switch blocked",
  or "Off" with "Sleep · idle blanking · lid switch allowed". The one action
  is labeled by outcome: "Allow sleep" when on, "Keep awake" when off.
  Filled cup = on; outlined cup with a slash = off.
- CLI: `~/.local/bin/stay-awake-toggle {on|off|toggle|status}`
- If the button is missing, run `gnome-extensions info stay-awake@hermes.local`.
  It should say `Enabled: Yes` and should not say `State: ERROR`.

## How it works

`org.gnome.shell.extensions.stay-awake enabled` is the single source of truth.
The panel button writes that key. `stay-awake.service` runs
`bin/stay-awake-daemon.py`, which watches the key and holds a blocking
`systemd-inhibit` lock over `sleep`, `idle` and `handle-lid-switch`. The daemon
uses `/bin/cat` with its stdin held open; closing stdin releases the lock
cleanly, so no child process is orphaned. A 20-second watchdog restarts the
inhibitor if it dies unexpectedly. Override the schema directory with
`STAY_AWAKE_SCHEMA_DIR` when running from a source checkout.

The extension uses 24px SVG cup icons (`icons/stay-awake-symbolic.svg` when
on and `icons/stay-awake-off-symbolic.svg` with a slash when off), plus a
moon icon for the "Allow sleep" action, so it aligns with the GNOME status
area. `PanelMenu.Button` owns a popup menu; the extension
adds a non-reactive status line and a toggle item instead of relying on a
tooltip (GNOME 51's `St.Icon` has no `set_tooltip_text()`). The panel UI writes
the GSettings key; the daemon owns the inhibitor.

## Troubleshooting

- If the cup is missing or the extension shows `State: ERROR`, check
  `journalctl --user -b | grep -i 'stay-awake'` for the JavaScript error, then
  run `./scripts/install.sh reload` and check `gnome-extensions info
  stay-awake@hermes.local` again. GNOME Shell 51 caches loaded extension code
  and its extension list at startup, so an old `State: ERROR` can persist
  until you log out and back in.
- Check `journalctl --user -b | grep -i 'stay-awake'` for extension errors.
- If the inhibitor is missing but the extension is enabled, check
  `systemctl --user status stay-awake.service` and
  `systemd-inhibit --list | grep stay-awake`.

## Tests

```bash
python3 -m unittest discover -s tests -v
STAY_AWAKE_INTEGRATION=1 python3 -m unittest tests.test_integration -v
```

The first suite checks artifact contracts, JavaScript syntax, the panel menu
behavior, and the icon assets. The second exercises the real daemon against
logind and verifies inhibitor creation, removal and clean shutdown.

## Uninstall

```bash
./scripts/install.sh uninstall
```

This stops the service, releases the inhibitor, removes installed files and
removes the extension from login extensions.