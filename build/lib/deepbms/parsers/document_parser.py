"""Unified document parser facade."""

from __future__ import annotations

from pathlib import Path

from deepbms.models import CommsSpec, SoftwareSheet, TechnicalSpec
from deepbms.parsers.excel_parser import ExcelParser
from deepbms.parsers.word_parser import WordParser


class DocumentParser:
    """Select parser implementation by input file type."""

    def __init__(self) -> None:
        self.excel = ExcelParser()
        self.word = WordParser()

    def parse_all(
        self,
        software_sheet: Path,
        technical_spec: Path,
        comms_spec: Path,
    ) -> tuple[SoftwareSheet, TechnicalSpec, CommsSpec]:
        """Parse all document inputs."""
        software_data = self.excel.parse_software_sheet(software_sheet)
        tech_data = self.word.parse_technical_spec(technical_spec)

        if comms_spec.suffix.lower() in {".xlsx", ".xlsm", ".xls"}:
            comms_data = self.excel.parse_comms_matrix(comms_spec)
        else:
            # Fallback: for Word-based communication specs, extend with dedicated parser later.
            comms_data = CommsSpec(protocol_name="CAN", messages=[])

        return software_data, tech_data, comms_data
