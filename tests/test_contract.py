#!/usr/bin/env python3

"""Contract tests for the stay-awake GNOME Shell extension artifacts."""

import json
import os
import pathlib
import re
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXT = ROOT / 'stay-awake@hermes.local'
SCHEMA_ID = 'org.gnome.shell.extensions.stay-awake'


class ArtifactTests(unittest.TestCase):
    def test_metadata_declares_uuid_shell_version_and_schema(self):
        path = EXT / 'metadata.json'
        self.assertTrue(path.is_file(), f'missing {path}')
        data = json.loads(path.read_text())
        self.assertEqual(data.get('uuid'), 'stay-awake@hermes.local')
        self.assertEqual(data.get('settings-schema'), SCHEMA_ID)
        self.assertIn('51', data.get('shell-version', []))
        self.assertTrue(data.get('name'))

    def test_schema_declares_enabled_default_true(self):
        path = EXT / 'schemas' / f'{SCHEMA_ID}.gschema.xml'
        self.assertTrue(path.is_file(), f'missing {path}')
        xml = path.read_text()
        self.assertIn(f'id="{SCHEMA_ID}"', xml)
        key = re.search(r'<key\s+name="enabled".*?</key>', xml, re.S)
        self.assertIsNotNone(key, 'enabled key missing')
        self.assertIn('type="b"', key.group(0))
        self.assertIn('<default>true</default>', key.group(0))

    def test_compiled_schema_is_present(self):
        path = EXT / 'schemas' / 'gschemas.compiled'
        self.assertTrue(path.is_file(), f'missing {path}')
        self.assertGreater(path.stat().st_size, 100)

    def test_extension_uses_esm_shell_api_and_panel_button(self):
        src = (EXT / 'extension.js').read_text()
        self.assertIn('resource:///org/gnome/shell/extensions/extension.js', src)
        self.assertIn('resource:///org/gnome/shell/ui/panelMenu.js', src)
        self.assertIn('extends Extension', src)
        self.assertIn('Main.panel.addToStatusArea', src)
        self.assertIn('St.Icon', src)
        self.assertIn('stay-awake-symbolic.svg', src)

    def test_extension_resolves_icon_path_from_dir_not_path_string(self):
        src = (EXT / 'extension.js').read_text()
        self.assertIn('this.dir.get_child', src)
        self.assertNotIn('this.path.get_child', src)

    def test_extension_uses_valid_click_signal(self):
        src = (EXT / 'extension.js').read_text()
        self.assertIn("connect('button-press-event'", src)
        self.assertNotIn("connect('clicked'", src)
        self.assertIn('Clutter.BUTTON_PRIMARY', src)
        self.assertIn('EVENT_STOP', src)

    def test_panel_icon_asset_is_24x24_svg(self):
        path = EXT / 'icons' / 'stay-awake-symbolic.svg'
        self.assertTrue(path.is_file(), f'missing {path}')
        svg = path.read_text()
        self.assertIn('<svg', svg)
        self.assertIn('viewBox="0 0 24 24"', svg)

    def test_extension_does_not_use_unicode_panel_label(self):
        src = (EXT / 'extension.js').read_text()
        self.assertNotIn('\u2615', src)

    def test_daemon_constructs_blocking_inhibitor(self):
        src = (ROOT / 'bin' / 'stay-awake-daemon.py').read_text()
        for token in ('systemd-inhibit', '--what=sleep:idle:handle-lid-switch',
                      '--mode=block', '/bin/cat', 'PIPE', 'close',
                      'start_new_session', 'killpg', 'watchdog',
                      'GLibUnix', 'signal_add'):
            self.assertIn(token, src, f'daemon missing {token}')

    def test_extension_toggles_setting_and_has_no_subprocess(self):
        src = (EXT / 'extension.js').read_text()
        self.assertIn("set_boolean('enabled'", src)
        self.assertNotIn('systemd-inhibit', src)

    def test_extension_javascript_parses(self):
        path = EXT / 'extension.js'
        result = subprocess.run(['node', '--input-type=module', '--check'],
                                input=path.read_text(), capture_output=True,
                                text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_cli_and_installer_are_executable(self):
        for rel in ('bin/stay-awake-toggle', 'scripts/install.sh'):
            path = ROOT / rel
            self.assertTrue(path.is_file(), f'missing {path}')
            self.assertTrue(os.access(path, os.X_OK), f'{path} not executable')

    def test_installer_supports_uninstall_and_reload(self):
        src = (ROOT / 'scripts/install.sh').read_text()
        self.assertIn('uninstall', src)
        self.assertIn('reload', src)
        self.assertIn('enabled true', src)
        self.assertIn('stay-awake@hermes.local', src)


if __name__ == '__main__':
    unittest.main()