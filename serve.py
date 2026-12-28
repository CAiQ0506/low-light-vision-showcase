"""Serve the visualization locally using Python's standard library."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import socket
import webbrowser


class PreviewServer(ThreadingHTTPServer):
    def server_bind(self):
        # Windows address reuse can let two servers claim the same port.
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.allow_reuse_address = False
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765, help="Local port (default: 8765)")
    parser.add_argument("--no-browser", action="store_true", help="Do not open a browser tab")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")

    root = Path(__file__).resolve().parent
    if not (root / "index.html").is_file():
        parser.exit(1, "index.html is missing. Run serve.py from a complete copy of the project.\n")

    host = "127.0.0.1"
    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    try:
        server = PreviewServer((host, args.port), handler)
    except OSError as error:
        parser.exit(1, f"Could not listen on {host}:{args.port}: {error}. Try another --port.\n")

    url = f"http://{host}:{args.port}/"
    with server:
        print(f"Preview: {url}\nPress Ctrl+C to stop.", flush=True)
        if not args.no_browser:
            try:
                webbrowser.open(url)
            except (OSError, webbrowser.Error):
                print("Open the preview address above in your browser.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nPreview stopped.")


if __name__ == "__main__":
    main()
