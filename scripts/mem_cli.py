#!/usr/bin/env python3
"""Command-line access to the Codex memory.

  python3 scripts/mem_cli.py stats
  python3 scripts/mem_cli.py add "CIRCLE SQUARE TRIANGLE"
  python3 scripts/mem_cli.py search "golden proportion" 5
  python3 scripts/mem_cli.py remote
  python3 scripts/mem_cli.py remote-search "golden proportion" 5
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from phbmem import MemoryStore, SupabaseStore


def main(argv):
    store = MemoryStore(os.environ.get("PHB_MEMORY", "~/.phb/state/memory.db"))
    remote = SupabaseStore()
    cmd = argv[1] if len(argv) > 1 else "stats"
    if cmd == "stats":
        print(json.dumps(store.stats(), indent=2))
    elif cmd == "remote":
        print(json.dumps(remote.stats(), indent=2))
    elif cmd == "remote-recent":
        print(json.dumps(remote.recent(int(argv[2]) if len(argv) > 2 else 10), indent=2))
    elif cmd == "remote-search" and len(argv) > 2:
        k = int(argv[3]) if len(argv) > 3 else 5
        print(json.dumps(remote.search(argv[2], k), indent=2))
    elif cmd == "add" and len(argv) > 2:
        print(store.add(" ".join(argv[2:])))
    elif cmd == "search" and len(argv) > 2:
        k = int(argv[3]) if len(argv) > 3 else 5
        print(json.dumps(store.search(argv[2], k), indent=2))
    elif cmd == "recent":
        print(json.dumps(store.recent(int(argv[2]) if len(argv) > 2 else 10), indent=2))
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
