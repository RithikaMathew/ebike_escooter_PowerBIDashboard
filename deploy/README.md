# Florida crash dashboard on a dedicated lab VM

Use a fresh, always-on Debian 13 VM with persistent disk, systemd and
outbound internet access. Configure the hypervisor to start it after a
host reboot. Reserve this VM for the dashboard. Run all commands on the
VM. No laptop tunnel, network share, existing Tailscale state or personal
GitHub credential is required.

## 1. Prepare the private network

Have the lab administrator create a dedicated lab-owned tailnet for this
dashboard, enable MagicDNS and HTTPS certificates, and restrict membership
to authorized viewers and administrators. Keep the VM console available.
Use a fresh Tailscale installation from the
[Linux instructions](https://tailscale.com/download/linux/debian-trixie).
Do not copy another node's state or keys.

In the new tailnet, replace the default broad access policy with a
restricted policy like this one. Substitute real lab identities first.
This example permits dashboard HTTPS only. Use the VM console for admin
access. Never replace a shared network's policy with this example.

```json
{
  "groups": {
    "group:dashboard-viewers": ["viewer@example.edu", "admin@example.edu"]
  },
  "tagOwners": {"tag:ebike": ["autogroup:admin"]},
  "grants": [
    {"src": ["group:dashboard-viewers"], "dst": ["tag:ebike"], "ip": ["tcp:443"]}
  ]
}
```

Sign in using a lab administrator authorized to assign the tag.
Confirm the new node, its tag and the correct tailnet in the admin console.
Review the device key expiry setting and arrange renewal before expiry.

```sh
sudo systemctl enable --now tailscaled
sudo tailscale up --hostname=ebike-dashboard --advertise-tags=tag:ebike
sudo tailscale status
```

## 2. Install the app

Transfer ebike-lab.tar.gz through the lab's approved file transfer system.
Extract into a clean directory and review the installer before running it.

```sh
mkdir ebike-lab
cd ebike-lab
tar -xzf ../ebike-lab.tar.gz
sudo apt-get update
sudo apt-get install -y python3.13-venv curl libgomp1
sudo install -d -m 0700 /etc/ebike-dashboard
sudoedit /etc/ebike-dashboard/secrets.toml
```

Enter the following line with a lab-managed GitHub token restricted to
read-only Contents access for RithikaMathew/powerbi-data. Arrange rotation
with the repository owner. The lab needs continuing access to that repo.
Keep the token outside the bundle and out of shell history.

```toml
GITHUB_DATA_TOKEN = "replace-with-lab-token"
```

```sh
sudo bash deploy/install.sh
sudo systemctl status ebike-dashboard --no-pager
sudo tailscale serve status
```

Expect 'ok' from the local health check and no pre-existing Serve routes.
If there are routes, check the VM identity before continuing. The installer
starts the app on loopback only. No inbound public web port is required.

## 3. Enable persistent private HTTPS

```sh
sudo tailscale serve --bg http://127.0.0.1:8501
sudo tailscale serve status
```

Use the exact HTTPS URL printed by [Tailscale Serve](https://tailscale.com/docs/reference/tailscale-cli/serve).
Keep Funnel disabled. The URL is for approved viewers connected to this
tailnet. Serve runs in the background and systemd starts both services on boot.

## 4. Acceptance and operations

- Open the URL from an authorized device. Check charts, filters, maps and
  all 11 tabs. The health endpoint alone does not test GitHub data access.
- Confirm a device outside the viewer group cannot open the dashboard.
- Disconnect the developer laptop, reboot the VM and repeat the viewer
  test without logging into the VM to restart anything.
- For diagnostics use `sudo journalctl -u ebike-dashboard -n 100`,
  `sudo tailscale status` and `sudo tailscale serve status`.
- After token rotation run `sudo systemctl restart ebike-dashboard`.
  For app upgrades, back up the VM and rerun the installer from a new
  bundle during a maintenance window. Installation stops the existing app.
- Protect the VM disk and backups. The latest Insights snapshot is in
  /var/lib/ebike-dashboard. Keep the VM patched and monitor disk usage,
  service availability and credential expiry.
- To withdraw access run `sudo tailscale serve --https=443 off` followed by
  `sudo systemctl disable --now ebike-dashboard`.
- The previous Streamlit Cloud deployment is separate. If the dashboard
  must be private everywhere, have its owner restrict or retire that copy
  after acceptance.
