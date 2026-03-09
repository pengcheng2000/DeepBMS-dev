"""Template configuration stage."""

from __future__ import annotations

import shutil
from pathlib import Path

from deepbms.models import SoftwareSheet
from deepbms.render.c_writer import render_battery_config, write_text
from deepbms.template.template_selector import TemplateSelector


class TemplateConfigurator:
    """Copy selected C template and inject base configuration artifacts."""

    def __init__(self) -> None:
        self.selector = TemplateSelector()

    def apply(self, template_root: Path, output_dir: Path, software_sheet: SoftwareSheet) -> list[str]:
        """Apply template selection and write generated config header."""
        selected = self.selector.choose(template_root, software_sheet)
        if selected.exists() and selected.is_dir():
            for item in selected.iterdir():
                target = output_dir / item.name
                if item.is_dir():
                    shutil.copytree(item, target, dirs_exist_ok=True)
                else:
                    shutil.copy2(item, target)

        config_header = output_dir / "Source" / "ProjectCfg" / "Inc" / "DeepBms_AutoConfig.h"
        write_text(config_header, render_battery_config(software_sheet))
        return [str(config_header)]
