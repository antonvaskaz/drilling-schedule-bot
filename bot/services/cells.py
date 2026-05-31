from __future__ import annotations

from typing import Any

from bot.constants import CELL_COUNT


def plain_to_cell(text: str, bg: str | None = None) -> dict[str, Any]:
    return {
        "bg": bg,
        "runs": [
            {
                "text": text.strip(),
                "bold": False,
                "color": None,
                "highlight": None,
                "br": False,
            }
        ],
    }


def build_plain_cells(values: list[str]) -> list[dict[str, Any]]:
    if len(values) != CELL_COUNT:
        raise ValueError(f"Expected {CELL_COUNT} cell values, got {len(values)}")
    return [plain_to_cell(value) for value in values]


def runs_to_plain(runs: list[dict[str, Any]]) -> str:
    parts: list[str] = []
    for run in runs:
        if run.get("br"):
            parts.append("\n")
        text = run.get("text")
        if text:
            parts.append(str(text))
    return "".join(parts).strip()


def cell_to_plain(cell: dict[str, Any] | None) -> str:
    if not cell:
        return ""
    runs = cell.get("runs")
    if not isinstance(runs, list):
        return ""
    return runs_to_plain(runs)


def validate_cells(cells: Any) -> list[dict[str, Any]]:
    if not isinstance(cells, list) or len(cells) != CELL_COUNT:
        raise ValueError("cells must be a list of exactly 6 cells")

    validated: list[dict[str, Any]] = []
    for index, cell in enumerate(cells):
        if not isinstance(cell, dict):
            raise ValueError(f"cells[{index}] must be an object")
        if "bg" not in cell or "runs" not in cell:
            raise ValueError(f"cells[{index}] must contain bg and runs")
        if cell["bg"] is not None and not isinstance(cell["bg"], str):
            raise ValueError(f"cells[{index}].bg must be a string or null")
        if not isinstance(cell["runs"], list):
            raise ValueError(f"cells[{index}].runs must be a list")

        runs: list[dict[str, Any]] = []
        for run_index, run in enumerate(cell["runs"]):
            if not isinstance(run, dict):
                raise ValueError(f"cells[{index}].runs[{run_index}] must be an object")
            normalized = {
                "text": str(run.get("text") or ""),
                "bold": bool(run.get("bold") or False),
                "color": run.get("color") if run.get("color") is None else str(run.get("color")),
                "highlight": (
                    run.get("highlight") if run.get("highlight") is None else str(run.get("highlight"))
                ),
                "br": bool(run.get("br") or False),
            }
            runs.append(normalized)
        validated.append({"bg": cell["bg"], "runs": runs})

    return validated

