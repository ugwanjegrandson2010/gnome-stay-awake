import Gio from 'gi://Gio';
import St from 'gi://St';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

// St.BoxLayout's orientation is an integer enum in this Shell build. Keep
// the values local so the extension does not depend on St.Orientation being
// exported by the GJS typelib.
const HORIZONTAL = 0;
const VERTICAL = 1;

export default class StayAwakeExtension extends Extension {
    enable() {
        this._settings = this.getSettings();

        // GNOME 45+: `this.path` is a string; `this.dir` is the Gio.File.
        const iconDir = this.dir.get_child('icons');
        this._iconPaths = {
            on: iconDir.get_child('stay-awake-symbolic.svg').get_path(),
            off: iconDir.get_child('stay-awake-off-symbolic.svg').get_path(),
            moon: iconDir.get_child('stay-awake-moon-symbolic.svg').get_path(),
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

        // Header: non-reactive status row. The menu item's actor already
        // contains an ornament icon and a label; reparent the label into a
        // small vertical text block and keep the icon in place.
        this._headerItem = new PopupMenu.PopupMenuItem('', {
            reactive: false,
            can_focus: false,
        });
        this._headerItem.actor.style_class = 'stay-awake-header';

        this._headerIcon = this._headerItem._ornamentIcon
            ?? this._headerItem.actor.get_children()[0];
        this._headerIcon.gicon = Gio.icon_new_for_string(this._iconPaths.on);
        this._headerIcon.icon_size = 28;
        this._headerIcon.style_class = 'stay-awake-header-icon';

        this._headerTitle = this._headerItem.label;
        this._headerTitle.style_class = 'stay-awake-header-title';

        this._headerStatus = new St.Label({
            style_class: 'stay-awake-header-status',
        });
        this._headerSubtitle = new St.Label({
            style_class: 'stay-awake-header-subtitle',
        });

        // Detach the label first: Clutter rejects adding a child that still has
        // a parent, and reparenting in the other order logs a critical and
        // leaves the header malformed.
        this._headerItem.actor.remove_child(this._headerTitle);

        const titleRow = new St.BoxLayout({
            orientation: HORIZONTAL,
            style_class: 'stay-awake-header-title-row',
        });
        titleRow.add_child(this._headerTitle);
        titleRow.add_child(this._headerStatus);

        const headerText = new St.BoxLayout({
            orientation: VERTICAL,
            style_class: 'stay-awake-header-text',
        });
        headerText.add_child(titleRow);
        headerText.add_child(this._headerSubtitle);

        this._headerItem.actor.add_child(headerText);

        this._menu.addMenuItem(this._headerItem);
        this._menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        // One action, labeled by the outcome it produces.
        this._actionItem = new PopupMenu.PopupMenuItem('', {activate: true});
        this._actionItem.actor.style_class = 'stay-awake-action';
        this._actionIcon = this._actionItem._ornamentIcon
            ?? this._actionItem.actor.get_children()[0];
        this._actionIcon.gicon = Gio.icon_new_for_string(this._iconPaths.moon);
        this._actionIcon.icon_size = 20;
        this._actionIcon.style_class = 'stay-awake-action-icon';
        this._actionItem.label.style_class = 'stay-awake-action-label';
        this._actionItem.connect('activate', () => this._toggle());
        this._menu.addMenuItem(this._actionItem);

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
        this._headerItem = null;
        this._actionItem = null;
        this._headerIcon = null;
        this._actionIcon = null;
        this._headerTitle = null;
        this._headerStatus = null;
        this._headerSubtitle = null;
        this._settings = null;
    }

    _toggle() {
        this._settings.set_boolean('enabled',
            !this._settings.get_boolean('enabled'));
    }

    _updateState() {
        if (!this._indicator || !this._icon || !this._headerItem || !this._actionItem)
            return;

        const enabled = this._settings.get_boolean('enabled');
        const iconPath = enabled ? this._iconPaths.on : this._iconPaths.off;

        this._icon.gicon = Gio.icon_new_for_string(iconPath);
        this._icon.style_class = enabled
            ? 'system-status-icon stay-awake-icon stay-awake-on'
            : 'system-status-icon stay-awake-icon stay-awake-off';

        this._headerIcon.gicon = Gio.icon_new_for_string(iconPath);
        this._headerIcon.icon_size = 28;

        this._headerTitle.set_text('Stay Awake');
        this._headerStatus.set_text(enabled ? 'On' : 'Off');
        this._headerSubtitle.set_text(enabled
            ? 'Sleep · idle blanking · lid switch blocked'
            : 'Sleep · idle blanking · lid switch allowed');

        // The action is the inverse of the current state: allow sleep when
        // awake, keep awake when asleep.
        this._actionIcon.gicon = Gio.icon_new_for_string(
            enabled ? this._iconPaths.moon : this._iconPaths.on);
        this._actionIcon.icon_size = 20;

        this._actionItem.label.set_text(enabled ? 'Allow sleep' : 'Keep awake');

        this._indicator.accessible_name = enabled
            ? 'Stay Awake on. Sleep, idle blanking and lid switch blocked. ' +
              'Open the menu to allow sleep.'
            : 'Stay Awake off. Sleep, idle blanking and lid switch allowed. ' +
              'Open the menu to keep awake.';
    }
}
