"""Local speech transport and short-lived capabilities for generated owner text."""
import json
import os
import secrets
import time
from collections import OrderedDict
from threading import Lock
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from backend.delivery import validate_delivery

MAX_AUDIO_BYTES = 10 * 1024 * 1024
_entries = OrderedDict()
_lock = Lock()


class SpeechError(Exception):
    def __init__(self, message, *, status=503, code="voice_unavailable"):
        super().__init__(message)
        self.status = status
        self.code = code


def remember_reply(case_id, text, delivery="concerned"):
    validate_delivery(delivery)
    token = secrets.token_urlsafe(24)
    with _lock:
        now = time.monotonic()
        for key in list(_entries):
            if _entries[key]["expires"] <= now:
                del _entries[key]
        while len(_entries) >= 128:
            _entries.popitem(last=False)
        _entries[token] = {"case": case_id, "text": text, "delivery": delivery, "expires": now + 900}
    return token


def local_request(path, body=None, content_type="application/json"):
    url = f"http://127.0.0.1:{int(os.environ.get('VETSIM_VOICE_PORT', '8002'))}{path}"
    try:
        request = Request(url, data=body, headers={"Content-Type": content_type})
        with urlopen(request, timeout=30) as response:
            return response.read()
    except HTTPError as error:
        try:
            message = json.loads(error.read(4096)).get("error", "Local voice request failed.")
        except (ValueError, AttributeError):
            message = "Local voice request failed. Try again."
        raise SpeechError(message if isinstance(message, str) else "Local voice request failed.",
                          status=error.code if error.code in {400, 413, 415, 422, 429} else 503) from error
    except (URLError, OSError) as error:
        raise SpeechError("Local voice service is unavailable or busy. Try again.") from error


def synthesize(case_id, token):
    with _lock:
        entry = _entries.get(token) if isinstance(token, str) else None
        if not entry or entry["case"] != case_id or entry["expires"] <= time.monotonic():
            raise SpeechError("This recording has expired.", status=410, code="audio_expired")
        text, delivery = entry["text"], entry["delivery"]
    # The voice service caches verified audio by exact text and delivery.
    return local_request("/synthesize", json.dumps({"text": text, "delivery": delivery}).encode())
