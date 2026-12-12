#!/usr/bin/env python3
"""Behavior test for the extension's panel button, run under Node with stubs."""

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

class FakeIcon {
    constructor(props) { Object.assign(this, props); }
    set_tooltip_text(text) { this.tooltip_text = text; }
}

class FakeButton {
    constructor() {
        this.children = [];
        this.handlers = {};
        this.disconnected = 0;
    }
    add_child(child) { this.children.push(child); }
    connect(signal, cb) { this.handlers[signal] = cb; return 1; }
    disconnect(id) { this.disconnected = id; }
    destroy() { this.destroyed = true; }
}

const Gio = { icon_new_for_string: (path) => ({ path }) };
const Clutter = {
    EventType: { BUTTON_PRESS: 4 },
    BUTTON_PRIMARY: 1,
    EVENT_STOP: 0,
    EVENT_PROPAGATE: 1,
};
const St = { Icon: FakeIcon };
const Main = { panel: { addToStatusArea() {} } };
const PanelMenu = { Button: FakeButton };
class Extension {}

__EXTENSION_SOURCE__

const settings = new FakeSettings();
const ext = new StayAwakeExtension();
ext.metadata = {name: 'Stay Awake'};
ext.uuid = 'stay-awake@hermes.local';
// GNOME 45+: `path` is a string, `dir` is the Gio.File.
ext.path = '/tmp/stay-awake@hermes.local';
ext.dir = {
    get_child: (name) => ({
        get_child: (child) => ({ get_path: () => `/tmp/${name}/${child}` }),
    }),
};
ext.getSettings = () => settings;
ext.enable();

if (ext._icon.style_class.includes('stay-awake-off'))
    throw new Error('initial on state rendered as off');
if (ext._icon.tooltip_text !== 'Stay Awake on - click to allow sleep')
    throw new Error('initial tooltip missing');

settings.set_boolean('enabled', false);
if (!ext._icon.style_class.includes('stay-awake-off'))
    throw new Error('icon did not dim after setting changed');
if (ext._icon.tooltip_text !== 'Stay Awake off - click to keep awake')
    throw new Error('off tooltip missing');

settings.set_boolean('enabled', true);
if (ext._icon.style_class.includes('stay-awake-off'))
    throw new Error('icon did not brighten after setting changed');

const leftClick = {
    type: () => Clutter.EventType.BUTTON_PRESS,
    get_button: () => Clutter.BUTTON_PRIMARY,
};
ext._indicator.handlers['button-press-event']({}, leftClick);
if (settings.get_boolean() !== false)
    throw new Error('primary click did not toggle setting');
if (!ext._icon.style_class.includes('stay-awake-off'))
    throw new Error('click did not update icon');

const rightClick = {
    type: () => Clutter.EventType.BUTTON_PRESS,
    get_button: () => 2,
};
ext._indicator.handlers['button-press-event']({}, rightClick);
if (settings.get_boolean() !== false)
    throw new Error('secondary click toggled setting');

const indicator = ext._indicator;
ext.disable();
if (!indicator.destroyed)
    throw new Error('disable did not destroy indicator');
if (indicator.disconnected === 0)
    throw new Error('disable did not disconnect click handler');

console.log('EXT_BEHAVIOR_OK');
'''


class ExtensionBehaviorTests(unittest.TestCase):
    def test_panel_button_tracks_state_and_ignores_secondary_click(self):
        source = EXT_JS.read_text()
        stripped = re.sub(r'^import .*;\s*$', '', source, flags=re.MULTILINE)
        script = HARNESS.replace('__EXTENSION_SOURCE__', stripped)
        result = subprocess.run(['node', '--input-type=module'], input=script,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('EXT_BEHAVIOR_OK', result.stdout)


if __name__ == '__main__':
    unittest.main()