# If you come from bash you might have to change your $PATH.
# export PATH=$HOME/bin:$HOME/.local/bin:/usr/local/bin:$PATH

# Path to your Oh My Zsh installation.
export ZSH="$HOME/.oh-my-zsh"

# Set name of the theme to load --- if set to "random", it will
# load a random theme each time Oh My Zsh is loaded, in which case,
# to know which specific one was loaded, run: echo $RANDOM_THEME
# See https://github.com/ohmyzsh/ohmyzsh/wiki/Themes
ZSH_THEME="powerlevel10k/powerlevel10k"

# Set list of themes to pick from when loading at random
# Setting this variable when ZSH_THEME=random will cause zsh to load
# a theme from this variable instead of looking in $ZSH/themes/
# If set to an empty array, this variable will have no effect.
# ZSH_THEME_RANDOM_CANDIDATES=( "robbyrussell" "agnoster" )

# Uncomment the following line to use case-sensitive completion.
# CASE_SENSITIVE="true"

# Uncomment the following line to use hyphen-insensitive completion.
# Case-sensitive completion must be off. _ and - will be interchangeable.
# HYPHEN_INSENSITIVE="true"

# Uncomment one of the following lines to change the auto-update behavior
# zstyle ':omz:update' mode disabled  # disable automatic updates
# zstyle ':omz:update' mode auto      # update automatically without asking
# zstyle ':omz:update' mode reminder  # just remind me to update when it's time

# Uncomment the following line to change how often to auto-update (in days).
# zstyle ':omz:update' frequency 13

# Uncomment the following line if pasting URLs and other text is messed up.
# DISABLE_MAGIC_FUNCTIONS="true"

# Uncomment the following line to disable colors in ls.
# DISABLE_LS_COLORS="true"

# Uncomment the following line to disable auto-setting terminal title.
# DISABLE_AUTO_TITLE="true"

# Uncomment the following line to enable command auto-correction.
# ENABLE_CORRECTION="true"

# Uncomment the following line to display red dots whilst waiting for completion.
# You can also set it to another string to have that shown instead of the default red dots.
# e.g. COMPLETION_WAITING_DOTS="%F{yellow}waiting...%f"
# Caution: this setting can cause issues with multiline prompts in zsh < 5.7.1 (see #5765)
# COMPLETION_WAITING_DOTS="true"

# Uncomment the following line if you want to disable marking untracked files
# under VCS as dirty. This makes repository status check for large repositories
# much, much faster.
# DISABLE_UNTRACKED_FILES_DIRTY="true"

# Uncomment the following line if you want to change the command execution time
# stamp shown in the history command output.
# You can set one of the optional three formats:
# "mm/dd/yyyy"|"dd.mm.yyyy"|"yyyy-mm-dd"
# or set a custom format using the strftime function format specifications,
# see 'man strftime' for details.
# HIST_STAMPS="mm/dd/yyyy"

# Would you like to use another custom folder than $ZSH/custom?
# ZSH_CUSTOM=/path/to/new-custom-folder

# Which plugins would you like to load?
# Standard plugins can be found in $ZSH/plugins/
# Custom plugins may be added to $ZSH_CUSTOM/plugins/
# Example format: plugins=(rails git textmate ruby lighthouse)
# Add wisely, as too many plugins slow down shell startup.
plugins=(git zsh-autosuggestions zsh-syntax-highlighting)

source $ZSH/oh-my-zsh.sh

[[ -f ~/.p10k.zsh ]] && source ~/.p10k.zsh

# User configuration

# export MANPATH="/usr/local/man:$MANPATH"

# You may need to manually set your language environment
# export LANG=en_US.UTF-8

# Preferred editor for local and remote sessions
# if [[ -n $SSH_CONNECTION ]]; then
#   export EDITOR='vim'
# else
#   export EDITOR='nvim'
# fi

# Compilation flags
# export ARCHFLAGS="-arch $(uname -m)"

# Set personal aliases, overriding those provided by Oh My Zsh libs,
# plugins, and themes. Aliases can be placed here, though Oh My Zsh
# users are encouraged to define aliases within a top-level file in
# the $ZSH_CUSTOM folder, with .zsh extension. Examples:
# - $ZSH_CUSTOM/aliases.zsh
# - $ZSH_CUSTOM/macos.zsh
# For a full list of active aliases, run `alias`.
#
# Example aliases
# alias zshconfig="mate ~/.zshrc"
# alias ohmyzsh="mate ~/.oh-my-zsh"

[[ -f ~/.zsh_secrets ]] && source ~/.zsh_secrets
export PATH="$HOME/.cargo/bin:$PATH"

