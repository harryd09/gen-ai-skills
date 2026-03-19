#!/usr/bin/env bash
# Install gen-ai-skills into ~/.claude/skills/ (global) or .claude/skills/ (local).
# Overwrites existing installations. Safe to re-run.
#
# Usage:
#   ./install.sh                    # global install → ~/.claude/skills/
#   ./install.sh --local            # local install  → <cwd>/.claude/skills/ + update CLAUDE.md
#   ./install.sh --local --dir PATH # local install into a specific project directory

set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILLS_SRC="$REPO_DIR/skills"

# Parse flags
LOCAL=0
PROJECT_DIR="$(pwd)"

while [[ $# -gt 0 ]]; do
    case "$1" in
        --local)   LOCAL=1; shift ;;
        --dir)     PROJECT_DIR="$(cd "$2" && pwd)"; shift 2 ;;
        *)         echo "Unknown option: $1"; echo "Usage: $0 [--local] [--dir PATH]"; exit 1 ;;
    esac
done

if [ ! -d "$SKILLS_SRC" ]; then
    echo "Error: skills/ directory not found in $REPO_DIR"
    exit 1
fi

if [ "$LOCAL" -eq 1 ]; then
    SKILLS_DST="$PROJECT_DIR/.claude/skills"
    CLAUDE_MD="$PROJECT_DIR/CLAUDE.md"
    echo "Local install → $SKILLS_DST"
else
    SKILLS_DST="$HOME/.claude/skills"
    echo "Global install → $SKILLS_DST"
fi

mkdir -p "$SKILLS_DST"

installed=0
installed_names=()

for skill_dir in "$SKILLS_SRC"/*/; do
    [ -f "$skill_dir/SKILL.md" ] || continue

    skill_name="$(basename "$skill_dir")"
    dest="$SKILLS_DST/$skill_name"

    if [ -d "$dest" ]; then
        echo "  overwriting: $skill_name (existing installation found at $dest)"
        rm -rf "$dest"
    else
        echo "  installing: $skill_name (new)"
    fi

    # Copy skill files (SKILL.md + references/scripts/assets, skip Python build artifacts)
    rsync -a \
        --exclude='.venv/' \
        --exclude='__pycache__/' \
        --exclude='*.egg-info/' \
        --exclude='.env' \
        --exclude='uv.lock' \
        --exclude='dist/' \
        --exclude='build/' \
        "$skill_dir" "$dest/"

    echo "  -> $dest"

    # Install CLI tool if pyproject.toml exists (always global via uv tool)
    if [ -f "$skill_dir/pyproject.toml" ]; then
        echo "  installing CLI tool for $skill_name..."
        (cd "$skill_dir" && uv sync --quiet && uv tool install . --force --reinstall)
        echo "  CLI tool ready"
    fi

    installed=$((installed + 1))
    installed_names+=("$skill_name")
done

if [ "$installed" -eq 0 ]; then
    echo "No skills found in $SKILLS_SRC"
    exit 1
fi

# For local installs: update CLAUDE.md with @imports for each installed skill
if [ "$LOCAL" -eq 1 ]; then
    echo ""
    echo "Updating $CLAUDE_MD..."

    for skill_name in "${installed_names[@]}"; do
        import_line="@.claude/skills/$skill_name/SKILL.md"

        if [ -f "$CLAUDE_MD" ] && grep -qF "$import_line" "$CLAUDE_MD"; then
            echo "  already present: $import_line"
        else
            echo "$import_line" >> "$CLAUDE_MD"
            echo "  added: $import_line"
        fi
    done
fi

echo ""
echo "Done. Installed $installed skill(s)."
