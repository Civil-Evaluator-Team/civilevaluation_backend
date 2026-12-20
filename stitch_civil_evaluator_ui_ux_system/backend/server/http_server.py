
from http.server import HTTPServer, BaseHTTPRequestHandler
import json


class CivilEvaluatorServer(BaseHTTPRequestHandler):

    def send_json(self, status_code, data):

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()

        self.wfile.write(
            json.dumps(data).encode("utf-8")
        )

    def do_GET(self):

        print("Requested URL:", repr(self.path))

        if self.path == "/":

            self.send_json(200, {
                "message": "Welcome to Civil Evaluator Backend",
                "status": "success"
            })

        elif self.path == "/health":

            self.send_json(200, {
                "message": "Server is running",
                "status": "success"
            })

        elif self.path == "/test":

            self.send_json(200, {
                "message": "API is working successfully",
                "status": "success"
            })

        else:

            self.send_json(404, {
                "message": "Endpoint not found",
                "status": "error"
            })


def start_server():

    server_address = ("127.0.0.1", 8000)

    http_server = HTTPServer(
        server_address,
        CivilEvaluatorServer
    )

    print("Civil Evaluator Backend Started!")
    print("Server running at http://127.0.0.1:8000")

    http_server.serve_forever()
