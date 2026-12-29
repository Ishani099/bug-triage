"""Small HTTP clients for the endpoint and the Azure AI resource (standard library only)."""

import json
import time
import urllib.error
import urllib.request


class HttpError(Exception):
    def __init__(self, status, code):
        super().__init__(f"HTTP {status} {code}")
        self.status, self.code = status, code


def post(url, headers, body, *, timeout=20, attempts=3):
    """POST JSON with a timeout and a bounded retry on temporary failures."""
    request = urllib.request.Request(
        url, data=json.dumps(body).encode(),
        headers={**headers, "Content-Type": "application/json"})
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.loads(response.read())
        except urllib.error.HTTPError as error:
            if error.code in (429, 500, 502, 503, 504) and attempt < attempts:
                time.sleep(attempt * 2)
                continue
            try:
                code = str(json.loads(error.read())["error"].get("code", ""))
            except (ValueError, KeyError, TypeError, AttributeError):
                code = ""
            raise HttpError(error.code, code) from None
        except (urllib.error.URLError, TimeoutError):
            if attempt == attempts:
                raise
            time.sleep(attempt * 2)
