"""Prompt ingestion, search, and management."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from rich.console import Console
from rich.table import Table

from .models import Prompt
from .project import append_json, read_json, write_json

console = Console()

# ---------------------------------------------------------------------------
# Skill / reference directory
# ---------------------------------------------------------------------------

def _find_references_dir() -> Path:
    """Find references directory — check multiple locations."""
    candidates = [
        # Development: relative to source in the repo
        Path(__file__).resolve().parent.parent.parent / "references",
        # Installed skill: ~/.claude/skills/nano-banana/references/
        Path.home() / ".claude" / "skills" / "nano-banana" / "references",
    ]
    for d in candidates:
        if d.is_dir() and (d / "manifest.json").exists():
            return d
    # Fallback to first candidate even if it doesn't exist yet
    return candidates[0]


REFERENCES_DIR = _find_references_dir()


def _manifest_path() -> Path:
    return REFERENCES_DIR / "manifest.json"


def load_manifest() -> dict:
    p = _manifest_path()
    if not p.exists():
        return {"totalPrompts": 0, "categories": []}
    return json.loads(p.read_text())


# ---------------------------------------------------------------------------
# Project prompt library
# ---------------------------------------------------------------------------


def add_prompt(prompt: Prompt, base: Path | None = None) -> None:
    append_json(base, "prompts.json", prompt.model_dump())


def list_prompts(base: Path | None = None, category: str | None = None) -> list[Prompt]:
    raw = read_json(base, "prompts.json")
    if not isinstance(raw, list):
        return []
    prompts = [Prompt(**p) for p in raw]
    if category:
        prompts = [p for p in prompts if category.lower() in [t.lower() for t in p.tags]]
    return prompts


def print_prompts(prompts: list[Prompt]) -> None:
    if not prompts:
        console.print("[dim]No prompts found.[/dim]")
        return

    table = Table(show_header=True)
    table.add_column("ID", style="dim")
    table.add_column("Title")
    table.add_column("Tags")
    table.add_column("Source", style="dim")

    for p in prompts:
        table.add_row(
            p.id[:8],
            p.title or p.content[:50] + "..." if len(p.content) > 50 else p.content,
            ", ".join(p.tags) if p.tags else "-",
            p.source,
        )

    console.print(table)


# ---------------------------------------------------------------------------
# Reference prompt search (grep-style, token-efficient)
# ---------------------------------------------------------------------------


def search_references(
    query: str,
    category: str | None = None,
    limit: int = 10,
) -> list[dict]:
    """Search reference prompts using grep. Never loads full files."""
    if not REFERENCES_DIR.exists():
        console.print("[yellow]Reference data not found in references/ directory.[/yellow]")
        return []

    manifest = load_manifest()
    categories = manifest.get("categories", [])

    # Determine which files to search
    files_to_search: list[Path] = []
    if category:
        for cat in categories:
            if category.lower() in cat["slug"].lower() or category.lower() in cat["title"].lower():
                files_to_search.append(REFERENCES_DIR / cat["file"])
    else:
        files_to_search = [REFERENCES_DIR / cat["file"] for cat in categories]

    files_to_search = [f for f in files_to_search if f.exists()]
    if not files_to_search:
        return []

    # Split query into keywords for flexible matching
    keywords = [w.strip() for w in query.lower().split() if w.strip()]
    if not keywords:
        return []

    # Use grep -E with OR pattern to find lines containing any keyword
    grep_pattern = "|".join(re.escape(kw) for kw in keywords)

    results: list[dict] = []
    seen_ids: set[str] = set()

    for fpath in files_to_search:
        try:
            # grep to find which lines match (token-efficient — don't load full file)
            proc = subprocess.run(
                ["grep", "-i", "-E", grep_pattern, str(fpath)],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if proc.returncode != 0:
                continue

            # Parse the full file only if grep found matches
            data = json.loads(fpath.read_text())

            for item in data:
                if not isinstance(item, dict):
                    continue
                item_text = json.dumps(item).lower()
                # Score by how many keywords match
                matches = sum(1 for kw in keywords if kw in item_text)
                if matches > 0:
                    item_id = str(item.get("id", ""))
                    if item_id not in seen_ids:
                        seen_ids.add(item_id)
                        item["_match_score"] = matches / len(keywords)
                        results.append(item)

        except (subprocess.TimeoutExpired, json.JSONDecodeError):
            continue

    # Sort by match score (best matches first), then truncate
    results.sort(key=lambda x: x.get("_match_score", 0), reverse=True)
    # Clean up internal field
    for r in results:
        r.pop("_match_score", None)

    return results[:limit]


def print_search_results(results: list[dict]) -> None:
    if not results:
        console.print("[dim]No matching prompts found.[/dim]")
        return

    for i, r in enumerate(results, 1):
        title = r.get("title", "Untitled")
        desc = r.get("description", "")
        content = r.get("content", "")
        prompt_id = r.get("id", "?")

        console.print(f"\n[cyan]{i}.[/cyan] [bold]{title}[/bold]  [dim](#{prompt_id})[/dim]")
        if desc:
            console.print(f"   {desc}")
        preview = content[:100] + "..." if len(content) > 100 else content
        console.print(f"   [dim]{preview}[/dim]")

        media = r.get("sourceMedia", [])
        if media:
            console.print(f"   [blue]Preview: {media[0]}[/blue]")


# ---------------------------------------------------------------------------
# Prompt ingestion
# ---------------------------------------------------------------------------


def ingest_prompts(path: Path, base: Path | None = None) -> int:
    """Ingest prompts from a file or directory. Returns count imported."""
    if not path.exists():
        raise FileNotFoundError(f"Path not found: {path}")

    imported = 0

    if path.is_dir():
        for f in sorted(path.iterdir()):
            if f.suffix in (".json", ".jsonl", ".txt"):
                imported += _ingest_file(f, base)
    else:
        imported = _ingest_file(path, base)

    return imported


def _ingest_file(path: Path, base: Path | None) -> int:
    """Ingest a single file. Auto-detects format."""
    content = path.read_text()
    imported = 0

    if path.suffix == ".jsonl":
        for line in content.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                prompt = _dict_to_prompt(data, source=f"import:{path.name}")
                add_prompt(prompt, base)
                imported += 1
            except (json.JSONDecodeError, ValueError):
                continue

    elif path.suffix == ".json":
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            return 0

        if isinstance(data, list):
            # Nano Banana Pro format or list of prompts
            for item in data:
                if isinstance(item, dict):
                    prompt = _dict_to_prompt(item, source=f"import:{path.name}")
                    add_prompt(prompt, base)
                    imported += 1
        elif isinstance(data, dict):
            prompt = _dict_to_prompt(data, source=f"import:{path.name}")
            add_prompt(prompt, base)
            imported += 1

    elif path.suffix == ".txt":
        # One prompt per file
        text = content.strip()
        if text:
            prompt = Prompt(
                content=text,
                title=path.stem,
                source=f"import:{path.name}",
            )
            add_prompt(prompt, base)
            imported += 1

    return imported


def _dict_to_prompt(data: dict, source: str = "imported") -> Prompt:
    """Convert a dict (potentially Nano Banana Pro format) to a Prompt."""
    return Prompt(
        id=str(data.get("id", "")),
        content=data.get("content", data.get("prompt", "")),
        title=data.get("title", ""),
        description=data.get("description", ""),
        tags=data.get("tags", []),
        source=source,
        source_media=data.get("sourceMedia", []),
        need_reference_images=data.get("needReferenceImages", False),
    )


