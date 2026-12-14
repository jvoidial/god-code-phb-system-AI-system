// PM2 ecosystem for the full PHB node. Five services, each auto-restarting.
const fs = require("fs");
const path = require("path");

const HOME = process.env.HOME || "/data/data/com.termux/files/home";
const PHB = process.env.PHB_HOME || path.join(HOME, ".phb");
const VENV_PY = path.join(PHB, "venv", "bin", "python");
const PY = process.env.PHB_PYTHON || (fs.existsSync(VENV_PY) ? VENV_PY : "python3");

const common = {
  interpreter: "none",
  autorestart: true,
  max_restarts: 100,
  restart_delay: 5000,
  kill_timeout: 5000,
  merge_logs: true,
};

module.exports = {
  apps: [
    {
      ...common,
      name: "phb-engine",
      script: PY,
      args: "-m engine.loop",
      cwd: path.join(PHB, "vortex"),
      env: { PHB_HOME: PHB, PHB_ENGINE_INTERVAL: "15" },
      max_memory_restart: "220M",
    },
    {
      ...common,
      name: "phb-mesh",
      script: PY,
      args: "-m phbnet",
      cwd: path.join(PHB, "vortex"),
      env: { PHB_HOME: PHB, PHB_MESH_PORT: "7070", PHB_MESH_HOST: "127.0.0.1" },
      max_memory_restart: "180M",
    },
    {
      ...common,
      name: "phb-memory",
      script: PY,
      args: "scripts/mem_worker.py",
      cwd: path.join(PHB, "ai"),
      env: { PHB_HOME: PHB },
      max_memory_restart: "160M",
    },
    {
      ...common,
      name: "phb-api",
      script: PY,
      args: "-m uvicorn main:app --host 127.0.0.1 --port 8000",
      cwd: path.join(PHB, "api", "phb-api"),
      env: {
        PHB_HOME: PHB,
        PYTHONPATH: [path.join(PHB, "api", "phb-api"), path.join(PHB, "sec")].join(":"),
        PHB_GEO_BLOCK: "1",
        PHB_GEO_BLOCK_COUNTRIES: "RU,IR",
        PHB_TRUST_PROXY: "1",
        PHB_TRUSTED_PROXIES: "127.0.0.1,::1",
      },
      max_memory_restart: "220M",
    },
    {
      ...common,
      name: "phb-tunnel",
      script: "bash",
      args: "start_tunnel.sh",
      cwd: path.join(PHB, "api"),
      env: { PHB_HOME: PHB, PHB_API_PORT: "8000" },
    },
  ],
};
