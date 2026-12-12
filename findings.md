# Findings

- Host: GNOME Shell 51.0, gjs, gnome-extensions, glib-compile-schemas, gsettings, gh (logged in as ugwanjegrandson2010), git, node all present.
- No GNOME extensions currently enabled; no user extension dir yet.
- No coffee/cup symbolic icon in Adwaita; use unicode cup glyph in panel label.
- No pytest; use stdlib unittest. `node --check` can validate JS syntax; `gjs -m` can run modules but cannot resolve Shell resource imports outside the shell.
- D-Bus screenshot service exists (org.gnome.Shell.Screenshot); ImageMagick `import` also available.
- GNOME 45+ ESM extension skeleton: default-exported class extending Extension, `enable()`/`disable()`, imports from `resource:///org/gnome/shell/extensions/extension.js`, panel via `resource:///org/gnome/shell/ui/panelMenu.js` and `main.js`.
- Extension-local schema dir + compiled gschemas.compiled avoids global schema installation.
- Existing stay-awake on this host: `hermes-stay-awake.service` (enabled/active) plus a loose systemd-inhibit process; extension will take ownership after verification.
- GitHub repo ugwanjegrandson2010/gnome-stay-awake created; remote master verified at 3575c1e3e7f4abb1f56986a6f1eacd203172d36d.
- GNOME Shell 51 cannot see a newly installed extension on this Wayland session without re-login; panel cup is enabled for next login while the daemon already works now.
- GNOME 51's `St.Icon` has no `set_tooltip_text()`; the old behavior test stub provided it, so the live extension failed with `State: ERROR` while the test passed. Stubs need the target version's real API.
- GNOME Shell caches extension modules and its extension list at startup. After uninstall/reinstall and disable/enable, `ListExtensions` returned empty and the old extension error persisted; a shell restart/logout-login is required to load new code on Wayland.
- A fresh headless GNOME Shell 51 (private bus/runtime) loads the installed extension with `Enabled: Yes` and `State: ACTIVE`, confirming the new code; the interactive shell still needs a logout/login because it cached the old module and its list was emptied by the reinstall.
- The interactive GNOME Shell rewrites `enabled-extensions`/`disabled-extensions` and re-adds the UUID to disabled after the reinstall because its extension list is empty; a fresh shell loads the extension (INITIALIZED until enabled). After login, `./scripts/install.sh reload` clears the stale disabled entry and enables it.
