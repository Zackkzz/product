"""Bounded in-memory cache of verified speech for one loaded voice model."""
from collections import OrderedDict


class AudioCache:
    # Access is serialized by the voice service's inference semaphore.
    def __init__(self, max_bytes=64 * 1024 * 1024, max_entries=128):
        self.max_bytes = max_bytes
        self.max_entries = max_entries
        self.entries = OrderedDict()
        self.size = 0

    def get(self, text, delivery):
        key = (text, delivery)
        audio = self.entries.get(key)
        if audio is not None:
            self.entries.move_to_end(key)
        return audio

    def put(self, text, delivery, audio):
        if len(audio) > self.max_bytes or self.max_entries <= 0:
            return
        key = (text, delivery)
        previous = self.entries.pop(key, None)
        if previous is not None:
            self.size -= len(previous)
        while self.entries and (self.size + len(audio) > self.max_bytes or len(self.entries) >= self.max_entries):
            _, evicted = self.entries.popitem(last=False)
            self.size -= len(evicted)
        self.entries[key] = audio
        self.size += len(audio)
