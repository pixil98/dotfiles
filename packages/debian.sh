#!/usr/bin/env bash
# Install CLI tools on Debian/Ubuntu. Safe to re-run.
#   apt packages  -> system-wide (needs sudo)
#   k9s, talosctl, flux -> ~/.local/bin from GitHub releases (checksum-verified)
#
# Pin versions with env vars, e.g. TALOS_VERSION=v1.11.5 ./packages/debian.sh
# (talosctl should roughly match the Talos version your clusters run).
set -euo pipefail

APT_PACKAGES=(
  tmux fzf fd-find bat eza direnv starship zoxide git-delta
  vim shellcheck kubectx ripgrep jq yq curl
)

echo "==> apt packages"
sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends "${APT_PACKAGES[@]}"

BIN="$HOME/.local/bin"
mkdir -p "$BIN"

# Debian renames these binaries; give them their usual names.
ln -sf /usr/bin/fdfind "$BIN/fd"
ln -sf /usr/bin/batcat "$BIN/bat"

case "$(uname -m)" in
  x86_64) ARCH=amd64 ;;
  aarch64|arm64) ARCH=arm64 ;;
  *) echo "unsupported arch $(uname -m)" >&2; exit 1 ;;
esac

latest() { # latest release tag for owner/repo
  curl -fsSL "https://api.github.com/repos/$1/releases/latest" | jq -r .tag_name
}

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# --- talosctl ---------------------------------------------------------------
TALOS_VERSION="${TALOS_VERSION:-$(latest siderolabs/talos)}"
echo "==> talosctl $TALOS_VERSION"
base="https://github.com/siderolabs/talos/releases/download/$TALOS_VERSION"
curl -fsSL -o "$TMP/talosctl-linux-$ARCH" "$base/talosctl-linux-$ARCH"
curl -fsSL -o "$TMP/sha256sum.txt" "$base/sha256sum.txt"
(cd "$TMP" && grep " talosctl-linux-$ARCH\$" sha256sum.txt | sha256sum -c -)
install -m 0755 "$TMP/talosctl-linux-$ARCH" "$BIN/talosctl"

# --- k9s --------------------------------------------------------------------
K9S_VERSION="${K9S_VERSION:-$(latest derailed/k9s)}"
echo "==> k9s $K9S_VERSION"
base="https://github.com/derailed/k9s/releases/download/$K9S_VERSION"
f="k9s_Linux_$ARCH.tar.gz"
curl -fsSL -o "$TMP/$f" "$base/$f"
curl -fsSL -o "$TMP/k9s.sha256" "$base/checksums.sha256"
(cd "$TMP" && grep " $f\$" k9s.sha256 | sha256sum -c -)
tar -xzf "$TMP/$f" -C "$TMP" k9s
install -m 0755 "$TMP/k9s" "$BIN/k9s"

# --- flux -------------------------------------------------------------------
FLUX_VERSION="${FLUX_VERSION:-$(latest fluxcd/flux2)}"
echo "==> flux $FLUX_VERSION"
v="${FLUX_VERSION#v}"
base="https://github.com/fluxcd/flux2/releases/download/$FLUX_VERSION"
f="flux_${v}_linux_$ARCH.tar.gz"
curl -fsSL -o "$TMP/$f" "$base/$f"
curl -fsSL -o "$TMP/flux.sha256" "$base/flux_${v}_checksums.txt"
(cd "$TMP" && grep " $f\$" flux.sha256 | sha256sum -c -)
tar -xzf "$TMP/$f" -C "$TMP" flux
install -m 0755 "$TMP/flux" "$BIN/flux"

echo
echo "Done. Installed to $BIN: talosctl k9s flux"
