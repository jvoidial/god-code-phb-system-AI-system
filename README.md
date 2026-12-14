# god-code-phb-system-AI-system
God Code PHB System: a Termux-based automation framework integrating polyhydroxybutyrate scaffolding for immortality protocols, quantum portals, healing, and Al-driven command execution. Enables metaphysical and tech fusion with peer-to-peer communication.

## Install

```bash
pkg install python nodejs-lts openssh -y     # Termux
cd god-code-phb-system-AI-system
pip install -r requirements.txt      # no hard deps; sqlite-vec optional
npm install -g pm2                   # needed for the ecosystem file
```

## Mesh additions

### Symbolic protocol (`phb_symbolic`)
`phb_symbolic` carries the bounded vortex, geometry, boundary, and ritual
vocabulary shared with the other PHB repos. Ritual names map to deterministic
software actions. The layer does not claim physical, medical, magical, or
supernatural effects.

```bash
python3 -m phb_symbolic describe
python3 -m phb_symbolic vortex
python3 -m phb_symbolic classify "quantum healing"
```

See [docs/SYMBOLIC_PROTOCOL.md](docs/SYMBOLIC_PROTOCOL.md).

### Vector memory (`phbmem`)
`MemoryStore` keeps every Codex page in SQLite and recalls it by similarity.
It uses the `sqlite-vec` KNN extension when it loads and falls back to a pure
Python cosine scan, so recall works on a bare phone with no torch.

```bash
python3 scripts/mem_cli.py stats
python3 scripts/mem_cli.py add "CIRCLE SQUARE TRIANGLE GOLDEN"
python3 scripts/mem_cli.py search "golden proportion" 3
```

`scripts/mem_worker.py` runs as a service, watching `~/.phb/state/latest_page.json`
and storing each new page once.

### Supabase mirror (`phbmem/supabase.py`)
Every page can also be mirrored to Supabase so it survives the phone. The mirror
is optional and best-effort: if the network is down, local SQLite keeps working.

```bash
# once, in the Supabase SQL editor
psql "$SUPABASE_DB_URL" -f phbmem/supabase_schema.sql

export SUPABASE_URL="https://YOUR-PROJECT.supabase.co"
export SUPABASE_SERVICE_ROLE_KEY="..."
python3 scripts/mem_cli.py remote
python3 scripts/mem_cli.py remote-search "golden proportion" 5
```

See `config/supabase.env.example`. The publishable key is enough for read-only
dashboards; writes use the service role and never ship in the app.

### Orchestration (`pm2-ecosystem.config.js`)
Five services with auto-restart and log rotation: `phb-engine`, `phb-mesh`,
`phb-memory`, `phb-api`, `phb-tunnel`.

```bash
bash scripts/ImmortalStart.sh          # wake lock + pm2 start + log rotation
pm2 status
pm2 logs
```

## Tests

```bash
PYTHONPATH=. python3 -m unittest discover -s tests
```

## Security

- State, memory, and logs live under `~/.phb`; nothing sensitive is committed.
- Pages arriving from the mesh are signature-checked before storage.
- `scripts/mem_worker.py` only reads `latest_page.json`; it never executes page
  content.

