# dotfiles

Bash on Linux, zsh on macOS, shared config in between. Plain git repo + a
symlink script — no dotfile manager required.

## Setup on a new machine

```sh
git clone https://github.com/pixil98/dotfiles ~/src/dotfiles
cd ~/src/dotfiles

./packages/debian.sh                      # Linux (Debian/Ubuntu)
brew bundle --file=packages/Brewfile      # macOS

./install.sh                              # symlink configs into $HOME
```

Then fill in your git identity in `~/.gitconfig.local` and open a new shell.

`install.sh` is safe to re-run. Anything it would replace is moved to
`~/.dotfiles-backup/<timestamp>/` first.

## Layout

| Repo path                | Linked to                 | Notes |
|--------------------------|---------------------------|-------|
| `bash/bashrc`            | `~/.bashrc`               | Linux shell |
| `zsh/zshrc`              | `~/.zshrc`                | macOS shell |
| `shell/common.sh`        | (sourced by both)         | PATH, env, aliases |
| `shell/k8s.sh`           | (sourced by both)         | kubectl/talos aliases, `lab` |
| `git/gitconfig`          | `~/.gitconfig`            | |
| `git/ignore`             | `~/.config/git/ignore`    | global gitignore |
| `tmux/tmux.conf`         | `~/.tmux.conf`            | |
| `vim/vimrc`              | `~/.vimrc`                | no plugins |
| `starship/starship.toml` | `~/.config/starship.toml` | prompt |
| `ssh/config`             | `~/.ssh/config`           | defaults only |

Because they're symlinks, editing a file in the repo takes effect immediately
(new shell, `tmux source ~/.tmux.conf`, etc.). Commit when you're happy.

## Machine-specific stuff (never committed)

- `~/.shellrc.local` — extra shell config, sourced last by bash and zsh
- `~/.gitconfig.local` — `[user]` name/email, work overrides
- `~/.ssh/config.d/*.conf` — host blocks

## Daily use

**Lab clusters.** `lab <env>` points kubectl, talosctl, and k9s at
`$LAB_DIR/<env>/{kubeconfig,talosconfig}` (default `LAB_DIR=~/homelab-deployments`)
for the current shell only. It tab-completes. The prompt shows the active cluster
and turns **red for production**. `lab` shows status; `lab off` clears it.

```sh
lab production
k get nodes          # k = kubectl
t health             # t = talosctl
k9s
```

**Shell.** `Ctrl-R` fuzzy history, `Ctrl-T` fuzzy file picker, `Alt-C` fuzzy cd,
`z <part-of-dir>` jumps to frequent directories. `ll` / `la` / `lt` for listings.
`terraform` and `tf` run `tofu`.

**git aliases.** `g st`, `g lg`, `g ds`, `g ca`, `g undo`, `g unstage`. See `git/gitconfig`.

**tmux.** Prefix is the default `C-b`. `|` and `-` split, `h/j/k/l` move between panes,
`r` reloads the config. Mouse is on. Copying over SSH reaches your local clipboard (OSC52).
When tmux runs inside tmux (Mac → bastion), press `C-b C-b` to send the prefix to the inner session.

## Adding a new dotfile

1. Move it into the repo (e.g. `mv ~/.inputrc readline/inputrc`).
2. Add a `repo/path:dest` line to `LINKS` in `install.sh`.
3. Run `./install.sh`.
