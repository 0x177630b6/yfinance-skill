#!/usr/bin/env bash
set -euo pipefail

# ──────────────────────────────────────────────────────────────────────
# yfinance-skill installer
# Creates a venv, installs yfinance, and links the skill into
# Claude Code and/or OpenClaw.
# ──────────────────────────────────────────────────────────────────────

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$REPO_DIR/.venv"
SKILL_NAME="yfinance"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

info()  { echo -e "${BLUE}[INFO]${NC} $*"; }
ok()    { echo -e "${GREEN}[OK]${NC}   $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $*"; }
err()   { echo -e "${RED}[ERR]${NC}  $*"; }

# ── Check Python ──────────────────────────────────────────────────────
PYTHON=""
for candidate in python3 python; do
    if command -v "$candidate" &>/dev/null; then
        version=$("$candidate" --version 2>&1 | grep -oP '\d+\.\d+')
        major=$(echo "$version" | cut -d. -f1)
        minor=$(echo "$version" | cut -d. -f2)
        if [ "$major" -ge 3 ] && [ "$minor" -ge 9 ]; then
            PYTHON="$candidate"
            break
        fi
    fi
done

if [ -z "$PYTHON" ]; then
    err "Python 3.9+ is required but not found."
    err "Install Python: https://www.python.org/downloads/"
    exit 1
fi
info "Using $PYTHON ($($PYTHON --version 2>&1))"

# ── Create venv & install yfinance ────────────────────────────────────
if [ ! -d "$VENV_DIR" ]; then
    info "Creating virtual environment at $VENV_DIR ..."
    "$PYTHON" -m venv "$VENV_DIR"
    ok "Virtual environment created"
else
    info "Virtual environment already exists at $VENV_DIR"
fi

info "Installing yfinance and dependencies ..."
"$VENV_DIR/bin/pip" install --quiet --upgrade pip
"$VENV_DIR/bin/pip" install --quiet "yfinance[nospam,repair]"
ok "yfinance installed ($("$VENV_DIR/bin/pip" show yfinance 2>/dev/null | grep Version | cut -d' ' -f2))"

# ── Generate SKILL.md with correct paths ──────────────────────────────
VENV_PYTHON="$VENV_DIR/bin/python"
SCRIPT_PATH="$REPO_DIR/scripts/yf.py"

info "Generating SKILL.md with local paths ..."
sed \
    -e "s|__VENV_PYTHON__|${VENV_PYTHON}|g" \
    -e "s|__SCRIPT_PATH__|${SCRIPT_PATH}|g" \
    "$REPO_DIR/SKILL.md.template" > "$REPO_DIR/SKILL.md"
ok "SKILL.md generated"

# ── Detect platforms & install ────────────────────────────────────────
installed=0

# Claude Code
CLAUDE_SKILLS_DIR="$HOME/.claude/skills"
if [ -d "$HOME/.claude" ] || command -v claude &>/dev/null; then
    info "Claude Code detected"
    mkdir -p "$CLAUDE_SKILLS_DIR/$SKILL_NAME"
    # Symlink the entire skill directory
    if [ -L "$CLAUDE_SKILLS_DIR/$SKILL_NAME" ]; then
        rm "$CLAUDE_SKILLS_DIR/$SKILL_NAME"
    elif [ -d "$CLAUDE_SKILLS_DIR/$SKILL_NAME" ]; then
        rm -rf "$CLAUDE_SKILLS_DIR/$SKILL_NAME"
    fi
    ln -s "$REPO_DIR" "$CLAUDE_SKILLS_DIR/$SKILL_NAME"
    ok "Linked to Claude Code: $CLAUDE_SKILLS_DIR/$SKILL_NAME"
    installed=1
fi

# OpenClaw
OPENCLAW_SKILLS_DIR="$HOME/.openclaw/skills"
if [ -d "$HOME/.openclaw" ]; then
    info "OpenClaw detected"
    mkdir -p "$OPENCLAW_SKILLS_DIR"
    if [ -L "$OPENCLAW_SKILLS_DIR/$SKILL_NAME" ]; then
        rm "$OPENCLAW_SKILLS_DIR/$SKILL_NAME"
    elif [ -d "$OPENCLAW_SKILLS_DIR/$SKILL_NAME" ]; then
        rm -rf "$OPENCLAW_SKILLS_DIR/$SKILL_NAME"
    fi
    ln -s "$REPO_DIR" "$OPENCLAW_SKILLS_DIR/$SKILL_NAME"
    ok "Linked to OpenClaw: $OPENCLAW_SKILLS_DIR/$SKILL_NAME"
    installed=1
fi

if [ "$installed" -eq 0 ]; then
    warn "Neither Claude Code nor OpenClaw detected."
    warn "You can manually symlink this directory:"
    warn "  Claude Code: ln -s $REPO_DIR ~/.claude/skills/$SKILL_NAME"
    warn "  OpenClaw:    ln -s $REPO_DIR ~/.openclaw/skills/$SKILL_NAME"
fi

# ── Verify ────────────────────────────────────────────────────────────
info "Running quick verification ..."
if "$VENV_PYTHON" "$SCRIPT_PATH" price AAPL &>/dev/null; then
    ok "Verification passed — yf.py is working"
else
    warn "Verification failed — check your network connection and try again"
fi

# ── Done ──────────────────────────────────────────────────────────────
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}  yfinance-skill installed successfully!${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "  Usage in Claude Code:  /yfinance price AAPL"
echo "  Usage in OpenClaw:     /yfinance macro"
echo ""
echo "  Or just ask naturally:"
echo "    \"What's the price of Tesla?\""
echo "    \"Give me a macro report\""
echo "    \"Show me today's biggest gainers\""
echo ""