# === zoxide: smarter cd ===
eval "$(zoxide init zsh)"
export PATH="$HOME/.npm-global/bin:$PATH"
alias mcu='minicom -D /dev/ttyUSB0 -b 115200 -o'

# bun completions
[ -s "/home/vs-qr/.bun/_bun" ] && source "/home/vs-qr/.bun/_bun"

# bun
export BUN_INSTALL="$HOME/.bun"
export PATH="$BUN_INSTALL/bin:$PATH"

# Ruby user gem dir (added by openclacky installer)
export GEM_HOME="$HOME/.gem/ruby/3.0.0"
export GEM_PATH="$HOME/.gem/ruby/3.0.0"
export PATH="$HOME/.gem/ruby/3.0.0/bin:$PATH"
eval "$(~/.local/bin/mise activate zsh)"
export PATH="$HOME/.local/node24/bin:$PATH"
export PATH="/home/vs-qr/tools/jlink/opt/SEGGER/JLink_V950:$PATH"
export PATH="$HOME/tools/eclipse/eclipse:$PATH"  # Eclipse

# === fzf 命令选择器 ===
# Ctrl+\: 模糊搜索 ~/.commands，选中后插入到当前命令行
fzf-cmd-pick() {
  local cmd=$(grep -v '^#' "$HOME/.commands" | grep -v '^$' | fzf --height 40% --reverse --query="$LBUFFER")
  if [[ -n "$cmd" ]]; then
    LBUFFER="$cmd"
    zle reset-prompt
  fi
}
zle -N fzf-cmd-pick
bindkey '^\\' fzf-cmd-pick

# Ctrl+R: fzf 搜索命令历史
fzf-history() {
  local selected=$(fc -rl 1 | fzf --height 40% --reverse --query="$LBUFFER")
  if [[ -n "$selected" ]]; then
    LBUFFER=$(echo "$selected" | sed 's/^[[:space:]]*[0-9]*[[:space:]]*//')
    zle reset-prompt
  fi
}
zle -N fzf-history
bindkey '^R' fzf-history

# Ctrl+T: fzf 搜索文件，选中后插入路径
fzf-file() {
  local selected=$(fzf --height 40% --reverse --multi --preview 'bat --color=always {} 2>/dev/null || cat {}')
  if [[ -n "$selected" ]]; then
    LBUFFER+="${(q)selected}"
    zle reset-prompt
  fi
}
zle -N fzf-file
bindkey '^T' fzf-file

# Alt+C: fzf 搜索目录并 cd
fzf-cd() {
  local dir=$(find . -type d 2>/dev/null | fzf --height 40% --reverse)
  if [[ -n "$dir" ]]; then
    cd "$dir"
    zle reset-prompt
  fi
}
zle -N fzf-cd
bindkey '^[c' fzf-cd

# Keep OPENAI_API_KEY provider-specific. Codex custom providers read this
# variable directly, so load provider keys only from cc-switch.
use-codex-provider-key() {
  local provider="$1"
  local quiet="$2"
  local db="$HOME/.cc-switch/cc-switch.db"

  if [[ -z "$provider" ]]; then
    echo "provider id required" >&2
    return 1
  fi

  if [[ ! -f "$db" ]]; then
    echo "$db not found" >&2
    return 1
  fi

  local key
  key=$(sqlite3 "$db" "select json_extract(settings_config, '$.auth.OPENAI_API_KEY') from providers where id='$provider' and app_type='codex';")
  if [[ -z "$key" || "$key" == "null" ]]; then
    echo "cc-switch codex/$provider key not found" >&2
    return 1
  fi

  export OPENAI_API_KEY="$key"
  [[ "$quiet" == "--quiet" ]] || echo "OPENAI_API_KEY set from cc-switch codex/$provider"
}

use-nxaihub() {
  use-codex-provider-key nxaihub "$1"
}

use-newapi() {
  use-codex-provider-key new-api "$1"
}

clear-openai-key() {
  unset OPENAI_API_KEY
  echo "OPENAI_API_KEY unset"
}

sync-codex-key() {
  local settings="$HOME/.cc-switch/settings.json"
  local provider=""

  if [[ -f "$settings" ]]; then
    provider=$(sed -n 's/.*"currentProviderCodex"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$settings" | tail -n 1)
  fi

  case "$provider" in
    new-api)
      use-newapi --quiet >/dev/null 2>&1 || unset OPENAI_API_KEY
      ;;
    nxaihub)
      use-nxaihub --quiet >/dev/null 2>&1 || unset OPENAI_API_KEY
      ;;
    *)
      unset OPENAI_API_KEY
      ;;
  esac
}

sync-codex-key

alias cd='z'
