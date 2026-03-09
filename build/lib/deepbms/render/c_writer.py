"""C code rendering helpers."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Template

from deepbms.models import CanMessage, SoftwareSheet


def render_battery_config(software_sheet: SoftwareSheet) -> str:
    """Render C header snippet with threshold macros and basic battery config."""
    tpl = Template(
        """
#ifndef DEEPBMS_AUTO_CONFIG_H
#define DEEPBMS_AUTO_CONFIG_H

#define BMS_CAPACITY_AH {{ capacity_ah }}
#define BMS_SERIES_CELLS {{ series_cells }}
#define BMS_PARALLEL_STRINGS {{ parallel_strings }}

{% for key, value in thresholds.items() -%}
#define {{ key|upper }} {{ value }}
{% endfor %}

#endif
""".strip()
    )
    return tpl.render(
        capacity_ah=software_sheet.capacity_ah,
        series_cells=software_sheet.series_cells,
        parallel_strings=software_sheet.parallel_strings,
        thresholds=software_sheet.thresholds,
    )


def render_can_message(message: CanMessage) -> str:
    """Render simple C parser function for one CAN message."""
    lines = [
        f"void parse_{message.name.lower()}(const uint8_t* data)",
        "{",
    ]
    for sig in message.signals:
        lines.append(
            f"    // {sig.name}: start={sig.start_bit}, len={sig.length}, scale={sig.scale}, offset={sig.offset}"
        )
        lines.append(f"    // TODO: decode {sig.name}")
    lines.append("}")
    return "\n".join(lines)


def write_text(path: Path, content: str) -> None:
    """Write text content with parent directory creation."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
