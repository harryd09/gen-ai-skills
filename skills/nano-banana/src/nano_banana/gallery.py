"""Gallery management and self-correction feedback loop."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path

from rich.console import Console
from rich.table import Table

from .models import GalleryEntry, GenerationRecord
from .project import append_json, read_json, write_json

console = Console()


# ---------------------------------------------------------------------------
# Gallery CRUD
# ---------------------------------------------------------------------------


def add_gallery_entry(entry: GalleryEntry, base: Path | None = None) -> None:
    append_json(base, "gallery.json", entry.model_dump())


def get_gallery(base: Path | None = None) -> list[dict]:
    raw = read_json(base, "gallery.json")
    return raw if isinstance(raw, list) else []


def get_generations(base: Path | None = None) -> list[dict]:
    """Load generation records. Stored alongside gallery in gallery.json as combined entries."""
    # Generations are logged in costs.json with output_file, but detailed records
    # are embedded in gallery entries via generation_id cross-reference.
    # We read from a generations log if it exists.
    raw = read_json(base, "generations.json")
    return raw if isinstance(raw, list) else []


def log_generation(record: GenerationRecord, base: Path | None = None) -> None:
    append_json(base, "generations.json", record.model_dump())


def rate_generation(
    generation_id: str,
    rating: int,
    notes: str = "",
    tags: list[str] | None = None,
    base: Path | None = None,
) -> GalleryEntry:
    """Rate a generation and add to gallery."""
    entry = GalleryEntry(
        generation_id=generation_id,
        rating=rating,
        notes=notes,
        tags=tags or [],
    )
    add_gallery_entry(entry, base)
    return entry


# ---------------------------------------------------------------------------
# Gallery display
# ---------------------------------------------------------------------------


def show_gallery(
    base: Path | None = None,
    limit: int = 20,
    rating_min: int | None = None,
    rating_max: int | None = None,
    tags: list[str] | None = None,
    as_json: bool = False,
) -> list[dict]:
    """Show gallery entries with optional filters."""
    gallery = get_gallery(base)
    generations = {g["id"]: g for g in get_generations(base)}

    # Filter
    if rating_min is not None:
        gallery = [g for g in gallery if g.get("rating", 0) >= rating_min]
    if rating_max is not None:
        gallery = [g for g in gallery if g.get("rating", 5) <= rating_max]
    if tags:
        tag_set = {t.lower() for t in tags}
        gallery = [g for g in gallery if tag_set & {t.lower() for t in g.get("tags", [])}]

    gallery = gallery[-limit:]

    if as_json:
        # Enrich with generation data
        enriched = []
        for g in gallery:
            gen = generations.get(g.get("generation_id", ""), {})
            enriched.append({**g, "generation": gen})
        console.print(json.dumps(enriched, indent=2, default=str))
        return enriched

    if not gallery:
        console.print("[dim]No gallery entries found.[/dim]")
        return []

    table = Table(show_header=True, title="Gallery")
    table.add_column("Gen ID", style="dim")
    table.add_column("Rating")
    table.add_column("Tags")
    table.add_column("Notes")
    table.add_column("Prompt", max_width=40)

    for g in gallery:
        gen_id = g.get("generation_id", "?")[:8]
        rating_val = g.get("rating", "?")
        stars = "★" * int(rating_val) + "☆" * (5 - int(rating_val)) if isinstance(rating_val, int) else str(rating_val)
        gen = generations.get(g.get("generation_id", ""), {})
        prompt_text = gen.get("prompt_text", "")[:40]
        tag_str = ", ".join(g.get("tags", []))

        table.add_row(gen_id, stars, tag_str, g.get("notes", ""), prompt_text)

    console.print(table)
    return gallery


# ---------------------------------------------------------------------------
# Search similar past generations
# ---------------------------------------------------------------------------


def find_similar(
    query: str,
    base: Path | None = None,
    limit: int = 5,
) -> list[dict]:
    """Find past generations with similar prompts by keyword matching."""
    generations = get_generations(base)
    gallery = get_gallery(base)

    # Index gallery by generation_id
    gallery_by_gen = {}
    for g in gallery:
        gid = g.get("generation_id", "")
        if gid not in gallery_by_gen:
            gallery_by_gen[gid] = g

    keywords = query.lower().split()
    scored: list[tuple[float, dict]] = []

    for gen in generations:
        prompt_text = gen.get("prompt_text", "").lower()
        # Simple keyword overlap score
        matches = sum(1 for kw in keywords if kw in prompt_text)
        if matches > 0:
            score = matches / len(keywords)
            gallery_data = gallery_by_gen.get(gen.get("id", ""), {})
            scored.append((score, {**gen, "gallery": gallery_data, "match_score": score}))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [item for _, item in scored[:limit]]


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------


def export_gallery(
    base: Path | None = None,
    fmt: str = "json",
) -> str:
    """Export gallery data. Returns formatted string."""
    gallery = get_gallery(base)
    generations = {g["id"]: g for g in get_generations(base)}

    enriched = []
    for g in gallery:
        gen = generations.get(g.get("generation_id", ""), {})
        enriched.append({**g, "generation": gen})

    if fmt == "json":
        return json.dumps(enriched, indent=2, default=str)

    elif fmt == "csv":
        output = io.StringIO()
        if enriched:
            writer = csv.DictWriter(output, fieldnames=["generation_id", "rating", "notes", "tags", "prompt_text", "model", "image_path"])
            writer.writeheader()
            for e in enriched:
                gen = e.get("generation", {})
                writer.writerow({
                    "generation_id": e.get("generation_id", ""),
                    "rating": e.get("rating", ""),
                    "notes": e.get("notes", ""),
                    "tags": ", ".join(e.get("tags", [])),
                    "prompt_text": gen.get("prompt_text", ""),
                    "model": gen.get("model", ""),
                    "image_path": gen.get("image_path", ""),
                })
        return output.getvalue()

    elif fmt == "html":
        rows = ""
        for e in enriched:
            gen = e.get("generation", {})
            img = gen.get("image_path", "")
            rows += f"""<tr>
  <td>{"★" * e.get("rating", 0)}</td>
  <td>{gen.get("prompt_text", "")[:60]}</td>
  <td>{e.get("notes", "")}</td>
  <td><img src="{img}" width="100"></td>
</tr>
"""
        return f"""<html><body>
<h1>Nano Banana Gallery</h1>
<table border="1"><tr><th>Rating</th><th>Prompt</th><th>Notes</th><th>Image</th></tr>
{rows}</table></body></html>"""

    return json.dumps(enriched, indent=2, default=str)
