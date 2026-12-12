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
        self.assertIn('resource:///org/gnome/shell/ui/popupMenu.js', src)
        self.assertIn('extends Extension', src)
        self.assertIn('Main.panel.addToStatusArea', src)
        self.assertIn('St.Icon', src)
        self.assertIn('PopupMenu.PopupMenuItem', src)
        self.assertIn('stay-awake-symbolic.svg', src)
        self.assertIn('stay-awake-off-symbolic.svg', src)
        self.assertIn('stay-awake-moon-symbolic.svg', src)
        self.assertIn('_headerItem', src)
        self.assertIn('_actionItem', src)

    def test_extension_resolves_icon_path_from_dir_not_path_string(self):
        src = (EXT / 'extension.js').read_text()
        self.assertIn('this.dir.get_child', src)
        self.assertNotIn('this.path.get_child', src)

    def test_extension_uses_panel_menu_not_a_missing_icon_tooltip(self):
        src = (EXT / 'extension.js').read_text()
        self.assertIn('this._indicator.menu', src)
        self.assertIn("new PopupMenu.PopupMenuItem", src)
        self.assertNotIn("connect('button-press-event'", src)
        self.assertNotIn("connect('clicked'", src)
        # GNOME 51's St.Icon has no set_tooltip_text(); calling it left the
        # extension in State: ERROR and hid the panel button entirely.
        self.assertNotIn('this._icon.set_tooltip_text', src)

    def test_panel_icon_assets_are_24x24_svgs(self):
        for name in ('stay-awake-symbolic.svg',
                     'stay-awake-off-symbolic.svg',
                     'stay-awake-moon-symbolic.svg'):
            path = EXT / 'icons' / name
            self.assertTrue(path.is_file(), f'missing {path}')
            svg = path.read_text()
            self.assertIn('<svg', svg)
            self.assertIn('viewBox="0 0 24 24"', svg)

    def test_on_icon_is_filled_and_off_icon_has_slash(self):
        on = (EXT / 'icons' / 'stay-awake-symbolic.svg').read_text()
        off = (EXT / 'icons' / 'stay-awake-off-symbolic.svg').read_text()
        self.assertIn('fill="currentColor"', on)
        self.assertIn('M4 20L20 4', off)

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
        # `reload` must refresh the installed files, not just toggle the
        # extension, or an upgrade would silently leave the old code running.
        self.assertIn('cp -a "${REPO}/${UUID}" "$DEST"', src)
        self.assertIn('glib-compile-schemas "$DEST/schemas"', src)
        self.assertIn('ensure_enabled', src)
        self.assertIn('disabled-extensions', src)


if __name__ == '__main__':
    unittest.main()