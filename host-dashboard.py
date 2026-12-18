"""Run one isolated public e-bike Funnel host on macOS or Linux."""
import fcntl
import json
import os
from pathlib import Path
import signal
import secrets
import subprocess as sp
import sys
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
STATE = Path.home() / ".ebike-host"
SOCKET = STATE / "daemon.sock"
CLI = ["tailscale", f"--socket={SOCKET}"]
URL = "http://127.0.0.1:8501"
LOGIN_TIMEOUT_SEC = 120


def check_app():
    with urlopen(URL + "/_stcore/health", timeout=3) as response:
        if response.read().strip() != b"ok":
            raise RuntimeError("Streamlit health check failed")


def show_public_link():
    """Report only a public HTTPS route to this dashboard, never a private service."""
    check_app()
    status = json.loads(sp.check_output(CLI + ["status", "--json"]))
    config = json.loads(sp.check_output(CLI + ["funnel", "status", "--json"]))
    domain = (status.get("Self") or {}).get("DNSName", "").rstrip(".")
    address = domain + ":443"
    route = config.get("Web", {}).get(address, {}).get("Handlers", {}).get("/", {})
    if (status.get("BackendState") != "Running" or not domain
            or not config.get("AllowFunnel", {}).get(address)
            or route.get("Proxy") != URL):
        sys.exit("The public dashboard is not configured on this host. Check Tailscale Funnel.")
    print(f"Open on this laptop: {URL}/", flush=True)
    print(f"Public dashboard link: https://{domain}/", flush=True)
    for warning in status.get("Health") or []:
        print(f"Tailscale warning: {warning}", flush=True)


def stop(process):
    if process and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=8)
        except sp.TimeoutExpired:
            process.kill()
            process.wait()


def ipv6_default_iface():
    """Return the interface for the IPv6 default route, if any."""
    try:
        out = sp.check_output(["/sbin/route", "-n", "get", "-inet6", "default"],
                              stderr=sp.DEVNULL, text=True)
    except sp.CalledProcessError:
        return None
    for line in out.splitlines():
        if line.strip().startswith("interface:"):
            return line.split(":", 1)[1].strip() or None
    return None


def main(role):
    os.umask(0o077)
    STATE.mkdir(mode=0o700, exist_ok=True)
    lock = (STATE / "host.lock").open("a")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("This laptop already has an e-bike host running.")
        show_public_link()
        return
    if not (ROOT / ".streamlit/secrets.toml").is_file() and not (ROOT / "power_bi_export.csv").is_file():
        sys.exit("Configure the GitHub token first. See deploy/laptops.md.")
    daemon = app = awake = None
    try:
        daemon_env = os.environ.copy()
        if sys.platform == "darwin" and (ipv6_default_iface() or "").startswith("utun"):
            from relay_ipv4 import start_relay
            daemon_env["HTTPS_PROXY"] = start_relay()
            print("Using IPv4 for Tailscale relay connections.", flush=True)
        app = sp.Popen([str(ROOT / "run-private.sh")], cwd=ROOT,
                       env=dict(os.environ, PYTHON=sys.executable))
        for _ in range(60):
            time.sleep(.5)
            if app.poll() is not None:
                sys.exit("Dashboard failed to start. Check dependencies and port 8501.")
            try:
                check_app()
                break
            except OSError:
                pass
        else:
            sys.exit("Dashboard did not become ready.")
        if sys.platform == "darwin":
            awake = sp.Popen(["/usr/bin/caffeinate", "-i", "-w", str(os.getpid())])
        if SOCKET.exists():
            SOCKET.unlink()
        daemon = sp.Popen(["tailscaled", "--tun=userspace-networking", "--port=0",
                           f"--socket={SOCKET}", f"--statedir={STATE}",
                           f"--state={STATE / 'host.state'}"], env=daemon_env)
        for _ in range(100):
            time.sleep(.1)
            if daemon.poll() is not None:
                sys.exit("E-bike Tailscale daemon stopped.")
            if SOCKET.exists():
                break
        else:
            sys.exit("E-bike socket unavailable.")
        print("Sign in to the dashboard tailnet with an account allowed to assign tag:ebike.", flush=True)
        if not role:
            # Preserve existing host names and generate a stable ID on new laptops.
            identity = STATE / "hostname"
            if not identity.exists():
                current = sp.run(CLI + ["status", "--json"], capture_output=True)
                node = json.loads(current.stdout or b"{}").get("Self") or {}
                name = (node.get("DNSName") or "").split(".")[0]
                if not name.startswith("ebike-"):
                    prefs = sp.check_output(CLI + ["debug", "prefs"])
                    name = json.loads(prefs).get("Hostname") or ""
                identity.write_text(name if name.startswith("ebike-") else "ebike-" + secrets.token_hex(5))
            hostname = identity.read_text().strip()
        else:
            hostname = "ebike-" + role
        print(f"Dashboard host: {hostname}", flush=True)
        try:
            login = sp.run(
                CLI + ["up", "--accept-dns=false", "--advertise-tags=tag:ebike",
                       f"--hostname={hostname}"],
                timeout=LOGIN_TIMEOUT_SEC,
            )
        except sp.TimeoutExpired:
            sys.exit("Tailscale sign-in timed out. Check the network and retry bash host.sh.")
        if login.returncode:
            sys.exit("Tailscale sign-in failed. For an invalid or unauthorized tag, "
                     "see deploy/laptops.md for host permissions.")
        status = json.loads(sp.check_output(CLI + ["status", "--json"]))
        if "tag:ebike" not in (status["Self"].get("Tags") or []):
            sys.exit("Ask the dashboard tailnet admin to approve tag:ebike.")
        if app.poll() is not None:
            sys.exit("Dashboard stopped during sign-in.")
        check_app()
        (STATE / "hostname").write_text(hostname)
        print("Starting public access. Anyone with the link can view this dashboard.", flush=True)
        sp.run(CLI + ["funnel", "--bg", URL], check=True)
        show_public_link()
        print("Keep this terminal open. Ctrl+C stops hosting.", flush=True)
        failures = 0
        while app.poll() is None and daemon.poll() is None:
            time.sleep(5)
            try:
                check_app()
                failures = 0
            except (OSError, RuntimeError):
                failures += 1
                if failures >= 6:
                    sys.exit("Dashboard unresponsive. Restart with bash host.sh.")
        sys.exit("Host process exited. Restart the launcher.")
    finally:
        stop(daemon)
        stop(app)
        stop(awake)


if __name__ == "__main__":
    if len(sys.argv) > 2 or (len(sys.argv) == 2 and sys.argv[1] not in ("student", "professor")):
        sys.exit("Usage: python host-dashboard.py [student|professor]")
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else None)
    except KeyboardInterrupt:
        pass
