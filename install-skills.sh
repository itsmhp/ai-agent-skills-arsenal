#!/usr/bin/env bash
# AI Agent Skills Arsenal — macOS / Linux Installer
# Repository: https://github.com/itsmhp/ai-agent-skills-arsenal.git
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if command -v python3 >/dev/null 2>&1; then
  exec python3 "$SCRIPT_DIR/install-skills.py" "$@"
elif command -v python >/dev/null 2>&1; then
  exec python "$SCRIPT_DIR/install-skills.py" "$@"
fi

echo "Python not found — falling back to direct shell sync..."
SRC="$SCRIPT_DIR/.agents/skills"
TARGETS=(
  "$HOME/.agents/skills"
  "$HOME/.claude/skills"
  "$HOME/.codex/skills"
  "$HOME/.kiro/skills"
  "$HOME/.gemini/config/plugins/html-presentation-studio/skills"
)

mkdir -p "$HOME/.gemini/config/plugins/html-presentation-studio"
cat > "$HOME/.gemini/config/plugins/html-presentation-studio/plugin.json" <<'EOF'
{
  "name": "html-presentation-studio",
  "displayName": "AI Agent Skills Arsenal (HTML Presentation & UI Studio)",
  "version": "1.0.0",
  "description": "Cross-AI skills arsenal for interactive 1440x810 HTML presentations, live simulators, UI/UX design systems, and animated SVG diagrams."
}
EOF

for T in "${TARGETS[@]}"; do
  mkdir -p "$T"
  for SK in "$SRC"/*; do
    [ -f "$SK/SKILL.md" ] || continue
    NAME="$(basename "$SK")"
    rm -rf "$T/$NAME"
    cp -R "$SK" "$T/$NAME"
  done
  echo "  [OK] Synced -> $T"
done

if [ -d "$HOME/.kiro/crew/skills" ]; then
  for SK in "$SRC"/*; do
    [ -f "$SK/SKILL.md" ] || continue
    NAME="$(basename "$SK")"
    if [ ! -e "$HOME/.kiro/crew/skills/$NAME" ]; then
      cp -R "$SK" "$HOME/.kiro/crew/skills/$NAME"
    fi
  done
  echo "  [OK] Synced new skills -> $HOME/.kiro/crew/skills"
fi

if [ -d "$SCRIPT_DIR/.agents/agents" ]; then
  mkdir -p "$HOME/.agents/agents"
  cp -f "$SCRIPT_DIR/.agents/agents/"* "$HOME/.agents/agents/" 2>/dev/null || true
  echo "  [OK] Synced agents -> $HOME/.agents/agents"
fi

if [ -d "$SCRIPT_DIR/.kiro/agents" ]; then
  mkdir -p "$HOME/.kiro/agents"
  cp -f "$SCRIPT_DIR/.kiro/agents/"* "$HOME/.kiro/agents/" 2>/dev/null || true
  echo "  [OK] Synced agents -> $HOME/.kiro/agents"
fi

echo "Done!"
