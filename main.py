import json
import mimetypes
import urllib.parse
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

BASE_DIR = Path(__file__).parent
STORAGE_DIR = BASE_DIR / "storage"
DATA_FILE = STORAGE_DIR / "data.json"

jinja_env = Environment(loader=FileSystemLoader(str(BASE_DIR / "templates")))


class HttpHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        route = urllib.parse.urlparse(self.path).path

        if route in ("/", "/index.html"):
            self.send_html("index.html")
        elif route == "/message.html":
            self.send_html("message.html")
        elif route == "/read":
            self.send_read_page()
        elif route == "/style.css":
            self.send_static("style.css", "text/css")
        elif route == "/logo.png":
            self.send_static("logo.png", "image/png")
        else:
            static_file = BASE_DIR / route.lstrip("/")
            if static_file.is_file() and static_file.parent == BASE_DIR:
                mime_type, _ = mimetypes.guess_type(str(static_file))
                self.send_static(static_file.name, mime_type or "application/octet-stream")
            else:
                self.send_html("error.html", status=404)

    def do_POST(self):
        route = urllib.parse.urlparse(self.path).path
        if route == "/message":
            length = int(self.headers.get("Content-Length", 0))
            raw_data = self.rfile.read(length)
            self.save_message(raw_data)
            self.send_response(302)
            self.send_header("Location", "/read")
            self.end_headers()
        else:
            self.send_html("error.html", status=404)

    def send_html(self, filename, status=200):
        file_path = BASE_DIR / filename
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        with open(file_path, "rb") as f:
            self.wfile.write(f.read())

    def send_static(self, filename, content_type):
        file_path = BASE_DIR / filename
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        with open(file_path, "rb") as f:
            self.wfile.write(f.read())

    def send_read_page(self):
        messages = self.load_messages()
        template = jinja_env.get_template("read.html")
        rendered = template.render(messages=messages)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(rendered.encode("utf-8"))

    @staticmethod
    def load_messages():
        if not DATA_FILE.exists():
            return {}
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
        if not content:
            return {}
        return json.loads(content)

    def save_message(self, raw_data: bytes):
        decoded = urllib.parse.unquote_plus(raw_data.decode())
        payload = {key: value for key, value in [pair.split("=", 1) for pair in decoded.split("&")]}

        STORAGE_DIR.mkdir(exist_ok=True)
        messages = self.load_messages()
        messages[str(datetime.now())] = {
            "username": payload.get("username", ""),
            "message": payload.get("message", ""),
        }
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)


def run(server_class=HTTPServer, handler_class=HttpHandler):
    server_address = ("", 3000)
    httpd = server_class(server_address, handler_class)
    print("Server running on http://localhost:3000")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        httpd.server_close()


if __name__ == "__main__":
    run()
