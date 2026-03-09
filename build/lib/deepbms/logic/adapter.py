"""Business logic adaptation stage."""

from __future__ import annotations

from pathlib import Path

from deepbms.models import TechnicalSpec


class LogicAdapter:
    """Adapt feature macros and timing constants inside generated C sources."""

    def apply(self, output_dir: Path, technical_spec: TechnicalSpec) -> list[str]:
        """Inject macro flags to a dedicated generated header."""
        target = output_dir / "Source" / "ProjectCfg" / "Inc" / "DeepBms_LogicFlags.h"
        target.parent.mkdir(parents=True, exist_ok=True)

        lines = [
            "#ifndef DEEPBMS_LOGIC_FLAGS_H",
            "#define DEEPBMS_LOGIC_FLAGS_H",
            "",
            f"#define FEATURE_PRECHARGE {(1 if technical_spec.enable_precharge else 0)}",
            f"#define PRECHARGE_TIMEOUT_MS {technical_spec.precharge_timeout_ms}",
            f"#define FEATURE_CALIBRATION {(1 if technical_spec.calibration_required else 0)}",
            "",
            "#endif",
            "",
        ]
        target.write_text("\n".join(lines), encoding="utf-8")
        return [str(target)]
