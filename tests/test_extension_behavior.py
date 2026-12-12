#!/usr/bin/env python3
"""Behavior test for the extension's panel menu, run under Node with stubs."""

import pathlib
import re
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXT_JS = ROOT / 'stay-awake@hermes.local' / 'extension.js'

HARNESS = r'''
class FakeSettings {
    constructor() { this.value = true; this.callbacks = []; this.disconnected = []; }
    get_boolean() { return this.value; }
    set_boolean(key, v) {
        this.value = v;
        for (const cb of [...this.callbacks]) cb(this, key);
    }
    connect(signal, cb) { this.callbacks.push(cb); return this.callbacks.length; }
    disconnect(id) { this.disconnected.push(id); this.callbacks.splice(id - 1, 1); }
}

class FakeLabel {
    constructor(text) { this.text = text ?? ''; }
    set_text(text) { this.text = text; }
}

class FakeMenuItem {
    constructor(text, params) {
        this.label = new FakeLabel(text);
        this.params = params ?? {};
        this.handlers = {};
    }
    connect(signal, cb) { this.handlers[signal] = cb; return 1; }
    activate() {
        if (this.handlers.activate)
            this.handlers.activate({});
    }
}

class FakeMenu {
    constructor() { this.items = []; }
    addMenuItem(item) { this.items.push(item); return item; }
}

class FakeIcon {
    constructor(props) { Object.assign(this, props); }
}

class FakeButton {
    constructor() {
        this.children = [];
        this.menu = new FakeMenu();
        this.disconnected = 0;
    }
    add_child(child) { this.children.push(child); }
    connect() { return 1; }
    disconnect(id) { this.disconnected = id; }
    destroy() { this.destroyed = true; }
}

const Gio = { icon_new_for_string: (path) => ({ path }) };
const St = { Icon: FakeIcon };
const Main = { panel: { addToStatusArea() {} } };
const PanelMenu = { Button: FakeButton };
const PopupMenu = {
    PopupMenuItem: FakeMenuItem,
    PopupSeparatorMenuItem: class {
        constructor() { this.label = new FakeLabel(''); }
    },
};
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

if (!ext._statusItem.label.text.includes('ON'))
    throw new Error('status does not show ON: ' + ext._statusItem.label.text);
if (!ext._toggleItem.label.text.includes('Allow sleep'))
    throw new Error('toggle label wrong when on: ' + ext._toggleItem.label.text);
if (!ext._icon.style_class.includes('stay-awake-on'))
    throw new Error('initial state rendered as off');
if (!ext._icon.gicon.path.endsWith('stay-awake-symbolic.svg'))
    throw new Error('on icon not used');
if (ext._indicator.menu.items.length !== 3)
    throw new Error('expected status, separator and toggle items');

settings.set_boolean('enabled', false);
if (!ext._icon.style_class.includes('stay-awake-off'))
    throw new Error('icon did not switch to off after setting changed');
if (!ext._statusItem.label.text.includes('OFF'))
    throw new Error('off status missing: ' + ext._statusItem.label.text);
if (!ext._toggleItem.label.text.includes('Keep awake'))
    throw new Error('off toggle label missing: ' + ext._toggleItem.label.text);
if (!ext._icon.gicon.path.endsWith('stay-awake-off-symbolic.svg'))
    throw new Error('off icon not used');

ext._toggleItem.activate();
if (settings.get_boolean() !== true)
    throw new Error('menu toggle did not turn on');
if (!ext._statusItem.label.text.includes('ON'))
    throw new Error('status did not update after turning on');
if (!ext._toggleItem.label.text.includes('Allow sleep'))
    throw new Error('toggle label did not update after turning on');

ext._toggleItem.activate();
if (settings.get_boolean() !== false)
    throw new Error('menu toggle did not turn off');

// The panel button owns the popup menu; it must not also install a raw
// button-press handler that could toggle the setting behind the user's back.
if (ext._indicator.handlers && ext._indicator.handlers['button-press-event'])
    throw new Error('extension still installs a raw button-press handler');

const indicator = ext._indicator;
const signalId = ext._settingsSignal;
ext.disable();
if (!indicator.destroyed)
    throw new Error('disable did not destroy indicator');
if (!settings.disconnected.includes(signalId))
    throw new Error('disable did not disconnect settings signal');

console.log('EXT_BEHAVIOR_OK');
'''


class ExtensionBehaviorTests(unittest.TestCase):
    def test_panel_menu_tracks_state_and_toggles_from_menu(self):
        source = EXT_JS.read_text()
        stripped = re.sub(r'^import .*;\s*$', '', source, flags=re.MULTILINE)
        script = HARNESS.replace('__EXTENSION_SOURCE__', stripped)
        result = subprocess.run(['node', '--input-type=module'], input=script,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('EXT_BEHAVIOR_OK', result.stdout)


if __name__ == '__main__':
    unittest.main()