"""Template selection strategy."""

from __future__ import annotations

from pathlib import Path

from deepbms.models import SoftwareSheet


class TemplateSelector:
    """Pick a template profile based on battery chemistry and topology."""

    def choose(self, template_root: Path, software_sheet: SoftwareSheet) -> Path:
        """Return selected template directory."""
        chemistry = software_sheet.battery_type.lower()
        if chemistry == "lfp":
            candidate = template_root / "lfp_base"
        elif chemistry in {"nmc", "ternary"}:
            candidate = template_root / "nmc_base"
        else:
            candidate = template_root / "generic_base"

        return candidate if candidate.exists() else template_root
