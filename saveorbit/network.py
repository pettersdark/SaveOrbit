"""TLS-verified downloads with redirect, size and cancellation checks."""
from __future__ import annotations

import json
from pathlib import Path
import ssl
from urllib.parse import urlparse
from urllib.request import Request, build_opener, HTTPSHandler, HTTPRedirectHandler


class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlparse(newurl).scheme != "https":
            raise ValueError("insecure_redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_https(url):
    if urlparse(url).scheme != "https":
        raise ValueError("https_required")
    opener = build_opener(HTTPSHandler(context=ssl.create_default_context()), SafeRedirect())
    return opener.open(Request(url, headers={"User-Agent": "SaveOrbit/0.1", "Accept": "application/vnd.github+json"}), timeout=30)


def download(url, target: Path, limit: int, cancel=None):
    total = 0
    try:
        with open_https(url) as response, target.open("wb") as stream:
            while block := response.read(256 * 1024):
                if cancel and cancel.is_set():
                    raise RuntimeError("cancelled")
                total += len(block)
                if total > limit:
                    raise ValueError("download_too_large")
                stream.write(block)
        return total
    except BaseException:
        target.unlink(missing_ok=True)
        raise


def get_json(url, limit=4 * 1024 * 1024):
    with open_https(url) as response:
        raw = response.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("response_too_large")
    return json.loads(raw)
