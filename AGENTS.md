# Gen AI Skills — Agent Instructions

This repository contains Claude Code skills for generative AI image/video creation.

## Repository Structure

- `skills/` — each subdirectory is a self-contained skill
- `shared/` — shared utilities across skills (future)
- Each skill has a `SKILL.md` (the skill definition), optional `references/`, `scripts/`, `assets/`

## Installation

Skills are installed by copying to `~/.claude/skills/`:
```bash
cp -r skills/nano-banana ~/.claude/skills/nano-banana
```

CLI tools are installed separately via `uv tool install`.

## Skills

### nano-banana

AI image generation skill using Google Gemini models via OpenRouter API.

**Two components:**
1. **Skill** (`SKILL.md` + `references/`) — installed to `~/.claude/skills/nano-banana/`, teaches Claude the workflows
2. **CLI tool** (`src/nano_banana/`) — installed via `uv tool install`, provides `nano-banana` command

Key modules:
- `cli.py` — Typer CLI entry point
- `api.py` — OpenRouter API client
- `models.py` — Pydantic data models
- `project.py` — Per-project `.nano-banana/` directory management
- `prompts.py` — Prompt library, reference search (grep-based), ingestion
- `gallery.py` — Gallery with ratings and self-correction feedback
- `costs.py` — Cost tracking

Reference prompts (11K+) are bundled in `references/` — fully standalone, no external downloads.

### comfyui-helper

ComfyUI assistant skill for navigating the ComfyUI web UI, downloading models, building workflows, and troubleshooting. Designed for beginners.

**One component:**
1. **Skill** (`SKILL.md` + `references/`) — installed to `~/.claude/skills/comfyui-helper/`, teaches Claude ComfyUI workflows and environment management

**No CLI tool** — uses Claude's built-in tools (Bash for SSH, WebFetch for URLs, Read for JSON analysis).

**Environments:**
- `local` — ComfyUI standalone installer on Windows machine, accessed via LAN/SMB from Mac
- `runpod` — RunPod cloud GPU server, accessed via SSH

**Reference files** (loaded on-demand, not all at once):
- `directory-structure.md` — ComfyUI folder layout, model paths, extra_model_paths.yaml
- `models-guide.md` — All supported models: downloads, placement, nodes, VRAM requirements
- `workflows/video-generation.md` — LTX Video 2.3 and WAN 2.1 workflows
- `workflows/image-generation.md` — Flux, SDXL, Qwen workflows and image editing
- `runpod-guide.md` — SSH setup, model installation, pod management
- `windows-lan-guide.md` — SMB shares, file access, Windows firewall
- `workflow-analysis.md` — Reading/fixing workflow JSON files
- `youtube-tutorials.md` — Summarizing ComfyUI tutorial videos
- `troubleshooting.md` — Common errors and fixes

**Supported models:** LTX Video 2.3, WAN 2.1, Flux.1 (Dev/Schnell/Fill/Kontext/Redux), SDXL, Qwen2-VL

## Conventions

- Model aliases (e.g., `flash`, `pro`) map to full OpenRouter model IDs in `models.py`
- Gallery feedback is the self-correction mechanism — always check past results before crafting new prompts
- All CLI commands print a helpful message when project init is required
- SKILL.md uses `{SKILL_DIR}` to reference bundled files relative to the skill's installed location
- Data storage is JSON files (git-friendly, Claude-readable)

## Change Propagation

When making any change to code or docs, always update ALL affected locations. Changes are never isolated to a single file. Check every item:

- `models.py` — model aliases, IDs, defaults
- `api.py` — cost rates, API logic
- `cli.py` — command definitions, help text
- `SKILL.md` — models table, CLI reference, workflow examples, cost info
- `AGENTS.md` — conventions, module descriptions
- `README.md` (top-level) — installation instructions, commands list

Examples of changes that touch multiple files:
- **New model added**: `models.py` (alias + ID) → `api.py` (cost rates) → `cli.py` (if help text mentions models) → `SKILL.md` (models table + CLI reference)
- **New CLI command**: `cli.py` (command def) → `SKILL.md` (CLI reference section + workflow if relevant)
- **Cost rates changed**: `api.py` (rates dict) → `SKILL.md` (models table cost estimates)
- **New feature/option**: source code → `SKILL.md` (CLI reference + workflow) → `README.md` (if user-facing)

## Development

- **Runtime:** Python 3.12 with uv
- **CLI framework:** Typer
- **HTTP client:** httpx
- **Data models:** Pydantic v2
- **Output formatting:** Rich
