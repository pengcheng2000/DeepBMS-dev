"""Excel parsing helpers."""

from __future__ import annotations

from pathlib import Path

import openpyxl

from deepbms.models import CanMessage, CommsSpec, SignalDef, SoftwareSheet


class ExcelParser:
    """Parse software sheet and optional communication matrix from Excel."""

    def parse_software_sheet(self, file_path: Path) -> SoftwareSheet:
        """Read base battery and threshold parameters from software Excel."""
        wb = openpyxl.load_workbook(file_path, data_only=True)
        ws = wb.active

        values = {str(row[0].value).strip(): row[1].value for row in ws.iter_rows(min_row=1, max_col=2)}
        thresholds = {}
        for row in ws.iter_rows(min_row=1, max_col=4):
            if row[2].value and row[3].value:
                thresholds[str(row[2].value).strip()] = float(row[3].value)

        return SoftwareSheet(
            battery_type=str(values.get("battery_type", "LFP")),
            capacity_ah=float(values.get("capacity_ah", 100.0)),
            series_cells=int(values.get("series_cells", 16)),
            parallel_strings=int(values.get("parallel_strings", 1)),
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
