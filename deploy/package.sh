#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export COPYFILE_DISABLE=1
tar -czf ebike-lab.tar.gz app.py dashboard_core.py assets/uf.png assets/lab.jpeg run-private.sh requirements-private.txt \
  deploy/README.md deploy/install.sh deploy/ebike-dashboard.service \
  census_tracts.geojson tabs/*.py results/flhsmv_comparison.json \
  figures/*.png results/figures/*/*.png
tar -czf ebike-laptops.tar.gz app.py dashboard_core.py assets/uf.png assets/lab.jpeg host-dashboard.py relay_ipv4.py local.py run-private.sh \
  pyproject.toml uv.lock START-HERE.md host.sh deploy/windows-host.sh deploy/laptops.md census_tracts.geojson tabs/*.py \
  results/flhsmv_comparison.json figures/*.png results/figures/*/*.png
