from __future__ import annotations

from collections import defaultdict
from html import escape
from typing import Any

from bot.constants import COL_ADDR, COL_DATE_STATUS_MASTER, COL_PHONE, COL_SOURCE, STATUS_LABELS
from bot.services.cells import cell_to_plain


def row_plain(row: dict[str, Any], column: int) -> str:
    cells = row.get("cells") or []
    if column >= len(cells):
        return ""
    return cell_to_plain(cells[column])


def status_label(status: str | None) -> str:
    return STATUS_LABELS.get(status or "other", status or "Другое")


def format_client(row: dict[str, Any]) -> str:
    address = row.get("addr_plain") or row_plain(row, COL_ADDR) or "Без адреса"
    date_status = row.get("date_plain") or row_plain(row, COL_DATE_STATUS_MASTER) or "Без даты"
    phone = row.get("phone_plain") or row_plain(row, COL_PHONE)
    source = row.get("source_plain") or row_plain(row, COL_SOURCE)
    status = status_label(row.get("status"))

    lines = [
        f"<b>{escape(address)}</b>",
        f"{escape(status)} · {escape(date_status)}",
    ]
    if phone:
        lines.append(f"Телефон: {escape(phone)}")
    if source:
        lines.append(f"Заказ: {escape(source)}")
    return "\n".join(lines)


def group_by_status(rows: list[dict[str, Any]]) -> list[tuple[str, list[dict[str, Any]]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[row.get("status") or "other"].append(row)
    return [(status, grouped[status]) for status in sorted(grouped, key=status_label)]

