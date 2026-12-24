#!/usr/bin/env bash
# Start the whole app on the dev library: uva serve (:8765), studio serve (:8766)
# and the UI (:5199). Ctrl+C stops what this script started.
#
#   ./dev.sh            real Studio episodes (video-production-studio/server/data/episodes)
#   ./dev.sh --scratch  a scratch episodes folder for saving tests
#
# A port that is already in use is left alone (its server keeps running).
# Logs: .dev-logs/{uva,studio,ui}.log
set -eo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
UVA="$ROOT/universal-video-analyzer"
VPS="$ROOT/video-production-studio"
LOGS="$ROOT/.dev-logs"
mkdir -p "$LOGS"

if [[ "${1:-}" == "--scratch" ]]; then
  export STUDIO_EPISODES_DIR="$VPS/server/data/episodes-scratch"
  mkdir -p "$STUDIO_EPISODES_DIR"
fi

# The dev library's variables are exported for every server, so the chat's
# `uva mcp` (started by studio serve through Codex) reads the same library.
source "$UVA/data/dev/env.sh"
database="$(uva status | grep Database)"
if [[ "$database" != *"data/dev/library.db"* ]]; then
  echo "Refusing to start: $database" >&2
  exit 1
fi
cd "$ROOT"

# The episode chat runs the Codex CLI; the ChatGPT app bundles one off PATH.
bundled_codex=/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex
if [[ -z "${STUDIO_CODEX_COMMAND:-}" ]] && ! command -v codex >/dev/null && [[ -x "$bundled_codex" ]]; then
  export STUDIO_CODEX_COMMAND="$bundled_codex"
fi

pids=()
cleanup() {
  for pid in ${pids[@]+"${pids[@]}"}; do kill "$pid" 2>/dev/null || true; done
  wait 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT TERM

busy() { lsof -iTCP:"$1" -sTCP:LISTEN -t >/dev/null 2>&1; }

start() {
  local name=$1 port=$2
  shift 2
  if busy "$port"; then
    echo "$name: port $port is in use, keeping the running server"
    return
  fi
  ("$@") >"$LOGS/$name.log" 2>&1 &
  pids+=($!)
  echo "$name: started on port $port (log: .dev-logs/$name.log)"
}

start uva 8765 bash -c 'cd "$0" && exec uva serve' "$UVA"
start studio 8766 bash -c 'cd "$0" && source activate.sh && exec studio serve' "$VPS/server"
start ui 5199 bash -c 'cd "$0" && . ~/.nvm/nvm.sh && nvm use >/dev/null && exec npx vite --port 5199 --strictPort' "$VPS"

echo "Library: ${database#*Database: }"
echo "Episodes: ${STUDIO_EPISODES_DIR:-$VPS/server/data/episodes}"
echo "Open http://localhost:5199 — Ctrl+C stops the servers started here."
if ((${#pids[@]})); then wait; fi
