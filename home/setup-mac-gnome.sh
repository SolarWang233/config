#!/usr/bin/env bash
set -euo pipefail

THEME_DIR="/tmp/Fluent-gtk-theme"
ICON_DIR="/tmp/Fluent-icon-theme"

log() {
  printf '[setup-mac-gnome] %s\n' "$1"
}

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    printf 'Missing required command: %s\n' "$1" >&2
    exit 1
  fi
}

apply_gsettings() {
  if [[ -z "${DBUS_SESSION_BUS_ADDRESS:-}" ]]; then
    log "Skipping gsettings changes because DBUS_SESSION_BUS_ADDRESS is not set."
    return
  fi

  log "Applying GNOME appearance and dock settings"
  gsettings set org.gnome.desktop.interface gtk-theme "Fluent-round-Light"
  gsettings set org.gnome.desktop.interface icon-theme "Fluent"
  gsettings set org.gnome.desktop.interface color-scheme "prefer-light"
  gsettings set org.gnome.desktop.wm.preferences button-layout "close,minimize,maximize:"

  gsettings set org.gnome.shell.extensions.dash-to-dock dock-position "LEFT"
  gsettings set org.gnome.shell.extensions.dash-to-dock extend-height false
  gsettings set org.gnome.shell.extensions.dash-to-dock autohide true
  gsettings set org.gnome.shell.extensions.dash-to-dock transparency-mode "FIXED"
  gsettings set org.gnome.shell.extensions.dash-to-dock background-opacity 0.18
  gsettings set org.gnome.shell.extensions.dash-to-dock dash-max-icon-size 40
  gsettings set org.gnome.shell.extensions.dash-to-dock show-mounts false
  gsettings set org.gnome.shell.extensions.dash-to-dock show-trash false

  gsettings set org.gnome.desktop.background picture-uri "file:///usr/share/backgrounds/ubuntu-default-greyscale-wallpaper.png"
  gsettings set org.gnome.desktop.background picture-uri-dark "file:///usr/share/backgrounds/ubuntu-default-greyscale-wallpaper.png"
}

main() {
  require_cmd git
  require_cmd sudo

  log "Installing packages"
  sudo apt-get update
  sudo apt-get install -y gnome-tweaks gnome-shell-extension-manager git

  log "Installing GTK theme dependencies"
  sudo apt-get install -y gtk2-engines-murrine

  log "Downloading Fluent GTK theme"
  rm -rf "$THEME_DIR"
  git clone --depth=1 https://github.com/vinceliuice/Fluent-gtk-theme.git "$THEME_DIR"
  (cd "$THEME_DIR" && ./install.sh -c light --tweaks round)

  log "Downloading Fluent icon theme"
  rm -rf "$ICON_DIR"
  git clone --depth=1 https://github.com/vinceliuice/Fluent-icon-theme.git "$ICON_DIR"
  (cd "$ICON_DIR" && ./install.sh)

  apply_gsettings

  log "Finished. If the theme does not fully refresh, log out and back in once."
}

main "$@"
