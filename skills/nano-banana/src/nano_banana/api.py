"""OpenRouter API client for image generation."""

from __future__ import annotations

import base64
import os
from pathlib import Path

import httpx

from .models import CostEntry, GenerationRecord, ImageSize, resolve_model
from .project import load_global_env

OPENROUTER_BASE = "https://openrouter.ai/api/v1"

# Cost rates per 1M tokens (approximate for Gemini via OpenRouter)
COST_RATES: dict[str, dict[str, float]] = {
    "google/gemini-2.0-flash-exp:free": {"input": 0.0, "output": 0.0},
    "google/gemini-2.5-pro-preview": {"input": 2.0, "output": 120.0},
}


def get_api_key(cli_key: str | None = None) -> str:
    """Resolve API key: CLI flag > env var > project .env > global config .env."""
    if cli_key:
        return cli_key

    env_key = os.environ.get("OPENROUTER_API_KEY")
    if env_key:
        return env_key

    # Check .env in cwd
    cwd_env = Path.cwd() / ".env"
    if cwd_env.exists():
        for line in cwd_env.read_text().splitlines():
            line = line.strip()
            if line.startswith("OPENROUTER_API_KEY="):
                return line.split("=", 1)[1].strip().strip("\"'")

    # Check global config
    global_env = load_global_env()
    if "OPENROUTER_API_KEY" in global_env:
        return global_env["OPENROUTER_API_KEY"]

    raise ValueError(
        "OPENROUTER_API_KEY not found. Set it via:\n"
        "  1. Environment: export OPENROUTER_API_KEY=sk-or-...\n"
        "  2. .env file in project directory\n"
        "  3. ~/.config/nano-banana/.env\n"
        "  4. CLI flag: --api-key sk-or-..."
    )


def _calculate_cost(model: str, prompt_tokens: int, output_tokens: int) -> float:
    rates = COST_RATES.get(model, {"input": 1.0, "output": 60.0})
    input_cost = (prompt_tokens / 1_000_000) * rates["input"]
    output_cost = (output_tokens / 1_000_000) * rates["output"]
    return input_cost + output_cost


def _load_image_base64(path: str) -> tuple[str, str]:
    """Load image file and return (base64_data, mime_type)."""
    p = Path(path)
    if not p.is_absolute():
        p = Path.cwd() / p
    if not p.exists():
        raise FileNotFoundError(f"Image not found: {p}")

    ext_map = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                ".gif": "image/gif", ".webp": "image/webp"}
    mime = ext_map.get(p.suffix.lower(), "image/png")
    data = base64.b64encode(p.read_bytes()).decode()
    return data, mime


def generate_image(
    prompt: str,
    *,
    model: str = "flash",
    size: str = "1K",
    aspect_ratio: str | None = None,
    output_path: str | None = None,
    output_dir: str = ".",
    reference_images: list[str] | None = None,
    api_key: str | None = None,
    dry_run: bool = False,
) -> tuple[GenerationRecord | None, CostEntry | None]:
    """Generate an image via OpenRouter. Returns (generation_record, cost_entry) or (None, None) for dry run."""

    resolved_model = resolve_model(model)
    key = get_api_key(api_key)

    # Build messages
    content: list[dict] = []

    # Add reference images
    for ref_path in (reference_images or []):
        b64_data, mime = _load_image_base64(ref_path)
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:{mime};base64,{b64_data}"},
        })

    # Build prompt text with generation instructions
    prompt_parts = [prompt]
    if size != "1K":
        prompt_parts.append(f"Generate at {size} resolution.")
    if aspect_ratio:
        prompt_parts.append(f"Use {aspect_ratio} aspect ratio.")

    content.append({"type": "text", "text": " ".join(prompt_parts)})

    request_body = {
        "model": resolved_model,
        "messages": [{"role": "user", "content": content}],
        "max_tokens": 4096,
    }

    if dry_run:
        return None, None

    # Make API call
    with httpx.Client(timeout=120.0) as client:
        resp = client.post(
            f"{OPENROUTER_BASE}/chat/completions",
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/gen-ai-skills/nano-banana",
                "X-Title": "nano-banana",
            },
            json=request_body,
        )
        resp.raise_for_status()
        data = resp.json()

    # Extract image from response
    choices = data.get("choices", [])
    if not choices:
        raise RuntimeError("No response from API")

    message = choices[0].get("message", {})
    msg_content = message.get("content", "")

    # Usage tracking
    usage = data.get("usage", {})
    prompt_tokens = usage.get("prompt_tokens", 0)
    output_tokens = usage.get("completion_tokens", 0)
    cost = _calculate_cost(resolved_model, prompt_tokens, output_tokens)

    # Determine output path
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if output_path:
        final_path = out_dir / output_path
    else:
        from datetime import datetime, timezone
        ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        final_path = out_dir / f"nano-gen-{ts}.png"

    # Handle response — check for inline image data or URL
    image_saved = False

    # Check for multimodal response with image parts
    if isinstance(msg_content, list):
        for part in msg_content:
            if isinstance(part, dict):
                if part.get("type") == "image_url":
                    url = part.get("image_url", {}).get("url", "")
                    if url.startswith("data:"):
                        # Base64 inline image
                        _, b64 = url.split(",", 1)
                        final_path.write_bytes(base64.b64decode(b64))
                        image_saved = True
                        break
                    elif url.startswith("http"):
                        # Download from URL
                        with httpx.Client(timeout=60.0) as dl:
                            img_resp = dl.get(url)
                            img_resp.raise_for_status()
                            final_path.write_bytes(img_resp.content)
                            image_saved = True
                            break

    # If content is a string, check for markdown image or base64
    if not image_saved and isinstance(msg_content, str):
        import re
        # Check for markdown image URL
        url_match = re.search(r'!\[.*?\]\((https?://[^\)]+)\)', msg_content)
        if url_match:
            with httpx.Client(timeout=60.0) as dl:
                img_resp = dl.get(url_match.group(1))
                img_resp.raise_for_status()
                final_path.write_bytes(img_resp.content)
                image_saved = True

    if not image_saved:
        # Save the text response for debugging
        final_path = final_path.with_suffix(".txt")
        final_path.write_text(
            msg_content if isinstance(msg_content, str) else str(msg_content)
        )

    record = GenerationRecord(
        prompt_text=prompt,
        image_path=str(final_path),
        model=resolved_model,
        size=size,
        aspect_ratio=aspect_ratio,
        cost=cost,
        prompt_tokens=prompt_tokens,
        output_tokens=output_tokens,
        reference_images=reference_images or [],
    )

    cost_entry = CostEntry(
        model=resolved_model,
        size=size,
        aspect=aspect_ratio,
        prompt_tokens=prompt_tokens,
        output_tokens=output_tokens,
        estimated_cost=cost,
        output_file=str(final_path),
    )

    return record, cost_entry
