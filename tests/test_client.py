import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import patch

from prefetch_sdk import Prefetch, PrefetchError


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self.server.calls.append((self.command, self.path, self.headers["X-API-Key"], body))
        if self.path == "/search":
            self.send_response(429)
            self.end_headers()
            self.wfile.write(b'{"error":"slow down","retryable":true}')
        elif self.path == "/logo/token":
            self.send_response(302)
            self.send_header("Location", "/next")
            self.end_headers()
        else:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"data":{"id":"a"}}')

    do_POST = do_GET
    do_PATCH = do_GET


class ClientTest(unittest.TestCase):
    def setUp(self):
        server = HTTPServer(("127.0.0.1", 0), Handler)
        self.calls = server.calls = []
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        self.client = Prefetch("test", base_url=f"http://127.0.0.1:{server.server_port}/")

    def test_requests(self):
        self.client.brand(url="a&b", css=False)
        self.assertEqual(self.calls[0], ("GET", "/brand?url=a%26b&css=false", "test", b""))
        result = self.client.scrape(url="a", formats=["markdown"])
        self.assertEqual(json.loads(self.calls[1][3]), {"url": "a", "formats": ["markdown"]})
        self.client.update_monitor(result["data"]["id"], enabled=False)
        self.assertEqual(self.calls[2][:2], ("PATCH", "/monitor/a"))

    def test_errors(self):
        with self.assertRaises(PrefetchError) as caught:
            self.client.search(query="x")
        self.assertEqual(caught.exception.status, 429)
        self.assertTrue(caught.exception.body["retryable"])
        with self.assertRaises(PrefetchError):
            self.client.logo_token()
        self.assertEqual(len(self.calls), 2)
        with self.assertRaises(ValueError):
            self.client.crawl_status("..")
        with patch.dict("os.environ", {"PREFETCH_API_KEY": ""}):
            with self.assertRaises(ValueError):
                Prefetch()
