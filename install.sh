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
claude/CLAUDE.md:.claude/CLAUDE.md
claude/statusline.py:.claude/statusline.py
"

# Deep-merge two JSON objects: values from the second (the baseline) win,
# arrays are unioned so entries that only exist in the first survive.
JQ_DEEP_MERGE='
def merge($a; $b):
  if ($a|type) == "object" and ($b|type) == "object" then
    reduce ($b|keys_unsorted[]) as $k ($a; .[$k] = merge($a[$k]; $b[$k]))
  elif ($a|type) == "array" and ($b|type) == "array" then
    $a + ($b - $a)
  else $b end;
merge(.[0]; .[1])'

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

# Claude Code rewrites ~/.claude/settings.json itself (/model, /config,
# plugins), so it can't be a symlink. Merge the baseline into the real file
# instead. Whatever else is in it stays machine-local.
merge_claude_settings() {
  local base="$DOTFILES/claude/settings.base.json"
  local rel=".claude/settings.json"
  local dest="$HOME/$rel"
  local tmp

  if ! command -v jq >/dev/null 2>&1; then
    echo "  skip    ~/$rel (jq not installed)"
    return
  fi

  mkdir -p "$(dirname "$dest")"
  tmp="$(mktemp "$dest.XXXXXX")"
  if [ -f "$dest" ]; then
    if ! jq -s "$JQ_DEEP_MERGE" "$dest" "$base" > "$tmp"; then
      rm -f "$tmp"
      echo "  error   ~/$rel or $base is not valid JSON" >&2
      exit 1
    fi
  else
    jq . "$base" > "$tmp"
  fi

  if [ -f "$dest" ] && [ ! -L "$dest" ] && cmp -s "$tmp" "$dest"; then
    rm -f "$tmp"
    echo "  ok      ~/$rel"
    return
  fi
  if [ -e "$dest" ]; then
    mkdir -p "$BACKUP_DIR/$(dirname "$rel")"
    cp -p "$dest" "$BACKUP_DIR/$rel"
    echo "  backup  ~/$rel -> $BACKUP_DIR/$rel"
  fi
  mv "$tmp" "$dest"
  echo "  merge   ~/$rel"
}

echo "Linking dotfiles from $DOTFILES"
for pair in $LINKS; do
  link "${pair%%:*}" "${pair#*:}"
done

# Claude skills are linked one by one: ~/.claude/skills also holds skills that
# other tools install and sync, which must be left alone.
for dir in "$DOTFILES"/claude/skills/*/; do
  [ -d "$dir" ] || continue
  name="$(basename "$dir")"
  link "claude/skills/$name" ".claude/skills/$name"
done

# Rules are linked one by one too, so machine-local rules can sit beside them.
for file in "$DOTFILES"/claude/rules/*.md; do
  [ -f "$file" ] || continue
  name="$(basename "$file")"
  link "claude/rules/$name" ".claude/rules/$name"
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

# Machine-specific Claude instructions, imported by ~/.claude/CLAUDE.md.
if [ ! -f "$HOME/.claude/CLAUDE.local.md" ]; then
  cat > "$HOME/.claude/CLAUDE.local.md" <<'EOF'
<!-- Machine-specific instructions for Claude (not tracked in dotfiles). Imported by ~/.claude/CLAUDE.md. -->
EOF
  echo "  create  ~/.claude/CLAUDE.local.md"
fi

merge_claude_settings

echo
echo "Done. Packages: run packages/debian.sh (Linux) or 'brew bundle --file=packages/Brewfile' (macOS)."
echo "Open a new shell to pick up changes."
