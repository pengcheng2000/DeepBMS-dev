"""Branding utilities for DeepBMS CLI."""

from rich.console import Group
from rich.console import Console
from rich.panel import Panel
from rich.text import Text


def deepbms_pixel_logo() -> Text:
    """Return two-line pixel logo: white DEEP + multi-color BMS."""
    text = Text()

    # Line 1: white DEEP
    text.append("██████  ███████ ███████ ██████\n", style="bold white")
    text.append("██   ██ ██      ██      ██   ██\n", style="bold white")
    text.append("██   ██ █████   █████   ██████\n", style="bold white")
    text.append("██   ██ ██      ██      ██\n", style="bold white")
    text.append("██████  ███████ ███████ ██\n", style="bold white")
    text.append("\n")

    # Line 2: BMS with existing three colors (cyan, blue, green)
    text.append("██████ ", style="bold bright_cyan")
    text.append("███    ███ ", style="bold bright_blue")
    text.append("███████\n", style="bold bright_green")

    text.append("██   ██ ", style="bold bright_cyan")
    text.append("████  ████ ", style="bold bright_blue")
    text.append("██\n", style="bold bright_green")

    text.append("██████ ", style="bold bright_cyan")
    text.append("██ ████ ██ ", style="bold bright_blue")
    text.append("███████\n", style="bold bright_green")

    text.append("██   ██ ", style="bold bright_cyan")
    text.append("██  ██  ██ ", style="bold bright_blue")
    text.append("     ██\n", style="bold bright_green")

    text.append("██████ ", style="bold bright_cyan")
    text.append("██      ██ ", style="bold bright_blue")
    text.append("███████\n", style="bold bright_green")
    text.append("\n")
    return text


def print_banner(console: Console) -> None:
    """Print startup banner panel."""
    body = Group(
        deepbms_pixel_logo(),
        Text("AI-Powered BMS Software Automation", style="bold bright_green"),
        Text("Parse docs -> configure templates -> adapt logic -> generate CAN", style="dim"),
    )
    console.print(
        Panel(
            body,
            border_style="bright_blue",
            title="[bold]DeepBMS[/bold]",
            subtitle="CLI Agent Framework",
        )
    )
