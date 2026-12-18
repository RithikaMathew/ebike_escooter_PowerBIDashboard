# Public laptop hosting

Only hosts need Tailscale and repository access. Visitors can view all dashboard tabs, including report numbers and example cases, without authentication.

1. Invite each host operator to the dashboard network. Authorize the operator to assign `tag:ebike` in [Access controls](https://login.tailscale.com/admin/acls). Keep unrelated policy entries intact.
2. Enable HTTPS and allow Funnel for the dashboard hosts. If the launcher reports that the node is excluded, use its approval URL or merge this entry into the existing `nodeAttrs` array for the dashboard network.

```json
{"target": ["tag:ebike"], "attr": ["funnel"]}
```

3. Give the operator read access to the private data repository and send the [quick start](../START-HERE.md) with access to the Git repository. Never send credentials or copy ~/.ebike-host.
4. Test the printed public URL from a phone on cellular with Tailscale off. Allow time for DNS updates. Check that charts load.

Run `bash host.sh` on Mac or `bash deploy/windows-host.sh` in Debian on Windows. The launcher keeps a separate identity for each host and prints the actual public URL. Share the active host’s URL whenever you switch laptops. No GitHub Pages registration is needed.

On macOS with a VPN IPv6 default route, this launcher uses a local IPv4 connection for the Tailscale daemon’s HTTPS traffic. It leaves the system routing table unchanged.
