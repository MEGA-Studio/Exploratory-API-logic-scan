"""Send a single HTTP request from an application-owned loopback test."""

from dataclasses import dataclass, field
from http.client import HTTPConnection, HTTPMessage
import json
from urllib.parse import urlsplit


METHODS = frozenset({"GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"})
MAX_RESPONSE_BYTES = 1024 * 1024
NO_BODY = object()


@dataclass(frozen=True)
class Response:
    status: int
    headers: HTTPMessage = field(repr=False)
    body: bytes = field(repr=False)

    def json(self):
        return json.loads(self.body) if self.body else None


def request(origin, method, path, *, token=None, json_body=NO_BODY):
    """Return the response as received, including any error or redirect status."""
    if not isinstance(origin, str) or any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in origin):
        raise ValueError("expected a loopback HTTP origin")
    url = urlsplit(origin)
    if (
        url.scheme != "http" or url.hostname not in {"localhost", "127.0.0.1", "::1"}
        or url.username is not None or url.password is not None
        or url.path not in {"", "/"} or "?" in origin or "#" in origin
        or "\\" in origin or url.netloc.endswith(":")
    ):
        raise ValueError("expected a loopback HTTP origin")
    authority = "[::1]" if url.hostname == "::1" else url.hostname
    if url.port is not None:
        authority = f"{authority}:{url.port}"
    if url.netloc.lower() != authority:
        raise ValueError("expected a loopback HTTP origin")
    port = url.port if url.port is not None else 80
    if port < 1:
        raise ValueError("expected a valid HTTP port")
    if method not in METHODS:
        raise ValueError("unsupported HTTP method")
    if (
        not isinstance(path, str) or not path.startswith("/") or path.startswith("//")
        or "#" in path or "\\" in path or any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in path)
    ):
        raise ValueError("expected an origin-relative request path")

    headers = {"Accept": "application/json"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    body = None
    if json_body is not NO_BODY:
        headers["Content-Type"] = "application/json"
        body = json.dumps(json_body, allow_nan=False).encode("utf-8")

    host = "127.0.0.1" if url.hostname == "localhost" else url.hostname
    connection = HTTPConnection(host, port, timeout=5)
    try:
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        data = response.read(MAX_RESPONSE_BYTES + 1)
        if len(data) > MAX_RESPONSE_BYTES:
            raise ValueError("HTTP response exceeds the 1 MiB limit")
        return Response(response.status, response.headers, data)
    finally:
        connection.close()
