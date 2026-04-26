import json
import os
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs

from jinja2 import Environment, FileSystemLoader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_FILE = os.path.join(BASE_DIR, "storage", "data.json")

env = Environment(loader=FileSystemLoader(os.path.join(BASE_DIR, "templates")))


def load_messages():
    if os.path.exists(STORAGE_FILE):
        with open(STORAGE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_message(username, message):
    data = load_messages()
    timestamp = str(datetime.now())
    data[timestamp] = {"username": username, "message": message}
    with open(STORAGE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def read_file(path, mode="r"):
    with open(path, mode) as f:
        return f.read()


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        route = self.path

        if route == "/":
            self._send_html("index.html")
        elif route == "/message.html" or route == "/message":
            self._send_html("message.html")
        elif route == "/read":
            self._send_read()
        elif route == "/style.css":
            self._send_static(os.path.join(BASE_DIR, "style.css"), "text/css")
        elif route == "/logo.png":
            self._send_static(os.path.join(BASE_DIR, "logo.png"), "image/png")
        else:
            self._send_error()

    def do_POST(self):
        if self.path == "/message":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8")
            params = parse_qs(body)
            username = params.get("username", [""])[0]
            message = params.get("message", [""])[0]
            save_message(username, message)
            self.send_response(302)
            self.send_header("Location", "/message.html")
            self.end_headers()
        else:
            self._send_error()

    def _send_html(self, filename):
        try:
            content = read_file(os.path.join(BASE_DIR, filename))
            self._respond(200, content, "text/html")
        except FileNotFoundError:
            self._send_error()

    def _send_static(self, filepath, content_type):
        try:
            if content_type.startswith("image"):
                data = read_file(filepath, "rb")
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.end_headers()
                self.wfile.write(data)
            else:
                content = read_file(filepath)
                self._respond(200, content, content_type)
        except FileNotFoundError:
            self._send_error()

    def _send_read(self):
        messages = load_messages()
        template = env.get_template("read.html")
        html = template.render(messages=messages)
        self._respond(200, html, "text/html")

    def _send_error(self):
        try:
            content = read_file(os.path.join(BASE_DIR, "error.html"))
        except FileNotFoundError:
            content = "<h1>404 Not Found</h1>"
        self._respond(404, content, "text/html")

    def _respond(self, code, content, content_type):
        self.send_response(code)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.end_headers()
        self.wfile.write(content.encode("utf-8"))


def main():
    server = HTTPServer(("0.0.0.0", 3000), Handler)
    print("Server started on http://localhost:3000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    main()
