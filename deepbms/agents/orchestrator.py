"""DeepBMS orchestration layer."""

from __future__ import annotations

from pathlib import Path

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from deepbms.comms.generator import CommunicationGenerator
from deepbms.logic.adapter import LogicAdapter
from deepbms.models import PipelineInput, PipelineResult
from deepbms.parsers.document_parser import DocumentParser
from deepbms.template.configurator import TemplateConfigurator


class DeepBMSOrchestrator:
    """Coordinates parsing, configuring, adapting, and generating stages."""

    def __init__(self, console: Console) -> None:
        self.console = console
        self.parser = DocumentParser()
        self.configurator = TemplateConfigurator()
        self.logic_adapter = LogicAdapter()
        self.comms_generator = CommunicationGenerator()

    def run(self, pipeline_input: PipelineInput) -> PipelineResult:
        """Run full pipeline and return generated file manifest."""
        pipeline_input.output_dir.mkdir(parents=True, exist_ok=True)

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console,
        ) as progress:
            parse_task = progress.add_task("Parsing requirement documents...", total=None)
            software_data, tech_data, comms_data = self.parser.parse_all(
                pipeline_input.software_sheet,
                pipeline_input.technical_spec,
                pipeline_input.comms_spec,
            )
            progress.remove_task(parse_task)

            config_task = progress.add_task("Applying base template configuration...", total=None)
            configured_files = self.configurator.apply(
                template_root=pipeline_input.template_root,
                output_dir=pipeline_input.output_dir,
                software_sheet=software_data,
            )
            progress.remove_task(config_task)

            logic_task = progress.add_task("Adapting business logic...", total=None)
            modified_files = self.logic_adapter.apply(
                output_dir=pipeline_input.output_dir,
                technical_spec=tech_data,
            )
            progress.remove_task(logic_task)

            comms_task = progress.add_task("Generating communication layer...", total=None)
            generated_files = self.comms_generator.apply(
                output_dir=pipeline_input.output_dir,
                comms_spec=comms_data,
            )
            progress.remove_task(comms_task)

        return PipelineResult(
            configured_files=[Path(p) for p in configured_files],
            modified_files=[Path(p) for p in modified_files],
            generated_files=[Path(p) for p in generated_files],
        )
