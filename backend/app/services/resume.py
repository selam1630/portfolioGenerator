from __future__ import annotations

from io import BytesIO

from pypdf import PdfReader


class ResumeService:
    def extract_text(self, raw_bytes: bytes | None) -> dict:
        if not raw_bytes:
            return {
                "status": "not_provided",
                "text": "",
                "bullets": [],
            }

        try:
            reader = PdfReader(BytesIO(raw_bytes))
            pages = [page.extract_text() or "" for page in reader.pages[:3]]
            text = "\n".join(pages).strip()
        except Exception:
            return {
                "status": "error",
                "text": "",
                "bullets": [],
            }

        bullets = [
            line.strip("•- ").strip()
            for line in text.splitlines()
            if len(line.strip()) > 20
        ]

        return {
            "status": "connected",
            "text": text,
            "bullets": bullets[:4],
        }

