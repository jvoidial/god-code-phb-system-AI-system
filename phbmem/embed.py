"""Deterministic hashing embedder.

Turns text into an L2-normalised vector with no model download and no torch, so
recall works offline on a phone. Swap in a real embedding model later without
changing the store interface.
"""

from __future__ import annotations

import hashlib
import math
import re

_TOKEN = re.compile(r"[a-z0-9]+")


def embed(text: str, dim: int = 256) -> list[float]:
    vec = [0.0] * dim
    for token in _TOKEN.findall((text or "").lower()):
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        index = int.from_bytes(digest[:4], "little") % dim
        sign = 1.0 if digest[4] & 1 else -1.0
        vec[index] += sign
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]
