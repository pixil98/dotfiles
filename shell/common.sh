# Shared shell config, sourced by both bashrc (Linux) and zshrc (macOS).
# Keep this POSIX-ish: no bash-only or zsh-only syntax.

# --- PATH -------------------------------------------------------------------
for d in "$HOME/.local/bin" "$HOME/bin"; do
  case ":$PATH:" in *":$d:"*) ;; *) [ -d "$d" ] && PATH="$d:$PATH" ;; esac
done
export PATH

# --- Environment ------------------------------------------------------------
export EDITOR=vim VISUAL=vim
export PAGER=less LESS=-FRX
export DOTFILES="${DOTFILES:-$HOME/src/dotfiles}"

have() { command -v "$1" >/dev/null 2>&1; }

# Debian ships some tools under different names.
have batcat && ! have bat && alias bat=batcat
have fdfind && ! have fd && alias fd=fdfind

# --- Aliases ----------------------------------------------------------------
if have eza; then
  alias ls='eza --group-directories-first'
  alias ll='eza -l --group-directories-first --git'
  alias la='eza -la --group-directories-first --git'
  alias lt='eza --tree --level=2'
else
  alias ll='ls -lh'
  alias la='ls -lAh'
fi

alias ..='cd ..'
alias ...='cd ../..'
alias grep='grep --color=auto'
alias df='df -h'
alias du='du -h'
alias g=git
alias dot='cd "$DOTFILES"'

# OpenTofu: lets muscle memory and old docs keep working.
if have tofu; then
  have terraform || alias terraform=tofu
  alias tf=tofu
fi

# --- Functions --------------------------------------------------------------
mkcd() { mkdir -p "$1" && cd "$1" || return; }

# --- fzf: use fd for file listing when available ------------------------------
if have fd; then _fd=fd; elif have fdfind; then _fd=fdfind; fi
if [ -n "${_fd:-}" ]; then
  export FZF_DEFAULT_COMMAND="$_fd --type f --hidden --exclude .git"
  export FZF_CTRL_T_COMMAND="$FZF_DEFAULT_COMMAND"
  export FZF_ALT_C_COMMAND="$_fd --type d --hidden --exclude .git"
fi
unset _fd
export FZF_DEFAULT_OPTS='--height 40% --layout=reverse --border'
