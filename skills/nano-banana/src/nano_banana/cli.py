"""Typer CLI entry point for nano-banana."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Optional

import typer
from rich.console import Console

app = typer.Typer(
    name="nano-banana",
    help="AI image generation CLI — prompt crafting, management, and generation via OpenRouter.",
    no_args_is_help=True,
)
prompt_app = typer.Typer(name="prompt", help="Prompt management commands.")
gallery_app = typer.Typer(name="gallery", help="Gallery and feedback commands.")
config_app = typer.Typer(name="config", help="Configuration management.")

app.add_typer(prompt_app, name="prompt")
app.add_typer(gallery_app, name="gallery")
app.add_typer(config_app, name="config")

console = Console()


# ===========================================================================
# models
# ===========================================================================


@app.command()
def models() -> None:
    """List supported models and aliases."""
    from rich.table import Table

    from .models import DEFAULT_MODEL_ALIAS, MODEL_ALIASES

    table = Table(show_header=True, title="Supported Models")
    table.add_column("Alias")
    table.add_column("OpenRouter Model ID")
    table.add_column("")

    seen: set[str] = set()
    for alias, model_id in MODEL_ALIASES.items():
        default = " (default)" if alias == DEFAULT_MODEL_ALIAS else ""
        # Group aliases that point to the same model
        if model_id in seen:
            table.add_row(alias, "[dim]↑ same[/dim]", "")
        else:
            seen.add(model_id)
            table.add_row(alias, model_id, default)

    console.print(table)
    console.print("\n[dim]Any OpenRouter model ID also works: nano-banana generate \"prompt\" -m google/some-model-id[/dim]")


# ===========================================================================
# init
# ===========================================================================


@app.command()
def init(
    project_dir: Annotated[
        Optional[Path], typer.Option("--project-dir", "-p", help="Project directory (default: cwd)")
    ] = None,
) -> None:
    """Initialize .nano-banana/ in a project directory."""
    from .project import init_project, project_dir as get_proj_dir

    d = init_project(project_dir)
    console.print(f"[green]Initialized[/green] {d}")
    console.print("  config.json   — project settings")
    console.print("  prompts.json  — prompt library")
    console.print("  gallery.json  — generation ratings")
    console.print("  costs.json    — cost tracking")
    console.print()
    console.print("[dim]Images will be saved to nano-banana-images/ in your working directory.[/dim]")


# ===========================================================================
# generate
# ===========================================================================


@app.command()
def generate(
    prompt_text: Annotated[str, typer.Argument(help="Image generation prompt")],
    output: Annotated[Optional[str], typer.Option("-o", "--output", help="Output filename")] = None,
    size: Annotated[str, typer.Option("-s", "--size", help="Image size: 512, 1K, 2K, 4K")] = "1K",
    aspect: Annotated[Optional[str], typer.Option("-a", "--aspect", help="Aspect ratio: 1:1, 16:9, etc.")] = None,
    model: Annotated[str, typer.Option("-m", "--model", help="Model: flash, pro, or full model ID")] = "flash",
    dir: Annotated[str, typer.Option("-d", "--dir", help="Output directory")] = ".",
    ref: Annotated[Optional[list[str]], typer.Option("-r", "--ref", help="Reference image(s)")] = None,
    api_key: Annotated[Optional[str], typer.Option("--api-key", help="OpenRouter API key")] = None,
    save: Annotated[bool, typer.Option("--save/--no-save", help="Save to project gallery")] = True,
    dry_run: Annotated[bool, typer.Option("--dry-run", help="Show request without sending")] = False,
) -> None:
    """Generate an image via OpenRouter API."""
    from .api import generate_image, get_api_key
    from .costs import log_cost
    from .gallery import log_generation
    from .models import resolve_model
    from .project import is_initialized, project_dir as get_proj_dir

    resolved = resolve_model(model)
    console.print(f"[cyan]nano-banana[/cyan] Generating image...")
    console.print(f"[dim]Model: {resolved}[/dim]")
    console.print(f"[dim]Prompt: {prompt_text}[/dim]")
    console.print(f"[dim]Size: {size}{f' | Aspect: {aspect}' if aspect else ''}[/dim]")

    if ref:
        console.print(f"[dim]References: {', '.join(ref)}[/dim]")

    if dry_run:
        console.print("\n[yellow]--dry-run[/yellow] Would send request to OpenRouter:")
        console.print(f"  Model: {resolved}")
        console.print(f"  Prompt: {prompt_text}")
        console.print(f"  Size: {size}")
        if aspect:
            console.print(f"  Aspect: {aspect}")
        if ref:
            console.print(f"  References: {ref}")

        try:
            key = get_api_key(api_key)
            console.print(f"  API Key: {key[:12]}...")
        except ValueError as e:
            console.print(f"  [red]API Key: NOT FOUND[/red]")

        return

    # Determine output dir — use nano-banana-images/ in working directory by default
    base = Path.cwd() if is_initialized() else None
    out_dir = dir
    if dir == ".":
        out_dir = str(Path.cwd() / "nano-banana-images")

    try:
        record, cost_entry = generate_image(
            prompt_text,
            model=model,
            size=size,
            aspect_ratio=aspect,
            output_path=output,
            output_dir=out_dir,
            reference_images=ref or [],
            api_key=api_key,
            dry_run=False,
        )
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)

    if record and cost_entry:
        console.print(f"\n[green]Generated:[/green] {record.image_path}")
        console.print(f"[dim]Cost: ~${cost_entry.estimated_cost:.4f} ({cost_entry.prompt_tokens} in + {cost_entry.output_tokens} out tokens)[/dim]")

        # Save to project if initialized
        if save and is_initialized(base):
            log_generation(record, base)
            log_cost(cost_entry, base)
            console.print("[dim]Saved to project gallery and cost log.[/dim]")


# ===========================================================================
# costs
# ===========================================================================


@app.command()
def costs(
    project: Annotated[bool, typer.Option("--project", help="Show project costs only")] = False,
) -> None:
    """Show cost summary."""
    from .costs import print_cost_summary

    base = Path.cwd() if project else None
    print_cost_summary(base)


# ===========================================================================
# config
# ===========================================================================


@config_app.command("show")
def config_show() -> None:
    """Show current project configuration."""
    from .project import is_initialized, load_config

    if not is_initialized():
        console.print("[yellow]No project initialized. Run: nano-banana init[/yellow]")
        raise typer.Exit(1)

    cfg = load_config()
    console.print(f"  default_model:        {cfg.default_model}")
    console.print(f"  default_size:         {cfg.default_size}")
    console.print(f"  default_aspect_ratio: {cfg.default_aspect_ratio or 'auto'}")
    console.print(f"  auto_save_gallery:    {cfg.auto_save_gallery}")


@config_app.command("set")
def config_set(
    key: Annotated[str, typer.Argument(help="Config key to set")],
    value: Annotated[str, typer.Argument(help="Value to set")],
) -> None:
    """Set a project configuration value."""
    from .project import is_initialized, load_config, save_config

    if not is_initialized():
        console.print("[yellow]No project initialized. Run: nano-banana init[/yellow]")
        raise typer.Exit(1)

    cfg = load_config()

    if key == "default_model":
        cfg.default_model = value
    elif key == "default_size":
        cfg.default_size = value
    elif key == "default_aspect_ratio":
        cfg.default_aspect_ratio = value if value != "auto" else None
    elif key == "auto_save_gallery":
        cfg.auto_save_gallery = value.lower() in ("true", "1", "yes")
    else:
        console.print(f"[red]Unknown config key: {key}[/red]")
        console.print("Valid keys: default_model, default_size, default_aspect_ratio, auto_save_gallery")
        raise typer.Exit(1)

    save_config(cfg)
    console.print(f"[green]Set[/green] {key} = {value}")


# ===========================================================================
# prompt
# ===========================================================================


@prompt_app.command("add")
def prompt_add(
    text: Annotated[str, typer.Argument(help="Prompt text")],
    title: Annotated[str, typer.Option("--title", "-t", help="Prompt title")] = "",
    tags: Annotated[Optional[str], typer.Option("--tags", help="Comma-separated tags")] = None,
) -> None:
    """Add a prompt to the project library."""
    from .models import Prompt
    from .project import is_initialized
    from .prompts import add_prompt

    if not is_initialized():
        console.print("[yellow]No project initialized. Run: nano-banana init[/yellow]")
        raise typer.Exit(1)

    tag_list = [t.strip() for t in tags.split(",")] if tags else []
    prompt = Prompt(content=text, title=title, tags=tag_list)
    add_prompt(prompt)
    console.print(f"[green]Added[/green] prompt {prompt.id[:8]} — {title or text[:40]}")


@prompt_app.command("list")
def prompt_list(
    category: Annotated[Optional[str], typer.Option("--category", "-c", help="Filter by tag/category")] = None,
) -> None:
    """List project prompts."""
    from .prompts import list_prompts, print_prompts

    prompts = list_prompts(category=category)
    print_prompts(prompts)


@prompt_app.command("search")
def prompt_search(
    query: Annotated[str, typer.Argument(help="Search query")],
    category: Annotated[Optional[str], typer.Option("--category", "-c", help="Category to search")] = None,
    limit: Annotated[int, typer.Option("--limit", "-l", help="Max results")] = 10,
) -> None:
    """Search reference prompt library."""
    from .prompts import print_search_results, search_references

    results = search_references(query, category=category, limit=limit)
    print_search_results(results)


@prompt_app.command("ingest")
def prompt_ingest(
    path: Annotated[Path, typer.Argument(help="File or directory to ingest")],
) -> None:
    """Ingest prompts from a file or directory."""
    from .project import is_initialized
    from .prompts import ingest_prompts

    if not is_initialized():
        console.print("[yellow]No project initialized. Run: nano-banana init[/yellow]")
        raise typer.Exit(1)

    count = ingest_prompts(path)
    console.print(f"[green]Imported[/green] {count} prompt(s)")


# ===========================================================================
# gallery
# ===========================================================================


@gallery_app.command("show")
def gallery_show(
    limit: Annotated[int, typer.Option("--limit", "-l", help="Max entries to show")] = 20,
    rating_min: Annotated[Optional[int], typer.Option("--rating-min", help="Minimum rating filter")] = None,
    rating_max: Annotated[Optional[int], typer.Option("--rating-max", help="Maximum rating filter")] = None,
    tags: Annotated[Optional[str], typer.Option("--tags", help="Comma-separated tag filter")] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Output as JSON")] = False,
) -> None:
    """Browse project gallery."""
    from .gallery import show_gallery
    from .project import is_initialized

    if not is_initialized():
        console.print("[yellow]No project initialized. Run: nano-banana init[/yellow]")
        raise typer.Exit(1)

    tag_list = [t.strip() for t in tags.split(",")] if tags else None
    show_gallery(
        limit=limit,
        rating_min=rating_min,
        rating_max=rating_max,
        tags=tag_list,
        as_json=json_output,
    )


@gallery_app.command("rate")
def gallery_rate(
    generation_id: Annotated[str, typer.Argument(help="Generation ID to rate")],
    rating: Annotated[int, typer.Option("--rating", "-r", help="Rating 1-5")] = 3,
    notes: Annotated[str, typer.Option("--notes", "-n", help="Notes about this generation")] = "",
    tags: Annotated[Optional[str], typer.Option("--tags", help="Comma-separated tags")] = None,
) -> None:
    """Rate a generation."""
    from .gallery import rate_generation
    from .project import is_initialized

    if not is_initialized():
        console.print("[yellow]No project initialized. Run: nano-banana init[/yellow]")
        raise typer.Exit(1)

    if not 1 <= rating <= 5:
        console.print("[red]Rating must be 1-5[/red]")
        raise typer.Exit(1)

    tag_list = [t.strip() for t in tags.split(",")] if tags else []
    entry = rate_generation(generation_id, rating, notes, tag_list)
    stars = "★" * rating + "☆" * (5 - rating)
    console.print(f"[green]Rated[/green] {generation_id[:8]} {stars}")


@gallery_app.command("export")
def gallery_export(
    fmt: Annotated[str, typer.Option("--format", "-f", help="Export format: json, csv, html")] = "json",
    output: Annotated[Optional[Path], typer.Option("-o", "--output", help="Output file path")] = None,
) -> None:
    """Export gallery data."""
    from .gallery import export_gallery
    from .project import is_initialized

    if not is_initialized():
        console.print("[yellow]No project initialized. Run: nano-banana init[/yellow]")
        raise typer.Exit(1)

    data = export_gallery(fmt=fmt)

    if output:
        output.write_text(data)
        console.print(f"[green]Exported[/green] to {output}")
    else:
        console.print(data)


@gallery_app.command("similar")
def gallery_similar(
    query: Annotated[str, typer.Argument(help="Prompt text to find similar generations")],
    limit: Annotated[int, typer.Option("--limit", "-l", help="Max results")] = 5,
) -> None:
    """Find similar past generations by keyword matching."""
    from .gallery import find_similar
    from .project import is_initialized

    if not is_initialized():
        console.print("[yellow]No project initialized. Run: nano-banana init[/yellow]")
        raise typer.Exit(1)

    results = find_similar(query, limit=limit)
    if not results:
        console.print("[dim]No similar generations found.[/dim]")
        return

    for i, r in enumerate(results, 1):
        rating = r.get("gallery", {}).get("rating", "unrated")
        notes = r.get("gallery", {}).get("notes", "")
        score = r.get("match_score", 0)

        console.print(f"\n[cyan]{i}.[/cyan] [bold]{r.get('prompt_text', '')[:60]}[/bold]")
        console.print(f"   Model: {r.get('model', '?')} | Rating: {rating} | Match: {score:.0%}")
        if notes:
            console.print(f"   Notes: {notes}")
        console.print(f"   [dim]{r.get('image_path', '')}[/dim]")


if __name__ == "__main__":
    app()
