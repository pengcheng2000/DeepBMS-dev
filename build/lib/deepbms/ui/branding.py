"""Branding utilities for DeepBMS CLI."""

from rich.console import Group
from rich.console import Console
from rich.panel import Panel
from rich.text import Text


def deepbms_pixel_logo() -> Text:
    """Return high-contrast multi-color pixel logo for terminal startup."""
    # 1: cyan, 2: blue, 3: green, 4: white highlight, .: transparent
    lines = [
        "........11111111......2222....33333333........................",
        "......111111111111....2222..3333333333........................",
        ".....1111....11111....22223333....3333....4444................",
        ".....1111....11111....22223333....3333....4444................",
        ".....1111111111111....2222333333333333........................",
        ".....111111111111.....2222..3333333333........................",
        ".....1111....1111.....2222....33333333........................",
        ".....1111....1111.....2222......3333..........................",
        "..............................................................",
        ".....4444..4444..44444444..4444444...44444444..44444444......",
        ".....44.44.44.44.44........44....44..44........44............",
        ".....44..444..44.444444....4444444...444444....444444........",
        ".....44.......44.44........44....44..44........44............",
        ".....44.......44.44444444..44.....44.44444444..44444444......",
        "..............................................................",
    ]
    style_map = {
        "1": "bold bright_cyan",
        "2": "bold bright_blue",
        "3": "bold bright_green",
        "4": "bold white",
    }
    text = Text()
    for line in lines:
        for ch in line:
            if ch == ".":
                text.append(" ")
            else:
                text.append("█", style=style_map[ch])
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
