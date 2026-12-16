#!/usr/bin/env bash
# Keep the node alive across Android suspensions and start the PM2 ecosystem.
set -u

PHB_HOME="${PHB_HOME:-$HOME/.phb}"
ECOSYSTEM="$PHB_HOME/ai/pm2-ecosystem.config.js"

mkdir -p "$PHB_HOME/logs"

if command -v termux-wake-lock >/dev/null 2>&1; then
  termux-wake-lock && echo "[immortal] wake lock acquired"
else
  echo "[immortal] WARNING: termux-wake-lock missing (install Termux:API)"
fi

if ! command -v pm2 >/dev/null 2>&1; then
  if [ -x "$HOME/.npm-global/bin/pm2" ]; then
    export PATH="$HOME/.npm-global/bin:$PATH"
  fi
fi
if ! command -v pm2 >/dev/null 2>&1; then
  echo "[immortal] pm2 not found; run scripts/setup_phb.sh first"
  exit 1
fi

# Rotate logs so a long-lived node never fills internal storage.
pm2 install pm2-logrotate >/dev/null 2>&1 || true
pm2 set pm2-logrotate:max_size 5M >/dev/null 2>&1 || true
pm2 set pm2-logrotate:retain 3 >/dev/null 2>&1 || true

if pm2 describe phb-engine >/dev/null 2>&1; then
  pm2 restart "$ECOSYSTEM"
else
  pm2 start "$ECOSYSTEM"
fi
pm2 save >/dev/null 2>&1 || true

echo "[immortal] $(date +%Y-%m-%dT%H:%M:%S) ecosystem started" >> "$PHB_HOME/logs/immortality_activation.log"
pm2 status
