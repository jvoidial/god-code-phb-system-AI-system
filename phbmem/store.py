"""SQLite vector memory.

Uses the sqlite-vec extension for KNN when it loads; otherwise falls back to a
pure-Python cosine scan over stored float32 blobs. Both paths return the same
shape, so callers never branch on capability.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import struct
import time

from .embed import embed


def _pack(vec: list[float]) -> bytes:
    return struct.pack(f"<{len(vec)}f", *vec)


def _unpack(blob: bytes) -> list[float]:
    return list(struct.unpack(f"<{len(blob) // 4}f", blob))


def _cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


class MemoryStore:
    def __init__(self, path: str = "~/.phb/state/memory.db", dim: int = 256):
        self.path = os.path.expanduser(path)
        self.dim = dim
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        self.conn = sqlite3.connect(self.path, check_same_thread=False)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.vec_enabled = self._load_vec()
        self._init_schema()

    def _load_vec(self) -> bool:
        try:
            import sqlite_vec

            self.conn.enable_load_extension(True)
            sqlite_vec.load(self.conn)
            return True
        except Exception:
            return False

    def _init_schema(self):
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS codex ("
            "rowid INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE, ts REAL, "
            "node TEXT, text TEXT, page_json TEXT, embedding BLOB)"
        )
        if self.vec_enabled:
            try:
                self.conn.execute(
                    f"CREATE VIRTUAL TABLE IF NOT EXISTS codex_vec USING vec0(embedding float[{self.dim}])"
                )
            except Exception:
                self.vec_enabled = False
        self.conn.commit()

    def add(self, text: str, page: dict | None = None, node: str | None = None,
            rec_id: str | None = None) -> str:
        page = page or {}
        rec_id = rec_id or page.get("page_id") or hashlib.sha256(
            (text + str(time.time())).encode()
        ).hexdigest()[:16]
        vector = embed(text, self.dim)
        blob = _pack(vector)

        self.conn.execute("DELETE FROM codex WHERE id = ?", (rec_id,))
        cur = self.conn.execute(
            "INSERT INTO codex (id, ts, node, text, page_json, embedding) VALUES (?,?,?,?,?,?)",
            (rec_id, time.time(), node or "", text, json.dumps(page), blob),
        )
        if self.vec_enabled:
            try:
                self.conn.execute("DELETE FROM codex_vec WHERE rowid = ?", (cur.lastrowid,))
                self.conn.execute(
                    "INSERT INTO codex_vec (rowid, embedding) VALUES (?,?)",
                    (cur.lastrowid, blob),
                )
            except Exception:
                self.vec_enabled = False
        self.conn.commit()
        return rec_id

    def add_page(self, page: dict, node: str | None = None) -> str:
        sequence = " ".join(page.get("sequence", []))
        text = " ".join(filter(None, [
            sequence,
            page.get("portal", ""),
            page.get("insight", ""),
            (page.get("veil") or {}).get("narrative", ""),
        ]))
        return self.add(text, page=page, node=node, rec_id=page.get("page_id"))

    def search(self, query: str, k: int = 5) -> list[dict]:
        k = max(1, int(k))
        qvec = embed(query, self.dim)
        if self.vec_enabled:
            try:
                hits = self.conn.execute(
                    "SELECT rowid, distance FROM codex_vec WHERE embedding MATCH ? ORDER BY distance LIMIT ?",
                    (_pack(qvec), k),
                ).fetchall()
                if hits:
                    results = []
                    for rowid, distance in hits:
                        row = self.conn.execute(
                            "SELECT id, ts, node, text, page_json FROM codex WHERE rowid = ?",
                            (rowid,),
                        ).fetchone()
                        if row:
                            results.append({
                                "id": row[0], "ts": row[1], "node": row[2],
                                "text": row[3], "page": json.loads(row[4] or "{}"),
                                "score": round(1.0 - float(distance), 6),
                            })
                    return results
            except Exception:
                self.vec_enabled = False

        rows = self.conn.execute(
            "SELECT id, ts, node, text, page_json, embedding FROM codex"
        ).fetchall()
        scored = []
        for rec_id, ts, node, text, page_json, blob in rows:
            score = _cosine(qvec, _unpack(blob))
            scored.append((score, {
                "id": rec_id, "ts": ts, "node": node, "text": text,
                "page": json.loads(page_json or "{}"), "score": round(score, 6),
            }))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [item[1] for item in scored[:k]]

    def recent(self, n: int = 10) -> list[dict]:
        rows = self.conn.execute(
            "SELECT id, ts, node, text, page_json FROM codex ORDER BY ts DESC LIMIT ?", (n,)
        ).fetchall()
        return [{
            "id": r[0], "ts": r[1], "node": r[2], "text": r[3],
            "page": json.loads(r[4] or "{}"),
        } for r in rows]

    def stats(self) -> dict:
        count = self.conn.execute("SELECT COUNT(*) FROM codex").fetchone()[0]
        return {"count": count, "dim": self.dim, "sqlite_vec": self.vec_enabled, "path": self.path}
