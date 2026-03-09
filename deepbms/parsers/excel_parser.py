"""Excel parsing helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import openpyxl

from deepbms.models import CanMessage, CommsSpec, SignalDef, SoftwareSheet


class ExcelParser:
    """Parse software sheet and optional communication matrix from Excel."""

    @staticmethod
    def _to_float(value: object) -> Optional[float]:
        """Convert Excel cell value to float when possible."""
        if value is None:
            return None
        if isinstance(value, (int, float)):
            return float(value)
        text = str(value).strip().replace(",", "")
        if not text:
            return None
        try:
            return float(text)
        except ValueError:
            return None

    @staticmethod
    def _to_int(value: object) -> Optional[int]:
        """Convert Excel cell value to int when possible."""
        parsed = ExcelParser._to_float(value)
        if parsed is None:
            return None
        return int(parsed)

    def parse_software_sheet(self, file_path: Path) -> SoftwareSheet:
        """Read base battery and threshold parameters from software Excel."""
        wb = openpyxl.load_workbook(file_path, data_only=True)
        ws = wb.active

        values: dict[str, object] = {}
        for row in ws.iter_rows(min_row=1, max_col=2):
            key_cell = row[0].value
            if key_cell is None:
                continue
            key = str(key_cell).strip()
            if not key:
                continue
            values[key] = row[1].value

        # Compatibility aliases for Chinese software sheets.
        aliases = {
            "battery_type": ["battery_type", "电池类型", "体系", "电芯类型", "电池体系"],
            "capacity_ah": ["capacity_ah", "额定容量", "电池容量", "容量(Ah)", "容量"],
            "series_cells": ["series_cells", "串数", "电芯串数", "总串数"],
            "parallel_strings": ["parallel_strings", "并数", "并联数", "并联支路"],
        }

        def _find_first(alias_keys: list[str]) -> object:
            for k in alias_keys:
                if k in values:
                    return values[k]
            return None

        thresholds = {}
        for row in ws.iter_rows(min_row=1, max_col=4):
            key_cell = row[2].value
            value_cell = row[3].value
            if key_cell is None:
                continue
            key = str(key_cell).strip()
            if not key:
                continue
            value = self._to_float(value_cell)
            if value is None:
                # Skip non-numeric rows such as signatures, dates, or comments.
                continue
            thresholds[key] = value

        return SoftwareSheet(
            battery_type=str(_find_first(aliases["battery_type"]) or "LFP"),
            capacity_ah=self._to_float(_find_first(aliases["capacity_ah"])) or 100.0,
            series_cells=self._to_int(_find_first(aliases["series_cells"])) or 16,
            parallel_strings=self._to_int(_find_first(aliases["parallel_strings"])) or 1,
            thresholds=thresholds,
        )

    def parse_comms_matrix(self, file_path: Path) -> CommsSpec:
        """Read communication matrix from simple Excel layout."""
        wb = openpyxl.load_workbook(file_path, data_only=True)
        ws = wb.active

        messages: dict[str, CanMessage] = {}
        for row in ws.iter_rows(min_row=2, values_only=True):
            frame_id, msg_name, cycle_ms, direction, sig_name, start_bit, length, scale, offset = row[:9]
            if not frame_id:
                continue

            key = f"{frame_id}:{msg_name}"
            if key not in messages:
                messages[key] = CanMessage(
                    frame_id=str(frame_id),
                    name=str(msg_name),
                    cycle_ms=int(cycle_ms or 100),
                    direction=str(direction or "rx"),
                    signals=[],
                )

            if sig_name:
                messages[key].signals.append(
                    SignalDef(
                        name=str(sig_name),
                        start_bit=int(start_bit or 0),
                        length=int(length or 8),
                        scale=float(scale or 1.0),
                        offset=float(offset or 0.0),
                    )
                )

        return CommsSpec(protocol_name="CAN", messages=list(messages.values()))
