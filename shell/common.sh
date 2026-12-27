# Shared shell config, sourced by both bashrc (Linux) and zshrc (macOS).
# Keep this POSIX-ish: no bash-only or zsh-only syntax.

# --- PATH -------------------------------------------------------------------
for d in "$HOME/.local/bin" "$HOME/bin" "$HOME/go/bin"; do
  case ":$PATH:" in *":$d:"*) ;; *) [ -d "$d" ] && PATH="$d:$PATH" ;; esac
done
export PATH

# --- Environment ------------------------------------------------------------
export EDITOR=vim VISUAL=vim

# kubectl, flux, helm and talosctl use the config in the current directory, so
# a command talks to the cluster whose directory you're in (e.g.
# ~/homelab-deployments/production). Anywhere else they fail rather than
# reach a cluster you didn't mean.
export KUBECONFIG=./kubeconfig
export TALOSCONFIG=./talosconfig

have() { command -v "$1" >/dev/null 2>&1; }

# Runs a command with a time limit in seconds, so a tool that hangs can't stall
# shell startup. Uses perl because macOS has no timeout(1).
_run_with_timeout() { perl -e 'alarm shift; exec @ARGV' "$@" 2>/dev/null; }

# --- Aliases ----------------------------------------------------------------
# This machine uses OpenTofu; scripts should call tofu directly.
alias terraform=tofu
