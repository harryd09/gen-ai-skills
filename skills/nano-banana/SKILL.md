---
name: nano-banana
description: |
  AI image generation skill with prompt crafting, 11,000+ reference prompt library, per-project gallery
  with self-correction feedback loop, and CLI generation via OpenRouter (Google Gemini models).
  Use when users want to: generate AI images, craft image generation prompts, search proven prompts,
  build prompts for Poe/ChatGPT/other platforms, generate images via CLI, or track and improve
  generation quality over time. Triggers: "generate an image", "create an image", "make a picture",
  "image prompt", "nano banana", "generate artwork", "create a sprite", "make an asset".
---

# Nano Banana

AI image generation skill. Craft prompts, search 11K+ references, generate via CLI, self-correct using gallery feedback.

## Setup

### CLI Tool Installation

```bash
cd {SKILL_DIR}
uv sync
uv tool install .
```

After installation, `nano-banana` is available globally.

### API Key

Get an OpenRouter key at https://openrouter.ai/ and set it:

```bash
export OPENROUTER_API_KEY=sk-or-v1-...
# or
mkdir -p ~/.config/nano-banana && echo "OPENROUTER_API_KEY=sk-or-v1-..." > ~/.config/nano-banana/.env
```

Resolution order: `--api-key` flag > `OPENROUTER_API_KEY` env > project `.env` > `~/.config/nano-banana/.env`

## Models

| Alias | OpenRouter Model | Use When |
|-------|-----------------|----------|
| `flash`/`nb2` (default) | `google/gemini-3.1-flash-image-preview` | Nano Banana 2 — fast, cheap (~$0.067/1K image) |
| `pro`/`nb-pro` | `google/gemini-3-pro-image-preview` | Nano Banana Pro — highest quality (~$0.134/1K image) |

Any OpenRouter model ID also works: `nano-banana generate "prompt" -m google/some-model-id`

## Prompt Patterns

Structure: `[Subject] + [Style] + [Lighting] + [Composition] + [Technical] + [Negative constraints]`

- **Subject**: Be specific ("30-year-old woman with short auburn hair" not "a woman"), include action/pose, environment
- **Style**: "professional photography", "digital illustration", "3D render", "oil painting style", "studio product photography"
- **Lighting**: "soft diffused", "golden hour", "dramatic rim lighting", "neon glow", "natural window light"
- **Composition**: "rule of thirds", "close-up portrait", "bird's eye view", "negative space on left for text"
- **Technical**: "shallow depth of field", "bokeh background", "muted earth tones", "sharp focus"
- **Negative**: "no text", "no watermarks", "clean composition, no distracting elements"

Example:
```
Professional studio photography of a sleek wireless earbud case, matte black finish,
on white marble, soft diffused lighting from above, shallow depth of field,
commercial product shot, clean minimal composition, no text, no watermarks
```

## Workflow

### Step 0: Check/Init Project

```bash
ls .nano-banana/config.json 2>/dev/null || nano-banana init
```

### Step 1: Understand User's Need

Gather: what image, what style, what purpose, what platform (CLI or manual copy-paste for Poe/ChatGPT). Ask if unclear.

### Step 2: Search or Craft Prompt

**Option A — Search bundled references** (11K+ prompts in `{SKILL_DIR}/references/`):

Read `{SKILL_DIR}/references/manifest.json` to see categories, then grep the matching category file:

```bash
grep -i "keyword" {SKILL_DIR}/references/category-name.json
```

**NEVER load full category files** — they are large (up to 17MB). Always grep.

Category matching (use manifest `title` as anchor):
- avatar/profile/headshot → `profile-avatar.json`
- social/instagram/twitter → `social-media-post.json`
- product/marketing/ad → `product-marketing.json`
- poster/flyer/banner → `poster-flyer.json`
- game/sprite/character → `game-asset.json`
- e-commerce/product photo → `ecommerce-main-image.json`
- comic/manga/storyboard → `comic-storyboard.json`
- infographic/diagram → `infographic-edu-visual.json`
- youtube/thumbnail → `youtube-thumbnail.json`
- app/UI/web → `app-web-design.json`
- no match → try `others.json` or multiple categories

