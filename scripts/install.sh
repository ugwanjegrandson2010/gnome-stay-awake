#!/usr/bin/env bash
# Install, uninstall or inspect the Stay Awake GNOME Shell extension and daemon.
set -euo pipefail

UUID="stay-awake@hermes.local"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${HOME}/.local/share/gnome-shell/extensions/${UUID}"
DATA="${HOME}/.local/share/stay-awake"
UNIT="${HOME}/.config/systemd/user/stay-awake.service"
SCHEMA="org.gnome.shell.extensions.stay-awake"

ensure_enabled() {
  local current new disabled new_disabled
  current="$(gsettings get org.gnome.shell enabled-extensions)"
  case "$current" in
    *"$UUID"*) ;;
    *)
      new="$(/usr/bin/python3 -c 'import ast,sys; v=sys.argv[1]; v=v[4:] if v.startswith("@as ") else v; l=ast.literal_eval(v); l.append(sys.argv[2]); print(repr(l))' "$current" "$UUID")"
      gsettings set org.gnome.shell enabled-extensions "$new"
      ;;
  esac

  # A stale disabled entry would win over the enabled list, so clear it too.
  disabled="$(gsettings get org.gnome.shell disabled-extensions)"
  case "$disabled" in
    *"$UUID"*)
      new_disabled="$(/usr/bin/python3 -c 'import ast,sys; v=sys.argv[1]; v=v[4:] if v.startswith("@as ") else v; l=[x for x in ast.literal_eval(v) if x != sys.argv[2]]; print(repr(l))' "$disabled" "$UUID")"
      gsettings set org.gnome.shell disabled-extensions "$new_disabled"
      ;;
  esac
}

enable_at_login() {
  ensure_enabled
}

reload_extension() {
  systemctl --user restart stay-awake.service 2>/dev/null || true
  if command -v gnome-extensions >/dev/null 2>&1; then
    gnome-extensions disable "$UUID" 2>/dev/null || true
    sleep 1
    gnome-extensions enable "$UUID" || true
    # The CLI can fail to re-register an extension whose list the shell has
    # not rescanned; make sure the login key still has it and no stale
    # disabled entry overrides it.
    ensure_enabled
  fi
}

disable_at_login() {
  local current new
  current="$(gsettings get org.gnome.shell enabled-extensions)"
  new="$(/usr/bin/python3 -c 'import ast,sys; v=sys.argv[1]; v=v[4:] if v.startswith("@as ") else v; l=[x for x in ast.literal_eval(v) if x != sys.argv[2]]; print(repr(l))' "$current" "$UUID")"
  gsettings set org.gnome.shell enabled-extensions "$new"
}

case "${1:-install}" in
  install)
    mkdir -p "${DEST%/*}" "$DATA/schemas" "${HOME}/.local/bin" "${UNIT%/*}"
    rm -rf "$DEST"
    cp -a "${REPO}/${UUID}" "$DEST"
    glib-compile-schemas "$DEST/schemas"
    cp "${REPO}/${UUID}/schemas/${SCHEMA}.gschema.xml" "$DATA/schemas/"
    glib-compile-schemas "$DATA/schemas"
    gsettings --schemadir "$DATA/schemas" set "$SCHEMA" enabled true

    install -m 755 "${REPO}/bin/stay-awake-toggle" "${HOME}/.local/bin/stay-awake-toggle"
    install -m 755 "${REPO}/bin/stay-awake-daemon.py" "${HOME}/.local/bin/stay-awake-daemon.py"
    install -m 644 "${REPO}/systemd/stay-awake.service" "$UNIT"

    enable_at_login
    systemctl --user daemon-reload
    systemctl --user enable --now stay-awake.service
    echo "installed $UUID and stay-awake.service"
    echo "the 24px cup icon appears in the top bar after next login"
    echo "to reload it now: $0 reload"
    ;;
  reload)
    # Copy the working tree so this actually updates an existing install,
    # then recompile the extension-local schema before reloading.
    rm -rf "$DEST"
    cp -a "${REPO}/${UUID}" "$DEST"
    glib-compile-schemas "$DEST/schemas"
    reload_extension
    echo "reloaded $UUID and stay-awake.service"
    ;;
  uninstall)
    systemctl --user disable --now stay-awake.service 2>/dev/null || true
    if [ -d "$DATA/schemas" ]; then
      gsettings --schemadir "$DATA/schemas" set "$SCHEMA" enabled false || true
    fi
    disable_at_login || true
    sleep 1
    rm -rf "$DEST" "$DATA" "$UNIT" \
      "${HOME}/.local/bin/stay-awake-toggle" \
      "${HOME}/.local/bin/stay-awake-daemon.py"
    systemctl --user daemon-reload 2>/dev/null || true
    echo "uninstalled $UUID and stay-awake.service"
    ;;
  status)
    systemctl --user status stay-awake.service --no-pager 2>&1 | head -8 || true
    gsettings --schemadir "$DATA/schemas" get "$SCHEMA" enabled 2>/dev/null || echo unknown
    systemd-inhibit --list 2>/dev/null | grep "$UUID" || true
    ;;
  *)
    echo "usage: $0 {install|uninstall|reload|status}" >&2
    exit 2
    ;;
esac
