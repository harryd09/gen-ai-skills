# gen-ai-skills

A collection of Claude Code skills for generative AI image and video creation.

## Skills

### nano-banana

Prompt crafting, management, and AI image generation using Google Gemini models via OpenRouter API. Features per-project galleries with self-correction through feedback on past generations. Ships with 11,000+ bundled reference prompts.

### comfyui-helper

ComfyUI assistant for beginners. Helps navigate the ComfyUI web UI, download and place models in the correct folders, build video (LTX Video, WAN 2.1) and image (Flux, SDXL) generation workflows, analyze workflow JSON files, and summarize YouTube tutorials. Supports local Windows LAN and RunPod cloud environments.

## Installation

Install all skills and CLI tools with one command:

```bash
./install.sh
```

This copies each skill to `~/.claude/skills/` and installs any CLI tools via `uv tool install`. Safe to re-run — overwrites existing installations.

### API Key (nano-banana)

```bash
# Option 1: Environment variable
export OPENROUTER_API_KEY=sk-or-v1-...

# Option 2: Global config file
mkdir -p ~/.config/nano-banana
echo "OPENROUTER_API_KEY=sk-or-v1-..." > ~/.config/nano-banana/.env
```

Get a key at [openrouter.ai](https://openrouter.ai/).

### Verify

```bash
nano-banana --help
nano-banana prompt search "sunset landscape" --limit 3
```

## Updating

After pulling new changes, re-run the installer:

```bash
./install.sh
```

## License

MIT
