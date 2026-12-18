# E-bike dashboard — Public hosting

**Viewing only?** Open the link your host sends. No installation or sign-in is required. [Original Mac host](https://ebike-student.tail130b41.ts.net/) (available while running).

## 1. First-time hosting setup (once per laptop)

Before starting, obtain repository access, your own read-only GitHub token for `RithikaMathew/powerbi-data`, and [Tailscale hosting permissions](deploy/laptops.md).

### Mac

Open VS Code and select **Terminal → New Terminal**. If Git is missing, install it first and wait for installation to finish:

```bash
xcode-select --install
```

Clone the repository:

```bash
cd ~
git clone https://github.com/RithikaMathew/ebike_escooter_PowerBIDashboard.git ebike-dashboard
```

Install uv if missing:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Install Homebrew if missing:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Follow the installers' PATH instructions and restart VS Code if needed. Continue to Section 2 to start hosting.

### Windows

For this one-time installation, open PowerShell as administrator (outside VS Code):

```powershell
wsl --install -d Debian
```

Restart if prompted. Open Debian from Start and create a Linux username and password. Then open VS Code, install the Microsoft WSL extension if needed, and connect to Debian using **WSL: Connect to WSL using Distro** from the Command Palette. Select Debian, then select **Terminal → New Terminal**. In the Debian terminal, run:

```bash
sudo apt-get update
sudo apt-get install -y curl git
curl -LsSf https://astral.sh/uv/install.sh | sh
source "$HOME/.local/bin/env"
git clone https://github.com/RithikaMathew/ebike_escooter_PowerBIDashboard.git ~/ebike-dashboard
```

Continue to Section 2 to start hosting.

## 2. Start hosting (first time and every time after)

**Mac — VS Code → Terminal → New Terminal:**

```bash
cd ~/ebike-dashboard
bash host.sh
```

**Windows — VS Code connected to Debian (WSL) → Terminal → New Terminal:**

```bash
cd ~/ebike-dashboard
bash deploy/windows-host.sh
```

On first use, follow the GitHub token and Tailscale sign-in prompts. Keep your token private; it is stored in `.streamlit/secrets.toml`.

## 3. Open and share the dashboard

- Copy the URL beside **Public dashboard link** in the VS Code terminal.
- Open that HTTPS link directly in your browser and share it with others. For example, `https://professor-laptop.tail130b41.ts.net/` (illustrative only; use the actual printed URL).
- Opening localhost is optional and not required.
- Each host has its own public link. If the original host sleeps, share the new host's link.
- Keep the terminal open, laptop awake, and internet connected.
- Press Ctrl+C to stop hosting.

The hosting scripts use uv to launch the dashboard and manage Python dependencies. No separate dependency installation or local dashboard launch is required according to the project instructions.
