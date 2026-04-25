from __future__ import annotations

import re

import httpx

from app.config import get_settings


class NotionService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def extract_page_id(self, notion_url: str) -> str:
        compact = notion_url.replace("-", "")
        match = re.search(r"([0-9a-fA-F]{32})", compact)
        if not match:
            return ""
        raw = match.group(1).lower()
        return f"{raw[:8]}-{raw[8:12]}-{raw[12:16]}-{raw[16:20]}-{raw[20:32]}"

    async def fetch_page_summary(self, notion_url: str) -> dict:
        if not notion_url:
            return {"status": "not_provided", "content": ""}

        page_id = self.extract_page_id(notion_url)
        if not page_id or not self.settings.notion_token:
            return {
                "status": "placeholder",
                "content": "Notion source connected conceptually. Add a shared Notion page and token for live extraction.",
            }

        headers = {
            "Authorization": f"Bearer {self.settings.notion_token}",
            "Notion-Version": "2022-06-28",
        }

        async with httpx.AsyncClient(timeout=12.0, headers=headers) as client:
            try:
                blocks_response = await client.get(
                    f"https://api.notion.com/v1/blocks/{page_id}/children?page_size=50"
                )
                blocks_response.raise_for_status()
                blocks = blocks_response.json().get("results", [])
            except Exception:
                return {
                    "status": "error",
                    "content": "Notion page could not be read. Verify that the page is shared with the integration.",
                }

        text_parts: list[str] = []
        for block in blocks:
            block_type = block.get("type")
            rich_items = block.get(block_type, {}).get("rich_text", [])
            line = "".join(item.get("plain_text", "") for item in rich_items).strip()
            if line:
                text_parts.append(line)

        return {
            "status": "connected",
            "content": "\n".join(text_parts[:20]),
        }

