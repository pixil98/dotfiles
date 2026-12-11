# dotfiles

Bash on Linux, zsh on macOS, shared config in between. Plain git repo + a
symlink script — no dotfile manager required.

## Setup on a new machine

```sh
git clone https://github.com/pixil98/dotfiles ~/src/dotfiles
cd ~/src/dotfiles

./packages/debian.sh                      # Linux (Debian 13)
brew bundle --file=packages/Brewfile      # macOS

./install.sh                              # symlink configs into $HOME
```

Then fill in your git identity in `~/.gitconfig.local` and open a new shell.

`install.sh` is safe to re-run. Anything it would replace is moved to
`~/.dotfiles-backup/<timestamp>/` first.

## What gets installed

| Tool       | What it is                                          | Linux source |
|------------|-----------------------------------------------------|--------------|
| tmux       | terminal multiplexer                                | apt |
| fzf        | fuzzy finder: Ctrl-R history, Ctrl-T files, Alt-C cd | apt |
| starship   | the prompt (git branch, active k8s cluster)         | apt |
| yq         | Go version (mikefarah/yq), package `yq-go`          | apt (trixie-backports) |
| vim, curl, jq | basics; curl/jq are used by `debian.sh` itself   | apt |
| talosctl   | Talos node management                               | GitHub release → `~/.local/bin` |
| flux       | Flux CLI                                            | GitHub release → `~/.local/bin` |
| glab       | GitLab CLI                                          | apt |

## Layout

| Repo path                | Linked to                 | Notes |
|--------------------------|---------------------------|-------|
| `bash/bashrc`            | `~/.bashrc`               | Linux shell |
| `zsh/zshrc`              | `~/.zshrc`                | macOS shell |
| `shell/common.sh`        | (sourced by both)         | PATH, EDITOR, `terraform=tofu` |
| `git/gitconfig`          | `~/.gitconfig`            | |
| `git/ignore`             | `~/.config/git/ignore`    | global gitignore |
| `tmux/tmux.conf`         | `~/.tmux.conf`            | |
| `vim/vimrc`              | `~/.vimrc`                | no plugins |
| `starship/starship.toml` | `~/.config/starship.toml` | prompt |
| `ssh/config`             | `~/.ssh/config`           | defaults only |
| `claude/CLAUDE.md`       | `~/.claude/CLAUDE.md`     | global Claude Code instructions |
| `claude/statusline.py`   | `~/.claude/statusline.py` | Claude Code status line |
| `claude/skills/<name>/`  | `~/.claude/skills/<name>` | one link per skill; other skills there are left alone |
| `claude/rules/<name>.md` | `~/.claude/rules/<name>.md` | one link per rule; `paths:` rules load only for matching files |
| `claude/settings.base.json` | `~/.claude/settings.json` | **merged, not linked** — see below |

Because they're symlinks, editing a file in the repo takes effect immediately
(new shell, `tmux source ~/.tmux.conf`, etc.). Commit when you're happy.

The exception is Claude Code's `settings.json`. Claude Code rewrites that file
itself (`/model`, `/config`, plugins), which would dirty the repo and can
replace a symlink with a plain file. So `install.sh` merges
`claude/settings.base.json` into the real file instead: baseline values win,
lists like permission rules are unioned, and anything else in the file stays
machine-local. Re-run `./install.sh` after editing the baseline. Removing an
entry from a baseline list doesn't remove it from machines that already have
it; delete it there by hand.

## Machine-specific stuff (never committed)

- `~/.shellrc.local` — extra shell config, sourced last by bash and zsh
- `~/.gitconfig.local` — `[user]` name/email, work overrides
- `~/.ssh/config.d/*.conf` — host blocks
- `~/.claude/CLAUDE.local.md` — extra Claude instructions, imported by `~/.claude/CLAUDE.md`
- `~/.claude/settings.json` — everything beyond the baseline (plugins, marketplaces,
  extra permission rules)

Never put Claude's runtime state in the repo: `~/.claude.json`, `.credentials.json`,
`projects/`, `history.jsonl`, `plugins/`, etc.

## Notes

**Prompt.** When `KUBECONFIG` points at a cluster, the prompt shows it.
Production shows as a red **⎈ PROD**.

**tmux.** Prefix is the default `C-b`. `|` and `-` split, `h/j/k/l` move between panes,
`r` reloads the config. Mouse is on. Copying over SSH reaches your local clipboard (OSC52).

## Adding a new dotfile

1. Move it into the repo (e.g. `mv ~/.inputrc readline/inputrc`).
2. Add a `repo/path:dest` line to `LINKS` in `install.sh`.
3. Run `./install.sh`.
