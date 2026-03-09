"""Unified document parser facade."""

from __future__ import annotations

from pathlib import Path

from deepbms.models import CommsSpec, SoftwareSheet, TechnicalSpec
from deepbms.parsers.llm_extractor import LLMDocumentExtractor


class DocumentParser:
    """Parse all requirement documents using LLM-based extraction."""

    def __init__(self) -> None:
        self.extractor = LLMDocumentExtractor()

    def parse_all(
        self,
        software_sheet: Path,
        technical_spec: Path,
        comms_spec: Path,
    ) -> tuple[SoftwareSheet, TechnicalSpec, CommsSpec]:
        """Parse all document inputs."""
        return self.extractor.parse_all(software_sheet, technical_spec, comms_spec)
