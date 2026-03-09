"""Core data models used across DeepBMS pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field


class SoftwareSheet(BaseModel):
    """Structured software baseline configuration extracted from Excel."""

    battery_type: str
    capacity_ah: float
    series_cells: int
    parallel_strings: int
    thresholds: dict[str, float] = Field(default_factory=dict)


class TechnicalSpec(BaseModel):
    """Business logic constraints extracted from Word protocol."""

    enable_precharge: bool = True
    precharge_timeout_ms: int = 5000
    calibration_required: bool = False
    feature_macros: dict[str, bool] = Field(default_factory=dict)


class SignalDef(BaseModel):
    """Single CAN signal definition from communication matrix."""

    name: str
    start_bit: int
    length: int
    scale: float = 1.0
    offset: float = 0.0


class CanMessage(BaseModel):
    """CAN message declaration used for code generation."""

    frame_id: str
    name: str
    cycle_ms: int
    direction: Literal["tx", "rx"]
    signals: list[SignalDef] = Field(default_factory=list)


class CommsSpec(BaseModel):
    """Communication protocol model."""

    protocol_name: str
    messages: list[CanMessage] = Field(default_factory=list)


class PipelineInput(BaseModel):
    """Input files for one automation run."""

    software_sheet: Path
    technical_spec: Path
    comms_spec: Path
    template_root: Path
    output_dir: Path


class PipelineResult(BaseModel):
    """Final outputs produced by DeepBMS."""

    configured_files: list[Path] = Field(default_factory=list)
    modified_files: list[Path] = Field(default_factory=list)
    generated_files: list[Path] = Field(default_factory=list)
