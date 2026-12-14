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

