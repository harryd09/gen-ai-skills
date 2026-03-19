"""Cost tracking utilities."""

from __future__ import annotations

from pathlib import Path

from rich.console import Console
from rich.table import Table

from .models import CostEntry
from .project import append_json, read_json

console = Console()


def log_cost(entry: CostEntry, base: Path | None = None) -> None:
    """Append a cost entry to the project's costs.json."""
    append_json(base, "costs.json", entry.model_dump())


def get_costs(base: Path | None = None) -> list[CostEntry]:
    """Load all cost entries from costs.json."""
    raw = read_json(base, "costs.json")
    if not isinstance(raw, list):
        return []
    return [CostEntry(**e) for e in raw]


def print_cost_summary(base: Path | None = None) -> None:
    """Print a formatted cost summary table."""
    entries = get_costs(base)

    if not entries:
        console.print("[dim]No cost data found.[/dim]")
        return

    total_cost = 0.0
    by_model: dict[str, dict[str, float | int]] = {}

    for e in entries:
        total_cost += e.estimated_cost
        if e.model not in by_model:
            by_model[e.model] = {"count": 0, "cost": 0.0}
        by_model[e.model]["count"] += 1  # type: ignore[operator]
        by_model[e.model]["cost"] += e.estimated_cost  # type: ignore[operator]

    console.print()
    console.print("[cyan]nano-banana[/cyan] Cost Summary")
    console.print(f"  Total generations: {len(entries)}")
    console.print(f"  Total cost:        [yellow]${total_cost:.4f}[/yellow]")
    console.print()

    table = Table(show_header=True)
    table.add_column("Model")
    table.add_column("Generations", justify="right")
    table.add_column("Cost", justify="right")

    for model, data in by_model.items():
        short = "Flash (free)" if "flash" in model else "Pro" if "pro" in model.lower() else model
        table.add_row(short, str(int(data["count"])), f"${data['cost']:.4f}")

    console.print(table)
