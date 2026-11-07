"""Catch obvious TTS drift using local ASR; this is not a clinical fact checker."""
import re
from difflib import SequenceMatcher

_NUMBERS = dict(enumerate(("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty").split()))


def words(text):
    text = text.casefold().replace("’", "'")
    for contraction, expanded in {"i'm": "i am", "i'll": "i will", "i've": "i have", "it's": "it is", "she's": "she is", "he's": "he is", "we're": "we are", "that's": "that is"}.items():
        text = re.sub(r"\b" + re.escape(contraction) + r"\b", expanded, text)
    text = re.sub(r"\bcan't\b", "can not", text)
    text = re.sub(r"\bwon't\b", "will not", text)
    text = re.sub(r"n't\b", " not", text)
    tokens = re.findall(r"[a-z]+(?:'[a-z]+)?|\d+", text)
    return [_NUMBERS.get(int(token), token) if token.isdigit() else token for token in tokens]


def matches_spoken_text(expected, transcript):
    """Tolerate minor recognition/spelling differences, but reject drift and lost negation."""
    source, actual = words(expected), words(transcript)
    if not source or not actual:
        return False
    negation = {"no", "not", "never", "without"}
    if [word for word in source if word in negation] != [word for word in actual if word in negation]:
        return False
    return SequenceMatcher(None, source, actual, autojunk=False).ratio() >= 0.8
