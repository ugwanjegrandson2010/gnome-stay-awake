import Gio from 'gi://Gio';
import St from 'gi://St';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

export default class StayAwakeExtension extends Extension {
    enable() {
        this._settings = this.getSettings();

        // GNOME 45+: `this.path` is a string; `this.dir` is the Gio.File.
        const iconDir = this.dir.get_child('icons');
        this._iconPaths = {
            on: iconDir.get_child('stay-awake-symbolic.svg').get_path(),
            off: iconDir.get_child('stay-awake-off-symbolic.svg').get_path(),
        };

        this._icon = new St.Icon({
            gicon: Gio.icon_new_for_string(this._iconPaths.on),
            style_class: 'system-status-icon stay-awake-icon',
        });

        this._indicator = new PanelMenu.Button(0.0, this.metadata.name, false);
        this._indicator.add_child(this._icon);
        Main.panel.addToStatusArea(this.uuid, this._indicator);

        // PanelMenu.Button already owns a popup menu. Use it to show the
        // state explicitly: GNOME 51's St.Icon has no set_tooltip_text(),
        // and a tooltip would also be invisible to touch and keyboard users.
        this._menu = this._indicator.menu;
        this._statusItem = new PopupMenu.PopupMenuItem('', {
            reactive: false,
            can_focus: false,
        });
        this._menu.addMenuItem(this._statusItem);
        this._menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        this._toggleItem = new PopupMenu.PopupMenuItem('', {activate: true});
        this._toggleItem.connect('activate', () => this._toggle());
        this._menu.addMenuItem(this._toggleItem);

        this._settingsSignal = this._settings.connect(
            'changed::enabled',
            () => this._updateState());

        this._updateState();
    }

    disable() {
        if (this._settingsSignal) {
            this._settings.disconnect(this._settingsSignal);
            this._settingsSignal = 0;
        }
        this._indicator?.destroy();
        this._indicator = null;
        this._icon = null;
        this._settings = null;
    }

    _toggle() {
        this._settings.set_boolean('enabled',
            !this._settings.get_boolean('enabled'));
    }

    _updateState() {
        if (!this._indicator || !this._icon)
            return;

        const enabled = this._settings.get_boolean('enabled');
        this._icon.gicon = Gio.icon_new_for_string(
            enabled ? this._iconPaths.on : this._iconPaths.off);
        this._icon.style_class = enabled
            ? 'system-status-icon stay-awake-icon stay-awake-on'
            : 'system-status-icon stay-awake-icon stay-awake-off';

        this._statusItem.label.set_text(enabled
            ? 'ON — sleep, idle blanking and lid-suspend are blocked'
            : 'OFF — normal sleep, idle and lid-suspend behaviour');

        this._toggleItem.label.set_text(enabled
            ? 'Allow sleep (turn off)'
            : 'Keep awake (turn on)');

        this._indicator.accessible_name = enabled
            ? 'Stay Awake on. Open the menu to allow sleep.'
            : 'Stay Awake off. Open the menu to keep awake.';
    }
}