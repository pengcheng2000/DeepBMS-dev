"""CLI entrypoint for DeepBMS."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import shlex
from typing import Optional

import typer
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.history import FileHistory
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table

from deepbms.agents.orchestrator import DeepBMSOrchestrator
from deepbms.llm.config import load_settings, save_settings
from deepbms.parsers.document_parser import DocumentParser
from deepbms.models import PipelineInput
from deepbms.ui.branding import print_banner

app = typer.Typer(help="DeepBMS automated BMS code generation framework")
console = Console()


@dataclass
class SessionConfig:
    """Interactive shell configuration state."""

    software_sheet: Optional[Path] = None
    technical_spec: Optional[Path] = None
    comms_spec: Optional[Path] = None
    template_root: Optional[Path] = None
    output_dir: Path = Path("./build_out")


@app.callback()
def startup() -> None:
    """Render startup banner."""
    print_banner(console)


@app.command("llm")
def llm_config(
    api_key: str = typer.Option("", help="LLM API key"),
    model: str = typer.Option("", help="Model name"),
    base_url: str = typer.Option("", help="OpenAI-compatible base URL"),
) -> None:
    """Configure LLM settings for document extraction."""
    settings = load_settings()
    if api_key:
        settings.api_key = api_key
    if model:
        settings.model = model
    if base_url:
        settings.base_url = base_url
    save_settings(settings)
    _print_llm_settings(mask_key=True)


@app.command("run")
def run_pipeline(
    software_sheet: Path = typer.Option(..., help="Path to software sheet Excel file"),
    technical_spec: Path = typer.Option(..., help="Path to technical protocol Word file"),
    comms_spec: Path = typer.Option(..., help="Path to communication protocol file"),
    template_root: Path = typer.Option(..., help="Path to C template directory"),
    output_dir: Path = typer.Option(Path("./build_out"), help="Output directory"),
) -> None:
    """Execute end-to-end DeepBMS automation flow."""
    pipeline_input = PipelineInput(
        software_sheet=software_sheet,
        technical_spec=technical_spec,
        comms_spec=comms_spec,
        template_root=template_root,
        output_dir=output_dir,
    )

    _execute_pipeline(pipeline_input)

    console.print(f"[bold green]Output[/bold green]: {output_dir.resolve()}")


def _print_summary(result_count: tuple[int, int, int]) -> None:
    """Print compact summary table."""
    configured_count, modified_count, generated_count = result_count

    table = Table(title="DeepBMS Output Summary", show_header=True, header_style="bold magenta")
    table.add_column("Stage", style="cyan")
    table.add_column("Count", justify="right")
    table.add_row("Configured Files", str(configured_count))
    table.add_row("Logic Modified Files", str(modified_count))
    table.add_row("Generated Files", str(generated_count))
    console.print(table)


def _execute_pipeline(pipeline_input: PipelineInput) -> tuple[int, int, int]:
    """Execute pipeline and return compact counters."""
    orchestrator = DeepBMSOrchestrator(console=console)
    result = orchestrator.run(pipeline_input)
    counts = (
        len(result.configured_files),
        len(result.modified_files),
        len(result.generated_files),
    )
    _print_summary(counts)
    return counts


def _print_shell_help() -> None:
    """Print shell commands."""
    console.print("[bold]Shell Commands[/bold]")
    console.print("/set software <path>    Set software sheet (.xlsx)")
    console.print("/set technical <path>   Set technical spec (.docx)")
    console.print("/set comms <path>       Set communication matrix")
    console.print("/set template <path>    Set template root")
    console.print("/set output <path>      Set output directory")
    console.print("/llm show               Show LLM settings")
    console.print("/llm key <token>        Set LLM API key")
    console.print("/llm model <name>       Set LLM model")
    console.print("/llm base <url>         Set LLM base URL")
    console.print("/show                   Show current session config")
    console.print("/dry-run                Parse docs and preview output targets")
    console.print("/edit                   Edit session config in editor")
    console.print("/history [n]            Show last n commands (default: 20)")
    console.print("/run                    Run pipeline with current config")
    console.print("/help                   Show command help")
    console.print("/exit                   Exit shell")


def _print_session(config: SessionConfig) -> None:
    """Print current session configuration."""
    table = Table(title="Session Context", show_header=True, header_style="bold blue")
    table.add_column("Key", style="cyan")
    table.add_column("Value")
    table.add_row("software_sheet", str(config.software_sheet) if config.software_sheet else "<unset>")
    table.add_row("technical_spec", str(config.technical_spec) if config.technical_spec else "<unset>")
    table.add_row("comms_spec", str(config.comms_spec) if config.comms_spec else "<unset>")
    table.add_row("template_root", str(config.template_root) if config.template_root else "<unset>")
    table.add_row("output_dir", str(config.output_dir))
    console.print(table)
    _print_llm_settings(mask_key=True)


def _mask_key(key: str) -> str:
    """Mask key while preserving small identifiable fragments."""
    if not key:
        return "<unset>"
    if len(key) <= 8:
        return "*" * len(key)
    return f"{key[:4]}...{key[-4:]}"


def _print_llm_settings(mask_key: bool = True) -> None:
    """Print current LLM configuration."""
    settings = load_settings()
    table = Table(title="LLM Settings", show_header=True, header_style="bold blue")
    table.add_column("Key", style="cyan")
    table.add_column("Value")
    table.add_row("provider", settings.provider)
    table.add_row("model", settings.model)
    table.add_row("base_url", settings.base_url)
    table.add_row("api_key", _mask_key(settings.api_key) if mask_key else settings.api_key)
    console.print(table)


def _handle_llm_command(command: str) -> bool:
    """Handle /llm subcommands inside interactive shell."""
    if not command.startswith("/llm"):
        return False
    parts = command.split(maxsplit=2)
    action = parts[1] if len(parts) > 1 else "show"
    settings = load_settings()

    if action == "show":
        _print_llm_settings(mask_key=True)
        return True
    if action == "key":
        value = parts[2] if len(parts) > 2 else Prompt.ask("Enter LLM API key", password=True)
        settings.api_key = value.strip()
        save_settings(settings)
        console.print("[green]LLM API key updated.[/green]")
        return True
    if action == "model":
        if len(parts) < 3:
            console.print("[bold red]Usage:[/bold red] /llm model <name>")
            return True
        settings.model = parts[2].strip()
        save_settings(settings)
        console.print(f"[green]LLM model set to[/green] {settings.model}")
        return True
    if action == "base":
        if len(parts) < 3:
            console.print("[bold red]Usage:[/bold red] /llm base <url>")
            return True
        settings.base_url = parts[2].strip()
        save_settings(settings)
        console.print(f"[green]LLM base URL set to[/green] {settings.base_url}")
        return True

    console.print("[bold red]Unknown /llm subcommand.[/bold red] Use /llm show|key|model|base")
    return True


def _validate_session(config: SessionConfig) -> bool:
    """Validate required fields for pipeline execution."""
    required = {
        "software_sheet": config.software_sheet,
        "technical_spec": config.technical_spec,
        "comms_spec": config.comms_spec,
        "template_root": config.template_root,
    }
    missing = [name for name, value in required.items() if value is None]
    if missing:
        console.print(f"[bold red]Missing required inputs:[/bold red] {', '.join(missing)}")
        return False
    settings = load_settings()
    if not settings.api_key:
        console.print("[bold red]Missing LLM API key.[/bold red] Use /llm key <token> first.")
        return False
    return True


def _config_to_json(config: SessionConfig) -> str:
    """Serialize session config into JSON."""
    payload = {
        "software_sheet": str(config.software_sheet) if config.software_sheet else "",
        "technical_spec": str(config.technical_spec) if config.technical_spec else "",
        "comms_spec": str(config.comms_spec) if config.comms_spec else "",
        "template_root": str(config.template_root) if config.template_root else "",
        "output_dir": str(config.output_dir),
        "llm": {
            "provider": load_settings().provider,
            "model": load_settings().model,
            "base_url": load_settings().base_url,
            "api_key": load_settings().api_key,
        },
    }
    return json.dumps(payload, indent=2)


def _apply_json_config(config: SessionConfig, payload: str) -> bool:
    """Apply JSON string values to current session config."""
    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:
        console.print(f"[bold red]Invalid JSON:[/bold red] {exc}")
        return False

    def _to_path(value: object) -> Optional[Path]:
        if value is None:
            return None
        text = str(value).strip()
        return Path(text).expanduser() if text else None

    config.software_sheet = _to_path(data.get("software_sheet"))
    config.technical_spec = _to_path(data.get("technical_spec"))
    config.comms_spec = _to_path(data.get("comms_spec"))
    config.template_root = _to_path(data.get("template_root"))
    config.output_dir = _to_path(data.get("output_dir")) or Path("./build_out")
    llm_data = data.get("llm", {})
    if isinstance(llm_data, dict):
        settings = load_settings()
        if llm_data.get("provider"):
            settings.provider = str(llm_data.get("provider"))
        if llm_data.get("model"):
            settings.model = str(llm_data.get("model"))
        if llm_data.get("base_url"):
            settings.base_url = str(llm_data.get("base_url"))
        if llm_data.get("api_key"):
            settings.api_key = str(llm_data.get("api_key"))
        save_settings(settings)
    return True


def _dry_run(config: SessionConfig) -> None:
    """Preview parsed input summary and planned output files."""
    if not _validate_session(config):
        return
    assert config.software_sheet is not None
    assert config.technical_spec is not None
    assert config.comms_spec is not None
    assert config.template_root is not None

    parser = DocumentParser()
    software_data, tech_data, comms_data = parser.parse_all(
        config.software_sheet,
        config.technical_spec,
        config.comms_spec,
    )

    summary = Table(title="Dry Run Preview", show_header=True, header_style="bold yellow")
    summary.add_column("Item", style="cyan")
    summary.add_column("Value")
    summary.add_row("battery_type", software_data.battery_type)
    summary.add_row("capacity_ah", str(software_data.capacity_ah))
    summary.add_row("threshold_count", str(len(software_data.thresholds)))
    summary.add_row("enable_precharge", str(tech_data.enable_precharge))
    summary.add_row("precharge_timeout_ms", str(tech_data.precharge_timeout_ms))
    summary.add_row("can_message_count", str(len(comms_data.messages)))
    console.print(summary)

    out = config.output_dir
    preview = Table(title="Planned Outputs", show_header=True, header_style="bold green")
    preview.add_column("Path")
    preview.add_row(str((out / "Source/ProjectCfg/Inc/DeepBms_AutoConfig.h").resolve()))
    preview.add_row(str((out / "Source/ProjectCfg/Inc/DeepBms_LogicFlags.h").resolve()))
    preview.add_row(str((out / "Source/Services/CommuSrv/Can/DeepBms_CanAuto.c").resolve()))
    console.print(preview)


@app.command("shell")
def shell() -> None:
    """Claude-code style interactive shell."""
    config = SessionConfig()
    command_history: list[str] = []
    completer = WordCompleter(
        [
            "/set",
            "/set software",
            "/set technical",
            "/set comms",
            "/set template",
            "/set output",
            "/llm",
            "/llm show",
            "/llm key",
            "/llm model",
            "/llm base",
            "/show",
            "/dry-run",
            "/edit",
            "/history",
            "/run",
            "/help",
            "/exit",
        ],
        ignore_case=True,
        sentence=True,
    )
    history_file = Path("~/.deepbms_history").expanduser()
    history_file.parent.mkdir(parents=True, exist_ok=True)
    session = PromptSession(history=FileHistory(str(history_file)), completer=completer)
    console.print("[dim]Type /help for commands.[/dim]")

    while True:
        command = session.prompt("deepbms> ").strip()
        if not command:
            continue
        command_history.append(command)
        if command == "/exit":
            console.print("[dim]Bye.[/dim]")
            break
        if command.startswith("deepbms"):
            console.print("[yellow]You are already inside DeepBMS shell.[/yellow] Use /run, /show, or /exit.")
            continue
        if command == "/help":
            _print_shell_help()
            continue
        if command == "/show":
            _print_session(config)
            continue
        if _handle_llm_command(command):
            continue
        if command == "/dry-run":
            try:
                _dry_run(config)
            except Exception as exc:
                console.print(f"[bold red]Dry-run failed:[/bold red] {exc}")
            continue
        if command == "/edit":
            edited = typer.edit(_config_to_json(config), extension=".json")
            if edited is None:
                console.print("[yellow]Editor closed without changes.[/yellow]")
                continue
            if _apply_json_config(config, edited):
                console.print("[green]Session config updated from editor.[/green]")
            continue
        if command.startswith("/history"):
            parts = command.split(maxsplit=1)
            limit = 20
            if len(parts) == 2 and parts[1].isdigit():
                limit = int(parts[1])
            recent = command_history[-limit:]
            history_table = Table(title=f"Recent Commands (last {len(recent)})")
            history_table.add_column("#", justify="right")
            history_table.add_column("Command")
            for idx, cmd in enumerate(recent, start=1):
                history_table.add_row(str(idx), cmd)
            console.print(history_table)
            continue
        if command == "/run":
            if not _validate_session(config):
                continue
            assert config.software_sheet is not None
            assert config.technical_spec is not None
            assert config.comms_spec is not None
            assert config.template_root is not None
            pipeline_input = PipelineInput(
                software_sheet=config.software_sheet,
                technical_spec=config.technical_spec,
                comms_spec=config.comms_spec,
                template_root=config.template_root,
                output_dir=config.output_dir,
            )
            try:
                _execute_pipeline(pipeline_input)
            except Exception as exc:
                console.print(f"[bold red]Run failed:[/bold red] {exc}")
            continue
        if command.startswith("/set "):
            try:
                parts = shlex.split(command)
            except ValueError as exc:
                console.print(f"[bold red]Invalid command:[/bold red] {exc}")
                continue
            if len(parts) < 3:
                console.print("[bold red]Usage:[/bold red] /set <software|technical|comms|template|output> <path>")
                continue
            key, raw_path = parts[1], parts[2]
            path = Path(raw_path).expanduser()
            if key == "software":
                config.software_sheet = path
            elif key == "technical":
                config.technical_spec = path
            elif key == "comms":
                config.comms_spec = path
            elif key == "template":
                config.template_root = path
            elif key == "output":
                config.output_dir = path
            else:
                console.print(f"[bold red]Unknown key:[/bold red] {key}")
                continue
            console.print(f"[green]Set[/green] {key} -> {path}")
            continue

        console.print("[bold red]Unknown command.[/bold red] Type /help.")


if __name__ == "__main__":
    app()
