"""Word parsing helpers."""

from __future__ import annotations

from pathlib import Path

from docx import Document

from deepbms.models import TechnicalSpec


class WordParser:
    """Extract business logic rules from Word protocol documents."""

    def parse_technical_spec(self, file_path: Path) -> TechnicalSpec:
        """Parse key-value style paragraphs for logic switches and delays."""
        doc = Document(file_path)
        content = "\n".join(p.text.strip() for p in doc.paragraphs if p.text.strip())

        precharge_enable = "enable_precharge=false" not in content.lower()
        calibration_required = "calibration=true" in content.lower()
        timeout = 5000

        for line in content.splitlines():
            if line.lower().startswith("precharge_timeout_ms="):
                timeout = int(line.split("=", 1)[1].strip())

        macros = {
            "FEATURE_PRECHARGE": precharge_enable,
            "FEATURE_CALIBRATION": calibration_required,
        }

        return TechnicalSpec(
            enable_precharge=precharge_enable,
            precharge_timeout_ms=timeout,
            calibration_required=calibration_required,
            feature_macros=macros,
        )
