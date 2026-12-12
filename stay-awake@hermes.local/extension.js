import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import St from 'gi://St';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

export default class StayAwakeExtension extends Extension {
    enable() {
        this._settings = this.getSettings();

        // GNOME 45+: `this.path` is a string; `this.dir` is the Gio.File.
        const iconPath = this.dir.get_child('icons')
            .get_child('stay-awake-symbolic.svg')
            .get_path();
        this._icon = new St.Icon({
            gicon: Gio.icon_new_for_string(iconPath),
            style_class: 'system-status-icon stay-awake-icon',
        });

        this._indicator = new PanelMenu.Button(0.0, this.metadata.name, false);
        this._indicator.add_child(this._icon);
        Main.panel.addToStatusArea(this.uuid, this._indicator);

        this._settingsSignal = this._settings.connect(
            'changed::enabled',
            () => this._updateIcon(this._settings.get_boolean('enabled')));

        // PanelMenu.Button is a Clutter.Actor, not a GtkButton. It does not
        // emit a "clicked" signal; handle the primary button press directly.
        this._clickHandlerId = this._indicator.connect('button-press-event',
            (actor, event) => this._onButtonPress(actor, event));

        this._updateIcon(this._settings.get_boolean('enabled'));
    }

    disable() {
        if (this._clickHandlerId) {
            this._indicator.disconnect(this._clickHandlerId);
            this._clickHandlerId = 0;
        }
        if (this._settingsSignal) {
            this._settings.disconnect(this._settingsSignal);
            this._settingsSignal = 0;
        }
        this._indicator?.destroy();
        this._indicator = null;
        this._icon = null;
        this._settings = null;
    }

    _onButtonPress(actor, event) {
        if (event.type() === Clutter.EventType.BUTTON_PRESS &&
            event.get_button() === Clutter.BUTTON_PRIMARY) {
            this._toggle();
            return Clutter.EVENT_STOP;
        }
        return Clutter.EVENT_PROPAGATE;
    }

    _toggle() {
        this._settings.set_boolean('enabled',
            !this._settings.get_boolean('enabled'));
    }

    _updateIcon(enabled) {
        this._icon.style_class = enabled
            ? 'system-status-icon stay-awake-icon stay-awake-on'
            : 'system-status-icon stay-awake-icon stay-awake-off';
        const label = enabled
            ? 'Stay Awake on - click to allow sleep'
            : 'Stay Awake off - click to keep awake';
        this._indicator.accessible_name = label;
        this._icon.set_tooltip_text(label);
    }
}