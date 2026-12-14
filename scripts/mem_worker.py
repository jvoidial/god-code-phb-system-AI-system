#!/usr/bin/env python3
"""Ingest newly generated Codex pages into vector memory.

Watches ~/.phb/state/latest_page.json and stores each new page once. Runs as its
own PM2 service so memory ingestion never blocks the engine or mesh.
"""

import json
import os
import signal
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from phbmem import MemoryStore, SupabaseStore

HOME = os.path.expanduser(os.environ.get("PHB_HOME", "~/.phb"))
PAGE = os.path.join(HOME, "state", "latest_page.json")
DB = os.environ.get("PHB_MEMORY", os.path.join(HOME, "state", "memory.db"))


def main():
    store = MemoryStore(DB)
    remote = SupabaseStore()
    interval = float(os.environ.get("PHB_MEMORY_INTERVAL", "5"))
    stop = {"flag": False}

    def _stop(*_):
        stop["flag"] = True

    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)

    last = None
    print(f"[memory] watching {PAGE}", flush=True)
    if remote.enabled:
        print(f"[memory] mirroring to Supabase table {remote.table}", flush=True)
    while not stop["flag"]:
        try:
            if os.path.exists(PAGE):
                with open(PAGE, "r", encoding="utf-8") as fh:
                    page = json.load(fh)
                pid = page.get("page_id")
                if pid and pid != last:
                    node = os.environ.get("PHB_LABEL")
                    store.add_page(page, node=node)
                    last = pid
                    print(f"[memory] stored {pid}", flush=True)
                    if remote.enabled and remote.push_page(page, node=node):
                        print(f"[memory] mirrored {pid}", flush=True)
        except Exception as exc:
            print(f"[memory] error: {exc}", flush=True)
        time.sleep(interval)


if __name__ == "__main__":
    main()
