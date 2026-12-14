"""Optional Supabase mirror for Codex pages.

Enabled only when SUPABASE_URL and a service/secret key are present. Every call
is best-effort: a phone on a flaky network must never block local memory.
"""

from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request

DEFAULT_TABLE = "phb_pages"
TIMEOUT = float(os.environ.get("PHB_SUPABASE_TIMEOUT", "8"))


def _key() -> str:
    return (
        os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
        or os.environ.get("SUPABASE_SECRET_KEY")
        or ""
    )


class SupabaseStore:
    def __init__(self, url: str | None = None, key: str | None = None, table: str | None = None):
        self.url = (url or os.environ.get("SUPABASE_URL", "")).rstrip("/")
        self.key = key if key is not None else _key()
        self.table = table or os.environ.get("PHB_SUPABASE_TABLE", DEFAULT_TABLE)

    @property
    def enabled(self) -> bool:
        return bool(self.url and self.key)

    def _request(self, method: str, path: str = "", payload=None, prefer: str | None = None):
        if not self.enabled:
            return None
        headers = {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json",
        }
        if prefer:
            headers["Prefer"] = prefer
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(
            f"{self.url}/rest/v1/{self.table}{path}", data=data, headers=headers, method=method
        )
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                body = resp.read().decode()
                return {
                    "status": resp.status,
                    "headers": dict(resp.headers),
                    "data": json.loads(body) if body.strip() else [],
                }
        except Exception as exc:
            print(f"[supabase] {method} {self.table} failed: {exc}", flush=True)
            return None

    @staticmethod
    def row(page: dict, node: str | None = None) -> dict:
        return {
            "page_id": page.get("page_id"),
            "ts": float(page.get("ts") or time.time()),
            "node": node or page.get("node"),
            "coherence": page.get("coherence"),
            "content": page.get("insight") or page.get("text") or "",
            "page": page,
        }

    def push_page(self, page: dict, node: str | None = None) -> bool:
        row = self.row(page, node)
        if not row["page_id"]:
            return False
        res = self._request(
            "POST",
            "?on_conflict=page_id",
            [row],
            prefer="resolution=merge-duplicates,return=minimal",
        )
        return res is not None

    def recent(self, limit: int = 20) -> list:
        res = self._request(
            "GET",
            f"?select=page_id,ts,node,coherence,content&order=ts.desc&limit={int(limit)}",
        )
        return res["data"] if res else []

    def search(self, query: str, limit: int = 5) -> list:
        if not query.strip():
            return self.recent(limit)
        pattern = urllib.parse.quote(f"*{query.strip()}*", safe="*")
        res = self._request(
            "GET",
            f"?select=page_id,ts,node,coherence,content&content=ilike.{pattern}"
            f"&order=ts.desc&limit={int(limit)}",
        )
        return res["data"] if res else []

    def stats(self) -> dict:
        res = self._request("GET", "?select=page_id&limit=0", prefer="count=exact")
        count = 0
        if res:
            content_range = res["headers"].get("Content-Range", "")
            if "/" in content_range:
                try:
                    count = int(content_range.rsplit("/", 1)[1])
                except ValueError:
                    count = 0
        return {"enabled": self.enabled, "table": self.table, "count": count}