Present up to 3 matching prompts. Each prompt has: `id`, `content` (the prompt text), `title`, `description`, `sourceMedia[]` (preview images).

Or use the CLI: `nano-banana prompt search "sunset landscape" --category social-media-post --limit 5`

**Option B — Craft from patterns** (when references don't match or user wants custom). Apply self-correction learnings from Step 6.

### Step 3: Present Prompt

**For manual use** (Poe/ChatGPT/other):
```
> [Full prompt text]

Recommended: Gemini 2.0 Flash, aspect ratio [based on use case]
```

**For CLI generation** — show the full command for user review:
```bash
nano-banana generate "[prompt]" -m flash -s 1K -a 16:9
```

### Step 4: Generate (CLI)

```bash
nano-banana generate "prompt" -m flash                    # standard
nano-banana generate "prompt" -m pro -s 2K -a 16:9 -o name  # with options
nano-banana generate "edit: white background" -r input.png   # reference image
nano-banana generate "prompt" --dry-run                      # preview only
```

Image saved to `nano-banana-images/` in the working directory (naming: `{model}-{prompt-slug}-{timestamp}.png`), logged to gallery and costs.

### Step 5: Review & Rate

Show the image, collect feedback:

```bash
nano-banana gallery rate <gen-id> --rating 4 --notes "Good composition, colors too warm" --tags "landscape,sunset"
```

Rating: 5=perfect, 4=good, 3=acceptable, 2=poor, 1=unusable.

### Step 6: Self-Correction Protocol

**CRITICAL: Before crafting or refining any prompt, ALWAYS check gallery first.**

```bash
# What worked for similar subjects
nano-banana gallery show --tags "relevant-tag" --rating-min 4 --json

# What failed
nano-banana gallery show --tags "relevant-tag" --rating-max 2 --json

# Similar past generations
nano-banana gallery similar "keywords from current request"
```

Apply: reuse style keywords from high-rated, avoid patterns from low-rated, check notes for specific failure reasons, switch models if quality was the issue.

## CLI Reference

```bash
# Project
nano-banana init [--project-dir PATH]
nano-banana config show | set KEY VALUE
nano-banana models                         # list supported models and aliases

# Generate
nano-banana generate "PROMPT" [-o name] [-s 512|1K|2K|4K] [-a 1:1|16:9|...] [-m flash|pro|ID] [-d dir] [-r ref.png] [--dry-run] [--save|--no-save]

# Prompts
nano-banana prompt add "TEXT" [--title T] [--tags "a,b"]
nano-banana prompt list [--category CAT]
nano-banana prompt search "QUERY" [--category C] [--limit N]
nano-banana prompt ingest PATH

# Gallery
nano-banana gallery show [--limit N] [--rating-min R] [--rating-max R] [--tags "a,b"] [--json]
nano-banana gallery rate GEN_ID --rating 1-5 [--notes "..."] [--tags "a,b"]
nano-banana gallery export [--format json|csv|html] [-o FILE]
nano-banana gallery similar "PROMPT_TEXT" [--limit N]

# Costs
nano-banana costs [--project]
```

## Per-Project Data

```
project/
├── nano-banana-images/                # generated images ({model}-{slug}-{timestamp}.png)
│   ├── nb2-cyberpunk-cityscape-20260319-091500.png
│   └── pro-portrait-golden-hour-20260319-092000.png
└── .nano-banana/
    ├── config.json        # default_model, default_size
    ├── prompts.json       # user prompt library
    ├── gallery.json       # ratings and feedback
    ├── generations.json   # generation history
    └── costs.json         # cost log
```
