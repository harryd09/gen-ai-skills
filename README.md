# gen-ai-skills

A collection of Claude Code skills for generative AI image and video creation.

## Skills

### nano-banana

Prompt crafting, management, and AI image generation using Google Gemini models via OpenRouter API. Features per-project galleries with self-correction through feedback on past generations. Ships with 11,000+ bundled reference prompts.

## Installation

### Install as a Global Claude Code Skill

Copy the skill directory to `~/.claude/skills/`:

```bash
cp -r skills/nano-banana ~/.claude/skills/nano-banana
```

This makes the skill available to Claude Code in all projects. Claude will automatically use it when you ask about image generation.

### Install the CLI Tool

The `nano-banana` CLI is needed for generation, gallery, and cost tracking:

```bash
cd skills/nano-banana
uv sync
uv tool install .
```

After this, `nano-banana` is available globally from any directory.

### Set Up API Key

Get an OpenRouter API key at [openrouter.ai](https://openrouter.ai/) and set it:

```bash
# Option 1: Environment variable
export OPENROUTER_API_KEY=sk-or-v1-...

# Option 2: Global config file
mkdir -p ~/.config/nano-banana
echo "OPENROUTER_API_KEY=sk-or-v1-..." > ~/.config/nano-banana/.env
```

### Verify

```bash
nano-banana --help
nano-banana prompt search "sunset landscape" --limit 3
```

## Updating

To update the skill after pulling new changes:

```bash
# Update the skill definition
cp -r skills/nano-banana ~/.claude/skills/nano-banana

# Update the CLI tool
cd skills/nano-banana && uv sync && uv tool install . --force
```

## License

MIT
