import St from 'gi://St';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

export default class StayAwakeExtension extends Extension {
    enable() {
        this._settings = this.getSettings();

        this._indicator = new PanelMenu.Button(0.0, this.metadata.name, false);
        this._icon = new St.Label({
            text: '☕',
            style_class: 'system-status-icon stay-awake-icon',
        });
        this._indicator.add_child(this._icon);
        Main.panel.addToStatusArea(this.uuid, this._indicator);

        this._settingsSignal = this._settings.connect(
            'changed::enabled',
            () => this._updateIcon(this._settings.get_boolean('enabled')));

        this._indicator.connect('clicked', () => {
            this._settings.set_boolean('enabled',
                !this._settings.get_boolean('enabled'));
        });

        this._updateIcon(this._settings.get_boolean('enabled'));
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

    _updateIcon(enabled) {
        this._icon.style_class = enabled
            ? 'system-status-icon stay-awake-icon stay-awake-on'
            : 'system-status-icon stay-awake-icon stay-awake-off';
        this._indicator.accessible_name = enabled
            ? 'Stay Awake on - click to allow sleep'
            : 'Stay Awake off - click to keep awake';
    }
}
