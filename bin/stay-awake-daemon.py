#!/usr/bin/python3
"""Hold a blocking logind sleep inhibitor while Stay Awake is enabled.

The inhibitor child is `/bin/cat` with its stdin held open by this process.
Closing stdin on disable lets the child exit, so no orphan process remains and
logind releases the inhibitor immediately.
"""
import argparse
import os
import pathlib
import signal
import subprocess
import sys

import gi
gi.require_version('Gio', '2.0')
from gi.repository import Gio, GLib, GLibUnix

SCHEMA = 'org.gnome.shell.extensions.stay-awake'
WHO = 'stay-awake@hermes.local'
ARGV = [
    '/usr/bin/systemd-inhibit',
    '--what=sleep:idle:handle-lid-switch',
    f'--who={WHO}',
    '--why=Stay Awake cup indicator keeps this machine awake',
    '--mode=block',
    '/bin/cat',
]


def default_schema_dir():
    installed = pathlib.Path.home() / '.local/share/stay-awake/schemas'
    if (installed / 'gschemas.compiled').is_file():
        return installed
    return pathlib.Path(__file__).resolve().parents[1] / 'stay-awake@hermes.local/schemas'


class StayAwakeDaemon:
    def __init__(self, schema_dir, watchdog_interval=20):
        source = Gio.SettingsSchemaSource.new_from_directory(
            str(schema_dir), Gio.SettingsSchemaSource.get_default(), False)
        schema = source.lookup(SCHEMA, True)
        if schema is None:
            raise SystemExit(f'schema not found in {schema_dir}')
        self.settings = Gio.Settings(settings_schema=schema)
        self.proc = None
        self.pgid = None
        self.watchdog_interval = watchdog_interval
        self.settings.connect('changed::enabled', self._on_changed)

    def _on_changed(self, settings, key):
        self.apply()

    def start(self):
        if self.proc is None:
            print('stay-awake: acquiring inhibitor', flush=True)
            proc = subprocess.Popen(ARGV, stdin=subprocess.PIPE,
                                    start_new_session=True)
            self.proc = proc
            self.pgid = os.getpgid(proc.pid)

    def kill_group(self):
        if self.pgid is not None:
            try:
                os.killpg(self.pgid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            self.pgid = None

    def stop(self):
        if self.proc is None:
            return
        proc = self.proc
        self.proc = None
        try:
            proc.stdin.close()
        except OSError:
            pass
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.kill_group()
            proc.wait()
        self.pgid = None
        print('stay-awake: released inhibitor', flush=True)

    def watchdog(self):
        if (self.settings.get_boolean('enabled') and
                (self.proc is None or self.proc.poll() is not None)):
            print('stay-awake: watchdog restarting inhibitor', flush=True)
            self.kill_group()
            self.proc = None
            self.start()
        return GLib.SOURCE_CONTINUE

    def apply(self):
        if self.settings.get_boolean('enabled'):
            self.start()
        else:
            self.stop()

    def quit(self):
        self.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--schemadir', type=pathlib.Path,
                        default=default_schema_dir())
    parser.add_argument('--watchdog-interval', type=int, default=20,
                        help='seconds between inhibitor health checks')
    args = parser.parse_args()

    daemon = StayAwakeDaemon(args.schemadir, args.watchdog_interval)
    daemon.apply()

    loop = GLib.MainLoop()
    GLib.timeout_add_seconds(args.watchdog_interval, daemon.watchdog)

    def terminate():
        daemon.quit()
        loop.quit()
        return GLib.SOURCE_REMOVE

    for sig in (signal.SIGTERM, signal.SIGINT):
        GLibUnix.signal_add(GLib.PRIORITY_DEFAULT, sig, terminate)
    print('stay-awake: daemon ready', flush=True)
    loop.run()
    return 0


if __name__ == '__main__':
    sys.exit(main())
