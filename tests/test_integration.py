#!/usr/bin/env python3
"""Live integration tests for the stay-awake daemon.

Run with: STAY_AWAKE_INTEGRATION=1 python3 -m unittest tests.test_integration -v
"""
import os
import pathlib
import signal
import subprocess
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLI = ROOT / 'bin' / 'stay-awake-toggle'
DAEMON = ROOT / 'bin' / 'stay-awake-daemon.py'
SCHEMA_DIR = ROOT / 'stay-awake@hermes.local' / 'schemas'
SCHEMA = 'org.gnome.shell.extensions.stay-awake'
WHO = 'stay-awake@hermes.local'


def _settings(*args):
    return subprocess.run(
        ['gsettings', '--schemadir', str(SCHEMA_DIR), args[0], SCHEMA,
         *args[1:]],
        capture_output=True, text=True, check=True).stdout.strip()


def set_state(value):
    _settings('set', 'enabled', 'true' if value else 'false')


def state():
    return _settings('get', 'enabled') == 'true'


def inhibitor_lines():
    out = subprocess.run(['systemd-inhibit', '--list'],
                         capture_output=True, text=True, check=True).stdout
    return [line for line in out.splitlines() if WHO in line]


def wait_for(predicate, timeout=8):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if predicate():
            return True
        time.sleep(0.2)
    return False


@unittest.skipUnless(os.environ.get('STAY_AWAKE_INTEGRATION') == '1',
                     'set STAY_AWAKE_INTEGRATION=1 to run live daemon tests')
class LiveDaemonTests(unittest.TestCase):
    def setUp(self):
        subprocess.run(['systemctl', '--user', 'stop', 'stay-awake.service'],
                       capture_output=True)
        set_state(False)
        self.proc = subprocess.Popen(
            [str(DAEMON), '--schemadir', str(SCHEMA_DIR),
             '--watchdog-interval', '1'],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def tearDown(self):
        if self.proc.poll() is None:
            self.proc.send_signal(signal.SIGTERM)
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
        if self.proc.stdout:
            self.proc.stdout.close()
        set_state(False)
        subprocess.run(['systemctl', '--user', 'start', 'stay-awake.service'],
                       capture_output=True)

    def test_enabled_state_creates_blocking_inhibitor(self):
        set_state(True)
        self.assertTrue(wait_for(inhibitor_lines), 'no inhibitor appeared')
        self.assertTrue(any('block' in line for line in inhibitor_lines()),
                        inhibitor_lines())

    def test_disabling_removes_inhibitor_and_leaves_no_child(self):
        set_state(True)
        self.assertTrue(wait_for(inhibitor_lines))
        set_state(False)
        self.assertTrue(wait_for(lambda: not inhibitor_lines()))
        leftovers = subprocess.run(['pgrep', '-af', 'systemd-inhibit.*' + WHO],
                                   capture_output=True, text=True).stdout.strip()
        self.assertEqual(leftovers, '', leftovers)

    def test_watchdog_restores_inhibitor_after_child_crash(self):
        set_state(True)
        self.assertTrue(wait_for(inhibitor_lines))
        pids = subprocess.run(
            ['pgrep', '-f', '^/usr/bin/systemd-inhibit .*' + WHO],
            capture_output=True, text=True, check=True).stdout.split()
        self.assertTrue(pids, 'no inhibitor child found')
        os.kill(int(pids[0]), signal.SIGKILL)
        self.assertTrue(wait_for(lambda: len(inhibitor_lines()) >= 1, timeout=15),
                        'watchdog did not restore the inhibitor')

    def test_sigterm_stops_cleanly(self):
        set_state(True)
        self.assertTrue(wait_for(inhibitor_lines))
        self.proc.send_signal(signal.SIGTERM)
        self.assertEqual(self.proc.wait(timeout=6), 0)
        output = self.proc.stdout.read()
        self.assertNotIn('PyGIDeprecationWarning', output, output)
        self.assertTrue(wait_for(lambda: not inhibitor_lines()))


if __name__ == '__main__':
    unittest.main()
