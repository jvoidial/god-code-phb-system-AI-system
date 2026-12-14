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
      env: {
        PHB_HOME: PHB,
        PHB_ENGINE_INTERVAL: "15",
        PHB_LLM_BASE_URL: process.env.PHB_LLM_BASE_URL || "",
        PHB_LLM_API_KEY: process.env.PHB_LLM_API_KEY || "",
        PHB_REMOTE_MODEL: process.env.PHB_REMOTE_MODEL || "openai/gpt-oss-20b",
        PHB_REMOTE_MAX_TOKENS: process.env.PHB_REMOTE_MAX_TOKENS || "512",
        GROQ_API_KEY: process.env.GROQ_API_KEY || "",
        VOIDAI_WORKER_URL: process.env.VOIDAI_WORKER_URL || "",
        VOIDAI_WORKER_KEY: process.env.VOIDAI_WORKER_KEY || "",
      },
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
      env: {
        PHB_HOME: PHB,
        SUPABASE_URL: process.env.SUPABASE_URL || "",
        SUPABASE_SERVICE_ROLE_KEY: process.env.SUPABASE_SERVICE_ROLE_KEY || "",
        SUPABASE_SECRET_KEY: process.env.SUPABASE_SECRET_KEY || "",
        PHB_SUPABASE_TABLE: process.env.PHB_SUPABASE_TABLE || "phb_pages",
      },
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
        PHB_API_TOKEN: process.env.PHB_API_TOKEN || "",
        PHB_API_USER: process.env.PHB_API_USER || "",
        PHB_API_PASS: process.env.PHB_API_PASS || "",
      },
      max_memory_restart: "220M",
    },
    {
      ...common,
      name: "phb-tunnel",
      script: "bash",
      args: "start_tunnel.sh",
      cwd: path.join(PHB, "api"),
      env: {
        PHB_HOME: PHB,
        PHB_API_PORT: "8000",
        PHB_TUNNEL_PROVIDER: process.env.PHB_TUNNEL_PROVIDER || "cloudflare",
      },
      kill_timeout: 12000,
    },
  ],
};
