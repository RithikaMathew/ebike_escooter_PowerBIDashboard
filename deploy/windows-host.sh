#!/bin/bash
# Install a private copy of the Tailscale binaries in Debian 13 under WSL.
set -euo pipefail
cd "$(dirname "$0")/.."
source /etc/os-release
if [[ "$ID" != debian || "$VERSION_CODENAME" != trixie ]]; then
  echo "Use Debian 13 (trixie) under WSL for this installer."
  exit 1
fi
export PATH="$HOME/.ebike-tools/usr/bin:$HOME/.ebike-tools/usr/sbin:$PATH"
if [[ ! -x "$HOME/.ebike-tools/usr/sbin/tailscaled" ]]; then
  sudo apt-get update
  sudo apt-get install -y curl ca-certificates python3.13-venv libgomp1
  base=https://pkgs.tailscale.com/stable/debian
  curl -fsSL "$base/trixie.noarmor.gpg" | sudo tee /usr/share/keyrings/tailscale-archive-keyring.gpg >/dev/null
  curl -fsSL "$base/trixie.tailscale-keyring.list" | sudo tee /etc/apt/sources.list.d/tailscale.list >/dev/null
  sudo apt-get update
  (
    work=$(mktemp -d)
    cd "$work"
    apt-get download tailscale
    dpkg-deb -x tailscale_*.deb "$HOME/.ebike-tools"
  )
fi
exec bash host.sh "$@"
