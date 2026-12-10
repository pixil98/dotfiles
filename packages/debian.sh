#!/usr/bin/env bash
# Install CLI tools on Debian 13 (trixie). Safe to re-run.
#   apt packages     -> system-wide (needs sudo)
#   talosctl, flux   -> ~/.local/bin from GitHub releases (checksum-verified)
#
# Pin versions with env vars, e.g. TALOS_VERSION=v1.11.5 ./packages/debian.sh
# (talosctl should roughly match the Talos version your clusters run).
set -euo pipefail

# curl and jq are needed by this script itself.
APT_PACKAGES=(tmux fzf starship glab vim curl jq)

echo "==> apt packages"
sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends "${APT_PACKAGES[@]}"

# yq: the Go version (mikefarah/yq), which is only in trixie-backports.
# The plain "yq" package is a different, Python-based tool, and installing
# it replaces yq-go. "yq-" makes sure it's removed.
echo "==> yq-go (backports)"
sudo apt-get install -y -t trixie-backports yq-go yq-

BIN="$HOME/.local/bin"
mkdir -p "$BIN"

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
echo "Done. Installed to $BIN: talosctl flux"
