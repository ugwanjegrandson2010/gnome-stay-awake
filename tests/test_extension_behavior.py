#!/usr/bin/env python3
"""Behavior test for the extension's panel indicator, run under Node with stubs."""
import pathlib
import re
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXT_JS = ROOT / 'stay-awake@hermes.local' / 'extension.js'

HARNESS = r'''
class FakeSettings {
    constructor() { this.value = true; this.callbacks = []; }
    get_boolean() { return this.value; }
    set_boolean(key, v) {
        this.value = v;
        for (const cb of this.callbacks) cb(this, key);
    }
    connect(signal, cb) { this.callbacks.push(cb); return this.callbacks.length; }
    disconnect(id) { this.callbacks.splice(id - 1, 1); }
}

class FakeLabel {
    constructor(props) { Object.assign(this, props); }
}

class FakeButton {
    constructor() { this.children = []; this.handlers = {}; }
    add_child(child) { this.children.push(child); }
    connect(signal, cb) { this.handlers[signal] = cb; }
    destroy() { this.destroyed = true; }
}

const St = { Label: FakeLabel };
const Main = { panel: { addToStatusArea() {} } };
const PanelMenu = { Button: FakeButton };
class Extension {}

__EXTENSION_SOURCE__

const settings = new FakeSettings();
const ext = new StayAwakeExtension();
ext.metadata = {name: 'Stay Awake'};
ext.uuid = 'stay-awake@hermes.local';
ext.path = '/tmp';
ext.getSettings = () => settings;
ext.enable();

if (ext._icon.style_class.includes('stay-awake-off'))
    throw new Error('initial on state rendered as off');

settings.set_boolean('enabled', false);
if (!ext._icon.style_class.includes('stay-awake-off'))
    throw new Error('icon did not dim after setting changed');

settings.set_boolean('enabled', true);
if (ext._icon.style_class.includes('stay-awake-off'))
    throw new Error('icon did not brighten after setting changed');

ext._indicator.handlers.clicked();
if (settings.get_boolean() !== false)
    throw new Error('click did not toggle setting');
if (!ext._icon.style_class.includes('stay-awake-off'))
    throw new Error('click did not update icon');

const indicator = ext._indicator;
ext.disable();
if (!indicator.destroyed)
    throw new Error('disable did not destroy indicator');
console.log('EXT_BEHAVIOR_OK');
'''


class ExtensionBehaviorTests(unittest.TestCase):
    def test_panel_icon_tracks_setting_changes_and_click(self):
        source = EXT_JS.read_text()
        stripped = re.sub(r'^import .*;\s*$', '', source, flags=re.MULTILINE)
        script = HARNESS.replace('__EXTENSION_SOURCE__', stripped)
        result = subprocess.run(['node', '--input-type=module'], input=script,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('EXT_BEHAVIOR_OK', result.stdout)


if __name__ == '__main__':
    unittest.main()
