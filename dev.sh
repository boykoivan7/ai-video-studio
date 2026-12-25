#!/usr/bin/env bash
# Start the whole app on the dev library: uva serve (:8765), studio serve (:8766)
# and the UI (:5199). Ctrl+C stops what this script started.
#
#   ./dev.sh            real Studio episodes (video-production-studio/server/data/episodes)
#   ./dev.sh --scratch  a scratch episodes folder for saving tests
#   ./dev.sh --restart  stop the servers already on these ports first
#
# A port that is already in use is left alone (its server keeps running),
# with a warning when that uva or studio server is older than its code.
# Logs: .dev-logs/{uva,studio,ui}.log
set -eo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
UVA="$ROOT/universal-video-analyzer"
VPS="$ROOT/video-production-studio"
LOGS="$ROOT/.dev-logs"
mkdir -p "$LOGS"

restart=false
for arg in "$@"; do
  case "$arg" in
    --scratch)
      export STUDIO_EPISODES_DIR="$VPS/server/data/episodes-scratch"
      mkdir -p "$STUDIO_EPISODES_DIR"
      ;;
    --restart) restart=true ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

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

# lsof fails when nothing listens; with pipefail that would end the script.
listener() { lsof -iTCP:"$1" -sTCP:LISTEN -t 2>/dev/null | head -1 || true; }

# Warns when the server on a port started before the last change to its code:
# it then lacks that change (iteration 070 found a studio server from before 068).
stale() {
  local name=$1 pid=$2 code=$3 started stamp
  started="$(LC_ALL=C ps -o lstart= -p "$pid" | xargs)" || return 0
  stamp="$(mktemp)"
  touch -t "$(LC_ALL=C date -j -f '%a %b %e %T %Y' "$started" +%Y%m%d%H%M.%S)" "$stamp"
  if [[ -n "$(find "$code" -name '*.py' -newer "$stamp" -print -quit)" ]]; then
    echo "$name: WARNING the running server (PID $pid) is older than its code; run ./dev.sh --restart" >&2
  fi
  rm -f "$stamp"
}

start() {
  local name=$1 port=$2 code=$3 pid
  shift 3
  pid="$(listener "$port")"
  if [[ -n "$pid" ]] && $restart; then
    echo "$name: stopping the server on port $port (PID $pid)"
    kill "$pid"
    while [[ -n "$(listener "$port")" ]]; do sleep 0.2; done
    pid=""
  fi
  if [[ -n "$pid" ]]; then
    echo "$name: port $port is in use, keeping the running server"
    [[ -n "$code" ]] && stale "$name" "$pid" "$code"
    return
  fi
  ("$@") >"$LOGS/$name.log" 2>&1 &
  pids+=($!)
  echo "$name: started on port $port (log: .dev-logs/$name.log)"
}

start uva 8765 "$UVA/src" bash -c 'cd "$0" && exec uva serve' "$UVA"
start studio 8766 "$VPS/server/src" bash -c 'cd "$0" && source activate.sh && exec studio serve' "$VPS/server"
start ui 5199 "" bash -c 'cd "$0" && . ~/.nvm/nvm.sh && nvm use >/dev/null && exec npx vite --port 5199 --strictPort' "$VPS"

echo "Library: ${database#*Database: }"
echo "Episodes: ${STUDIO_EPISODES_DIR:-$VPS/server/data/episodes}"
echo "Open http://localhost:5199 — Ctrl+C stops the servers started here."
if ((${#pids[@]})); then wait; fi
