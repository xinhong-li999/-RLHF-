"""Simple HTTP server with CORS headers for serving images to Label Studio."""
import http.server
from config import IMAGE_DIR, IMAGE_SERVER_IMAGE_SERVER_PORT


class CORSHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=IMAGE_DIR, **kwargs)

    def send_response(self, code, message=None):
        super().send_response(code, message)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS, HEAD")
        self.send_header("Access-Control-Allow-Headers", "*")

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()


if __name__ == "__main__":
    print(f"Image server with CORS on http://localhost:{IMAGE_SERVER_PORT}/")
    http.server.HTTPServer(("0.0.0.0", IMAGE_SERVER_PORT), CORSHandler).serve_forever()
