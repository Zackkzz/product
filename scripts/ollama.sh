#!/usr/bin/env bash
# Start a local model for standalone Ollama experiments.
set -euo pipefail

if ! command -v ollama >/dev/null 2>&1; then
  echo "Ollama is required. Install it from https://ollama.com/download." >&2
  exit 1
fi

# Keep the experimental service on loopback.
export OLLAMA_HOST=127.0.0.1:11434
model="${OLLAMA_MODEL:-qwen3.5:9b}"
server_pid=""

if (( $# != 0 )); then
  echo "Usage: $0" >&2
  exit 2
fi

cleanup() {
  if [[ -n "$server_pid" ]]; then
    kill "$server_pid" 2>/dev/null || true
    wait "$server_pid" 2>/dev/null || true
  fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

if ! ollama list >/dev/null 2>&1; then
  echo "Starting Ollama at $OLLAMA_HOST..."
  ollama serve &
  server_pid=$!
  ready=false
  for ((attempt = 0; attempt < 60; attempt++)); do
    if ! kill -0 "$server_pid" 2>/dev/null; then
      echo "Ollama exited before becoming ready." >&2
      exit 1
    fi
    if ollama list >/dev/null 2>&1; then
      ready=true
      break
    fi
    sleep 1
  done
  if [[ "$ready" != true ]]; then
    echo "Ollama did not become ready within 60 seconds." >&2
    exit 1
  fi
else
  echo "Using the existing Ollama server at $OLLAMA_HOST."
fi

if ! ollama show "$model" >/dev/null 2>&1; then
  echo "Downloading $model..."
  ollama pull "$model"
fi

echo "Loading $model..."
ollama run "$model" "" --keepalive 30m </dev/null
echo "Ready: $model is available for standalone Ollama experiments at http://$OLLAMA_HOST."
echo "VetTutor consultations use the configured course LiteLLM gateway."

if [[ -n "$server_pid" ]]; then
  echo "Press Ctrl+C to stop this Ollama server."
  wait "$server_pid"
fi
