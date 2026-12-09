"""Loopback-only gym API with resettable synthetic state."""

import argparse
from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import re

from routes import ROUTES
from store import ApiError, GymStore


FIXTURES = Path(__file__).with_name("fixtures.json")


def deliver_to_terminal(role, email, token):
    print(f"Local {role} reset for {email}: {token}", flush=True)


class GymServer(HTTPServer):
    def __init__(self, port, deliver_reset=deliver_to_terminal, *, quiet=False):
        fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
        self.store = GymStore(fixtures, deliver_reset)
        self.quiet = quiet
        super().__init__(("127.0.0.1", port), GymHandler)


@dataclass(frozen=True)
class Request:
    store: GymStore
    actor: str | None
    token: str | None
    data: dict


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


class GymHandler(BaseHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(5)
        super().setup()

    def log_request(self, code="-", size="-"):
        if not self.server.quiet:
            super().log_request(code, size)

    def do_GET(self):
        self.handle_api()

    def do_POST(self):
        self.handle_api()

    def do_HEAD(self):
        self.handle_api()

    do_PUT = do_PATCH = do_DELETE = do_OPTIONS = do_HEAD

    def send_error(self, code, message=None, explain=None):
        self.reply(code, {"error": HTTPStatus(code).name.lower()})

    def reply(self, status, data, allowed_method=None):
        payload = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(payload)))
        if allowed_method:
            self.send_header("Allow", allowed_method)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(payload)

    def handle_api(self):
        try:
            self.dispatch()
        except ApiError as error:
            self.reply(error.status, {"error": error.code})

    def dispatch(self):
        matches = []
        for route in ROUTES:
            match = route.pattern.fullmatch(self.path)
            if match:
                if matches and route.path != matches[0].path:
                    break
                matches.append(route)
                if self.command != route.method:
                    continue
                store = self.server.store
                actor, token = None, None
                if route.access != "public":
                    actor, token = store.authenticate(self.headers.get("Authorization", ""), route.access)
                body = self.read_body(route.body) if route.method == "POST" else {}
                context = Request(store, actor, token, body)
                self.reply(route.status, route.handler(context, **match.groupdict()))
                return
        if matches:
            self.reply(405, {"error": "method_not_allowed"}, ", ".join(route.method for route in matches))
            return
        raise ApiError(404, "route_not_found")

    def read_body(self, required):
        if self.headers.get_content_type() != "application/json":
            raise ApiError(415, "json_required")
        length = self.headers.get("Content-Length", "")
        if not re.fullmatch(r"[0-9]{1,10}", length):
            raise ApiError(400, "invalid_content_length")
        length = int(length)
        if length > 4096:
            raise ApiError(413, "body_too_large")
        try:
            data = json.loads(self.rfile.read(length), object_pairs_hook=unique_keys)
        except (UnicodeError, ValueError, RecursionError):
            raise ApiError(400, "invalid_json") from None
        if not isinstance(data, dict) or set(data) != set(required):
            raise ApiError(400, "invalid_body")
        for key, value in data.items():
            if key == "capacity":
                if type(value) is not int:
                    raise ApiError(400, "invalid_capacity")
            elif not isinstance(value, str) or (not value and key != "note"):
                raise ApiError(400, "invalid_body")
        return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    with GymServer(args.port) as server:
        print(f"Gym API at http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
