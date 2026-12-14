"""PHB vector memory: durable recall of Codex pages without PyTorch."""

from .store import MemoryStore
from .embed import embed

__all__ = ["MemoryStore", "embed"]
