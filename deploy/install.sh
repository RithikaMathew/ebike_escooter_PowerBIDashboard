#!/bin/bash
# Run on a dedicated lab VM as root from the extracted bundle.
set -euo pipefail
cd "$(dirname "$0")/.."
base=/opt/ebike
account=ebike-dashboard
test "$(id -u)" = 0
python3.13 -c 'import venv'
if ! id "$account" >/dev/null 2>&1; then
  useradd --system --user-group --home-dir /var/lib/ebike-dashboard --shell /usr/sbin/nologin "$account"
fi
install -d -m 0755 "$base" "$base/app" "$base/app/tabs" "$base/app/results"
install -d -m 0750 -g "$account" /etc/ebike-dashboard "$base/app/.streamlit"
if [[ ! -s /etc/ebike-dashboard/secrets.toml ]]; then
  echo 'Configure /etc/ebike-dashboard/secrets.toml per deploy/README.md, then rerun.'
  exit 1
fi
chown root:"$account" /etc/ebike-dashboard/secrets.toml
chmod 0640 /etc/ebike-dashboard/secrets.toml
python3.13 - <<'PY'
import tomllib
with open('/etc/ebike-dashboard/secrets.toml', 'rb') as f:
    if not tomllib.load(f).get('GITHUB_DATA_TOKEN'):
        raise SystemExit('Missing GITHUB_DATA_TOKEN')
PY
if systemctl is-active --quiet ebike-dashboard.service; then
  systemctl stop ebike-dashboard.service
fi
python3.13 -m venv "$base/venv"
"$base/venv/bin/python" -m pip install -r requirements-private.txt
"$base/venv/bin/python" -m pip check
install -d -m 0755 "$base/app/assets"
install -m 0644 assets/uf.png assets/lab.jpeg "$base/app/assets/"
install -m 0644 app.py dashboard_core.py census_tracts.geojson "$base/app/"
install -m 0644 tabs/*.py "$base/app/tabs/"
install -m 0644 results/flhsmv_comparison.json "$base/app/results/"
cp -R results/figures "$base/app/results/"
cp -R figures "$base/app/"
chmod -R a+rX "$base/app/results/figures" "$base/app/figures"
install -m 0755 run-private.sh "$base/app/"
ln -sfn /etc/ebike-dashboard/secrets.toml "$base/app/.streamlit/secrets.toml"
# The Insights tab writes one directory above app.py.
ln -sfnT /var/lib/ebike-dashboard "$base/results"
install -m 0644 deploy/ebike-dashboard.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now ebike-dashboard.service
curl --retry 12 --retry-delay 2 --retry-connrefused -fsS http://127.0.0.1:8501/_stcore/health
