# Stay Awake

A one-click cup indicator for the GNOME top bar that keeps this machine awake.
One click blocks sleep, idle blanking and lid-suspend; another click restores
normal behaviour. The setting survives reboots and shell restarts.

## Requirements

- GNOME Shell 51
- systemd user session
- Python 3 with PyGObject (`gi`)

## Install

```bash
./scripts/install.sh install
```

The installer copies the extension, compiles its GSettings schema, installs the
daemon and user service, and adds the extension to your login extensions. On a
Wayland session the cup appears after your next login; the daemon starts
immediately.

## Use

- Click the ☕ cup in the top bar to toggle. It dims when stay-awake is off.
- CLI: `~/.local/bin/stay-awake-toggle {on|off|toggle|status}`

## How it works

`org.gnome.shell.extensions.stay-awake enabled` is the single source of truth.
The panel button writes that key. `stay-awake.service` runs
`bin/stay-awake-daemon.py`, which watches the key and holds a blocking
`systemd-inhibit` lock over `sleep`, `idle` and `handle-lid-switch`. The daemon
uses `/bin/cat` with its stdin held open; closing stdin releases the lock
cleanly, so no child process is orphaned. A 20-second watchdog restarts the
inhibitor if it dies unexpectedly. Override the schema directory with
`STAY_AWAKE_SCHEMA_DIR` when running from a source checkout.

## Tests

```bash
python3 -m unittest discover -s tests -v
STAY_AWAKE_INTEGRATION=1 python3 -m unittest tests.test_integration -v
```

The first suite checks artifact contracts and JavaScript syntax. The second
exercises the real daemon against logind and verifies inhibitor creation,
removal and clean shutdown.

## Uninstall

```bash
./scripts/install.sh uninstall
```

This stops the service, releases the inhibitor, removes installed files and
removes the extension from login extensions.
