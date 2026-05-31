from __future__ import annotations

import asyncio
from copy import deepcopy
from datetime import date
from typing import Any

from supabase import Client, create_client

from bot.config import Settings
from bot.constants import COL_DATE_STATUS_MASTER
from bot.services.cells import cell_to_plain, plain_to_cell, validate_cells


class Database:
    def __init__(self, settings: Settings) -> None:
        key = settings.supabase_service_role_key or settings.supabase_anon_key
        if not settings.supabase_url or not key:
            self.client: Client | None = None
        else:
            self.client = create_client(settings.supabase_url, key)

    def _require_client(self) -> Client:
        if self.client is None:
            raise RuntimeError("Supabase is not configured")
        return self.client

    async def get_linked_user_id(self, telegram_id: int) -> str | None:
        client = self._require_client()

        def query() -> str | None:
            response = (
                client.table("telegram_links")
                .select("user_id")
                .eq("telegram_id", telegram_id)
                .limit(1)
                .execute()
            )
            rows = response.data or []
            return rows[0]["user_id"] if rows else None

        return await asyncio.to_thread(query)

    async def fetch_today(self, day: date) -> list[dict[str, Any]]:
        client = self._require_client()

        def query() -> list[dict[str, Any]]:
            response = (
                client.table("clients")
                .select("*")
                .is_("deleted_at", "null")
                .eq("date_for_sort", day.isoformat())
                .order("status")
                .order("position")
                .execute()
            )
            return response.data or []

        return await asyncio.to_thread(query)

    async def fetch_client(self, client_id: str) -> dict[str, Any] | None:
        client = self._require_client()

        def query() -> dict[str, Any] | None:
            response = client.table("clients").select("*").eq("id", client_id).limit(1).execute()
            rows = response.data or []
            return rows[0] if rows else None

        return await asyncio.to_thread(query)

    async def update_second_column(
        self, client_id: str, new_value: str, user_id: str | None
    ) -> dict[str, Any]:
        before = await self.fetch_client(client_id)
        if not before:
            raise ValueError("Client row not found")

        cells = validate_cells(deepcopy(before["cells"]))
        cells[COL_DATE_STATUS_MASTER] = plain_to_cell(new_value, bg=cells[COL_DATE_STATUS_MASTER]["bg"])
        after_patch = {
            "cells": cells,
            "date_plain": new_value.strip(),
            "updated_by": user_id,
        }
        return await self._update_with_log(
            client_id=client_id,
            before=before,
            after_patch=after_patch,
            action="update",
            user_id=user_id,
        )

    async def soft_delete(self, client_id: str, user_id: str | None) -> dict[str, Any]:
        before = await self.fetch_client(client_id)
        if not before:
            raise ValueError("Client row not found")
        return await self._update_with_log(
            client_id=client_id,
            before=before,
            after_patch={"deleted_at": "now()", "updated_by": user_id},
            action="delete",
            user_id=user_id,
        )

    async def create_client_from_cells(
        self,
        cells: list[dict[str, Any]],
        user_id: str | None,
        status: str = "other",
        year_section: str = "2026",
    ) -> dict[str, Any]:
        client = self._require_client()
        valid_cells = validate_cells(cells)
        max_position = await self.max_position()
        row = {
            "cells": valid_cells,
            "addr_plain": cell_to_plain(valid_cells[0]),
            "date_plain": cell_to_plain(valid_cells[1]),
            "phone_plain": cell_to_plain(valid_cells[3]),
            "source_plain": cell_to_plain(valid_cells[5]),
            "date_for_sort": None,
            "status": status,
            "year_section": year_section,
            "position": max_position + 1000,
            "deleted_at": None,
            "updated_by": user_id,
        }

        def insert() -> dict[str, Any]:
            response = client.table("clients").insert(row).execute()
            created = response.data[0]
            client.table("change_log").insert(
                {
                    "client_id": created["id"],
                    "user_id": user_id,
                    "action": "create",
                    "before": None,
                    "after": created,
                    "source": "telegram",
                }
            ).execute()
            return created

        return await asyncio.to_thread(insert)

    async def max_position(self) -> float:
        client = self._require_client()

        def query() -> float:
            response = (
                client.table("clients")
                .select("position")
                .is_("deleted_at", "null")
                .order("position", desc=True)
                .limit(1)
                .execute()
            )
            rows = response.data or []
            return float(rows[0]["position"] or 0) if rows else 0.0

        return await asyncio.to_thread(query)

    async def _update_with_log(
        self,
        client_id: str,
        before: dict[str, Any],
        after_patch: dict[str, Any],
        action: str,
        user_id: str | None,
    ) -> dict[str, Any]:
        client = self._require_client()

        def update() -> dict[str, Any]:
            patch = dict(after_patch)
            if patch.get("deleted_at") == "now()":
                from datetime import datetime, timezone

                patch["deleted_at"] = datetime.now(timezone.utc).isoformat()
            response = client.table("clients").update(patch).eq("id", client_id).execute()
            after = response.data[0]
            client.table("change_log").insert(
                {
                    "client_id": client_id,
                    "user_id": user_id,
                    "action": action,
                    "before": before,
                    "after": after,
                    "source": "telegram",
                }
            ).execute()
            return after

        return await asyncio.to_thread(update)

