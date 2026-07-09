#!/usr/bin/env bash

set -euo pipefail

ZSH_CUSTOM_DIR="${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}"
ZSHRC_PATH="$HOME/.zshrc"
P10K_CONFIG="$HOME/.p10k.zsh"
SECRETS_FILE="$HOME/.zsh_secrets"
FONT_DIR="$HOME/.local/share/fonts"
FONT_NAME="MesloLGS NF"
FONT_SIZE="${FONT_SIZE:-13}"
THEME_NAME="powerlevel10k/powerlevel10k"
PLUGINS=(git zsh-autosuggestions zsh-syntax-highlighting)

info() {
  printf '[setup] %s\n' "$*"
}

require_cmd() {
  command -v "$1" >/dev/null 2>&1 || {
    printf 'Missing command: %s\n' "$1" >&2
    exit 1
  }
}

install_packages() {
  if ! command -v apt-get >/dev/null 2>&1; then
    info "Skipping package install: apt-get not found"
    return
  fi

  info "Installing zsh, git and curl"
  sudo apt-get update
  sudo apt-get install -y zsh git curl
}

install_oh_my_zsh() {
  if [[ -d "$HOME/.oh-my-zsh" ]]; then
    info "oh-my-zsh already installed"
    return
  fi

  info "Installing oh-my-zsh"
  RUNZSH=no CHSH=no KEEP_ZSHRC=yes sh -c \
    "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"
}

clone_or_update_repo() {
  local repo_url="$1"
  local target_dir="$2"

  if [[ -d "$target_dir/.git" ]]; then
    info "Updating $(basename "$target_dir")"
    git -C "$target_dir" pull --ff-only
  else
    info "Cloning $(basename "$target_dir")"
    git clone --depth=1 "$repo_url" "$target_dir"
  fi
}

install_plugins_and_theme() {
  mkdir -p "$ZSH_CUSTOM_DIR/plugins" "$ZSH_CUSTOM_DIR/themes"

  clone_or_update_repo \
    "https://github.com/zsh-users/zsh-autosuggestions" \
    "$ZSH_CUSTOM_DIR/plugins/zsh-autosuggestions"

  clone_or_update_repo \
    "https://github.com/zsh-users/zsh-syntax-highlighting.git" \
    "$ZSH_CUSTOM_DIR/plugins/zsh-syntax-highlighting"

  clone_or_update_repo \
    "https://github.com/romkatv/powerlevel10k.git" \
    "$ZSH_CUSTOM_DIR/themes/powerlevel10k"
}

install_fonts() {
  mkdir -p "$FONT_DIR"

  local base_url="https://github.com/romkatv/powerlevel10k-media/raw/master"
  local fonts=(
    "MesloLGS NF Regular.ttf"
    "MesloLGS NF Bold.ttf"
    "MesloLGS NF Italic.ttf"
    "MesloLGS NF Bold Italic.ttf"
  )

  for font_file in "${fonts[@]}"; do
    local encoded_name="${font_file// /%20}"
    info "Downloading $font_file"
    curl -fsSL -o "$FONT_DIR/$encoded_name" "$base_url/$encoded_name"
  done

  if command -v fc-cache >/dev/null 2>&1; then
    info "Refreshing font cache"
    fc-cache -fv "$FONT_DIR"
  fi
}

ensure_zshrc_exists() {
  if [[ -f "$ZSHRC_PATH" ]]; then
    return
  fi

  info "Creating $ZSHRC_PATH"
  cat >"$ZSHRC_PATH" <<'EOF'
export ZSH="$HOME/.oh-my-zsh"
ZSH_THEME="robbyrussell"
plugins=(git)
source $ZSH/oh-my-zsh.sh
EOF
}

replace_or_append_line() {
  local pattern="$1"
  local replacement="$2"
  local file_path="$3"

  if grep -Eq "$pattern" "$file_path"; then
    sed -i -E "s|$pattern|$replacement|" "$file_path"
  else
    printf '%s\n' "$replacement" >>"$file_path"
  fi
}

append_if_missing() {
  local line="$1"
  local file_path="$2"

  grep -Fqx "$line" "$file_path" || printf '%s\n' "$line" >>"$file_path"
}

configure_zshrc() {
  ensure_zshrc_exists

  replace_or_append_line '^ZSH_THEME=.*$' "ZSH_THEME=\"$THEME_NAME\"" "$ZSHRC_PATH"
  replace_or_append_line '^plugins=\(.*\)$' "plugins=(${PLUGINS[*]})" "$ZSHRC_PATH"

  append_if_missing '[[ -f ~/.p10k.zsh ]] && source ~/.p10k.zsh' "$ZSHRC_PATH"
  append_if_missing '[[ -f ~/.zsh_secrets ]] && source ~/.zsh_secrets' "$ZSHRC_PATH"

  if [[ ! -f "$P10K_CONFIG" ]]; then
    info "Installing default powerlevel10k config"
    cp "$ZSH_CUSTOM_DIR/themes/powerlevel10k/config/p10k-lean.zsh" "$P10K_CONFIG"
  fi

  if [[ ! -f "$SECRETS_FILE" ]]; then
    info "Creating $SECRETS_FILE template"
    cat >"$SECRETS_FILE" <<'EOF'
# Put private exports here, for example:
# export ANTHROPIC_BASE_URL='http://127.0.0.1:3000'
# export ANTHROPIC_AUTH_TOKEN='your-token'
# export CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1
EOF
    chmod 600 "$SECRETS_FILE"
  else
    chmod 600 "$SECRETS_FILE"
  fi
}

configure_default_shell() {
  local zsh_path
  zsh_path="$(command -v zsh)"
  local current_shell
  current_shell="$(getent passwd "$USER" | cut -d: -f7)"

  if [[ "$current_shell" == "$zsh_path" ]]; then
    info "Default shell already set to zsh"
    return
  fi

  info "Changing default shell to $zsh_path"
  chsh -s "$zsh_path"
}

configure_gnome_terminal_font() {
  if ! command -v gsettings >/dev/null 2>&1; then
    info "Skipping GNOME settings: gsettings not found"
    return
  fi

  local font_value="$FONT_NAME $FONT_SIZE"
  info "Setting monospace font to $font_value"
  gsettings set org.gnome.desktop.interface monospace-font-name "$font_value" || true

  local profile_id
  profile_id="$(gsettings get org.gnome.Terminal.ProfilesList default 2>/dev/null | tr -d "'")" || true
  if [[ -z "${profile_id:-}" ]]; then
    info "Skipping GNOME Terminal profile font: no default profile found"
    return
  fi

  local profile_path="org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:${profile_id}/"
  info "Setting GNOME Terminal font to $font_value"
  gsettings set "$profile_path" use-system-font false || true
  gsettings set "$profile_path" font "$font_value" || true
}

main() {
  require_cmd sed
  require_cmd grep
  require_cmd git
  require_cmd curl

  install_packages
  install_oh_my_zsh
  install_plugins_and_theme
  install_fonts
  configure_zshrc
  configure_default_shell
  configure_gnome_terminal_font

  info "Done"
  info "Open a new terminal or run: exec zsh"
}

main "$@"
