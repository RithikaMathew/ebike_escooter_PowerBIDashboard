"""IPv4-only CONNECT for the dashboard's Tailscale daemon on dual-stack VPNs."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import re
import selectors
import socket
import threading


class Relay(BaseHTTPRequestHandler):
    rbufsize = 0

    def log_message(self, *args):
        pass

    def do_CONNECT(self):
        match = re.fullmatch(r"([a-z0-9.-]+\.tailscale\.(?:com|io|net)):443", self.path)
        if not match:
            self.send_error(403)
            return
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as upstream:
            upstream.settimeout(10)
            try:
                upstream.connect((match[1], 443))
            except OSError:
                self.send_error(502)
                return
            upstream.settimeout(None)
            self.send_response_only(200, "Connection established")
            self.end_headers()
            with selectors.DefaultSelector() as selector:
                selector.register(upstream, selectors.EVENT_READ, self.connection)
                selector.register(self.connection, selectors.EVENT_READ, upstream)
                try:
                    while True:
                        for key, _ in selector.select():
                            chunk = key.fileobj.recv(65536)
                            if not chunk:
                                return
                            key.data.sendall(chunk)
                except OSError:
                    return


def start_relay():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Relay)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}"
