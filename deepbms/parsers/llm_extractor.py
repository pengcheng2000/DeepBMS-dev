"""LLM-based extraction from requirement documents."""

from __future__ import annotations

from pathlib import Path

import openpyxl
from docx import Document

from deepbms.llm.autogen_client import AutoGenClient
from deepbms.llm.config import load_settings
from deepbms.models import CommsSpec, SoftwareSheet, TechnicalSpec
from deepbms.prompts.library import DOCUMENT_EXTRACTION_SYSTEM_PROMPT, DOCUMENT_EXTRACTION_USER_TEMPLATE


def _xlsx_to_text(file_path: Path, max_rows_per_sheet: int = 400) -> str:
    """Convert Excel workbook to compact plain text for LLM reading."""
    wb = openpyxl.load_workbook(file_path, data_only=True)
    chunks: list[str] = [f"FILE: {file_path.name}"]

    for ws in wb.worksheets:
        chunks.append(f"\n[SHEET] {ws.title}")
        row_count = 0
        for row in ws.iter_rows(values_only=True):
            row_values = ["" if c is None else str(c).strip() for c in row]
            if not any(row_values):
                continue
            chunks.append(" | ".join(row_values))
            row_count += 1
            if row_count >= max_rows_per_sheet:
                chunks.append("... (truncated)")
                break

    return "\n".join(chunks)


def _docx_to_text(file_path: Path) -> str:
    """Convert Word document to plain text for LLM reading."""
    doc = Document(file_path)
    lines = [f"FILE: {file_path.name}"]
    lines.extend(p.text.strip() for p in doc.paragraphs if p.text.strip())
    return "\n".join(lines)


def _file_to_text(file_path: Path) -> str:
    """Route file to text extraction by extension."""
    suffix = file_path.suffix.lower()
    if suffix in {".xlsx", ".xlsm", ".xls"}:
        return _xlsx_to_text(file_path)
    if suffix == ".docx":
        return _docx_to_text(file_path)
    # Best-effort fallback for plain text specs.
    return file_path.read_text(encoding="utf-8", errors="ignore")


class LLMDocumentExtractor:
    """Extract structured models from raw docs by using LLM reasoning."""

    def parse_all(
        self,
        software_sheet: Path,
        technical_spec: Path,
        comms_spec: Path,
    ) -> tuple[SoftwareSheet, TechnicalSpec, CommsSpec]:
        """Read docs, call LLM, and return validated structured models."""
        settings = load_settings()
        client = AutoGenClient(settings)

        prompt = DOCUMENT_EXTRACTION_USER_TEMPLATE.format(
            software_sheet_text=_file_to_text(software_sheet),
            technical_spec_text=_file_to_text(technical_spec),
            comms_spec_text=_file_to_text(comms_spec),
        )

        raw = client.complete_json(
            system_prompt=DOCUMENT_EXTRACTION_SYSTEM_PROMPT,
            user_prompt=prompt,
        )

        software = SoftwareSheet.model_validate(raw.get("software_sheet", {}))
        technical = TechnicalSpec.model_validate(raw.get("technical_spec", {}))
        comms = CommsSpec.model_validate(raw.get("comms_spec", {}))
        return software, technical, comms
