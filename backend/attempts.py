"""Bounded, in-memory consultation attempts for this single-process demo."""

from collections import OrderedDict
from dataclasses import dataclass, field
import secrets
from threading import Lock
import time

ATTEMPT_TTL = 60 * 60
MAX_ATTEMPTS = 128
MAX_TURNS = 80


@dataclass
class Attempt:
    case_id: str
    history: list
    expires: float
    lock: Lock = field(default_factory=Lock)
    examined: bool = False
    released: dict = field(default_factory=dict)
    assessment: tuple = None
    feedback: dict = None
    turns: dict = field(default_factory=dict)


class Attempts:
    def __init__(self):
        self.entries = OrderedDict()
        self.lock = Lock()

    def open(self, case, opening_id):
        token = secrets.token_urlsafe(24)
        now = time.monotonic()
        with self.lock:
            for key in list(self.entries):
                if self.entries[key].expires <= now:
                    del self.entries[key]
            if len(self.entries) >= MAX_ATTEMPTS:
                self.entries.popitem(last=False)
            self.entries[token] = Attempt(case["id"], [
                {"role": "owner", "text": case["openingStatement"], "messageId": opening_id, "delivery": "concerned"},
            ], now + ATTEMPT_TTL)
        return token

    def get(self, token):
        if not isinstance(token, str) or len(token) != 32:
            return None
        with self.lock:
            attempt = self.entries.get(token)
            now = time.monotonic()
            if attempt is None or attempt.expires <= now:
                self.entries.pop(token, None)
                return None
            self.entries.move_to_end(token)
            attempt.expires = now + ATTEMPT_TTL
            return attempt
