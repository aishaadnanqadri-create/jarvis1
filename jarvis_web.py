"""Web interface for JARVIS to make the assistant accessible from any browser."""

import json
import logging
import mimetypes
import socket
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse

from assistant import JarvisAssistant

WEB_ROOT = Path(__file__).resolve().parent / "web"
HOST = "0.0.0.0"
PORT = 8080

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

assistant = JarvisAssistant()

# MIME types for web files
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")


def get_local_ip() -> str:
    """Return a local IP address that other devices can use to connect."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"


class JarvisWebHandler(SimpleHTTPRequestHandler):
    """HTTP handler for the JARVIS web UI and API."""

    def translate_path(self, path: str) -> str:
        parsed = urlparse(path)
        file_path = parsed.path

        if file_path in ("/", ""):
            return str(WEB_ROOT / "index.html")

        if file_path.startswith("/static/"):
            requested = file_path[len("/static/") :].lstrip("/")
            return str(WEB_ROOT / requested)

        return str(WEB_ROOT / file_path.lstrip("/"))

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self.path = "/index.html"
            return super().do_GET()

        if self.path == "/api/status":
            self.send_json({"status": "ok", "message": "JARVIS web interface is running."})
            return

        return super().do_GET()

    def do_POST(self) -> None:
        if self.path == "/api/command":
            self.handle_api_command()
            return

        self.send_error(404, "Not Found")

    def do_OPTIONS(self) -> None:
        """Handle OPTIONS requests for CORS."""
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def end_headers(self) -> None:
        """Add CORS headers to all responses."""
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

    def handle_api_command(self) -> None:
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8")
        try:
            data = json.loads(body)
            command = str(data.get("command", "")).strip()
        except (json.JSONDecodeError, ValueError):
            self.send_json({"error": "Invalid JSON payload."}, status=400)
            return

        if not command:
            self.send_json({"response": "Please enter a command."})
            return

        try:
            response = assistant.process_text_command(command)
            self.send_json({"response": response})
        except Exception as e:
            logger.error("Error processing command: %s", str(e))
            self.send_json({"response": f"Error: {str(e)}"}, status=500)

    def send_json(self, data: dict, status: int = 200) -> None:
        encoded = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args) -> None:
        logger.info("%s - - %s", self.client_address[0], format % args)


def run_server(host: str = HOST, port: int = PORT) -> None:
    server_address = (host, port)
    httpd = ThreadingHTTPServer(server_address, JarvisWebHandler)
    local_ip = get_local_ip()

    logger.info("=" * 60)
    logger.info("🤖 JARVIS Web Server Started")
    logger.info("=" * 60)
    logger.info("Open the following URL in your browser:")
    logger.info("")
    logger.info("  📱 Local: http://localhost:%s", port)
    logger.info("  🌐 Network: http://%s:%s", local_ip, port)
    logger.info("")
    logger.info("=" * 60)

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Stopping JARVIS web server...")
        httpd.server_close()


if __name__ == "__main__":
    run_server()
