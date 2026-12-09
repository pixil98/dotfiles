#!/usr/bin/env bash
# Symlink dotfiles into $HOME. Safe to re-run.
#
# Existing files that aren't already our symlinks are moved to
# ~/.dotfiles-backup/<timestamp>/ before linking.
#
# Kept compatible with bash 3.2 (macOS default): no associative arrays, no mapfile.
set -euo pipefail

DOTFILES="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_DIR="$HOME/.dotfiles-backup/$(date +%Y%m%d-%H%M%S)"

# repo path : destination (relative to $HOME)
LINKS="
bash/bashrc:.bashrc
zsh/zshrc:.zshrc
git/gitconfig:.gitconfig
git/ignore:.config/git/ignore
tmux/tmux.conf:.tmux.conf
vim/vimrc:.vimrc
starship/starship.toml:.config/starship.toml
ssh/config:.ssh/config
"

link() {
  local src="$DOTFILES/$1" dest="$HOME/$2"
  mkdir -p "$(dirname "$dest")"

  if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$src" ]; then
    echo "  ok      ~/$2"
    return
  fi
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    mkdir -p "$BACKUP_DIR/$(dirname "$2")"
    mv "$dest" "$BACKUP_DIR/$2"
    echo "  backup  ~/$2 -> $BACKUP_DIR/$2"
  fi
  ln -s "$src" "$dest"
  echo "  link    ~/$2"
}

echo "Linking dotfiles from $DOTFILES"
for pair in $LINKS; do
  link "${pair%%:*}" "${pair#*:}"
done

# SSH needs these dirs to exist with tight permissions.
mkdir -p "$HOME/.ssh/config.d" "$HOME/.ssh/sockets"
chmod 700 "$HOME/.ssh" "$HOME/.ssh/config.d" "$HOME/.ssh/sockets"

# Machine-specific git identity lives outside the repo.
if [ ! -f "$HOME/.gitconfig.local" ]; then
  cat > "$HOME/.gitconfig.local" <<'EOF'
# Machine-specific git settings (not tracked in dotfiles).
# [user]
# 	name = Your Name
# 	email = you@example.com
EOF
  echo "  create  ~/.gitconfig.local (fill in [user])"
fi

echo
echo "Done. Packages: run packages/debian.sh (Linux) or 'brew bundle --file=packages/Brewfile' (macOS)."
echo "Open a new shell to pick up changes."
