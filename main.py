"""
API Rate Limiter - Rate limiting for APIs.
"""
import time, json
from collections import defaultdict
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Dict

class RateLimiter:
    def __init__(self, max_req: int = 10, window: int = 60):
        self.max_req, self.window = max_req, window
        self.clients: Dict[str, list] = defaultdict(list)

    def check(self, ip: str):
        now = time.time()
        self.clients[ip] = [t for t in self.clients[ip] if now - t < self.window]
        if len(self.clients[ip]) >= self.max_req:
            return False, int(self.clients[ip][0] + self.window - now)
        self.clients[ip].append(now)
        return True, 0

class Handler(BaseHTTPRequestHandler):
    limiter = RateLimiter()
    def do_GET(self):
        allowed, retry = self.limiter.check(self.client_address[0])
        if not allowed:
            self.send_response(429)
            self.send_header("Retry-After", str(retry))
            self.end_headers()
            self.wfile.write(json.dumps({"error":"rate limit exceeded"}).encode())
            return
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"status":"ok"}).encode())

HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
