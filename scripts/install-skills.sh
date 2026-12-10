#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-all}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_SRC="$REPO_ROOT/skills"

install_to() {
  local label="$1"
  local dest_root="$2"
  mkdir -p "$dest_root"
  local count=0
  for sd in "$SKILLS_SRC"/*/; do
    [ -d "$sd" ] || continue
    local sname
    sname="$(basename "$sd")"
    rm -rf "$dest_root/$sname"
    cp -R "$sd" "$dest_root/$sname"
    count=$((count + 1))
  done
  echo "[OK] Installed $count skills to $label: $dest_root"
}

if [[ "$TARGET" == "all" || "$TARGET" == "antigravity" ]]; then
  install_to "Antigravity" "$HOME/.gemini/config/skills"
fi
if [[ "$TARGET" == "all" || "$TARGET" == "claude" ]]; then
  install_to "Claude Code" "$HOME/.claude/skills"
fi
