#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
install_tool() {
  if [[ "$(uname -s)" == Darwin ]] && command -v brew >/dev/null; then
    brew install "$1"
  else
    echo "Install $1 first, then run bash host.sh again." >&2
    exit 1
  fi
}
command -v tailscale >/dev/null && command -v tailscaled >/dev/null || install_tool tailscale
command -v uv >/dev/null || install_tool uv
if [[ ! -f power_bi_export.csv && ! -s .streamlit/secrets.toml ]]; then
  umask 077
  mkdir -p .streamlit
  read -r -s -p "Read-only GitHub token for RithikaMathew/powerbi-data (hidden): " token
  echo
  [[ "$token" =~ ^[a-zA-Z0-9_]+$ ]] || { echo "Invalid token format."; exit 1; }
  printf 'GITHUB_DATA_TOKEN = "%s"\n' "$token" > .streamlit/secrets.toml
  unset token
fi
exec uv run --locked host-dashboard.py "$@"
