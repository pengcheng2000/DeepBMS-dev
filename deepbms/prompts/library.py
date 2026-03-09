"""Prompt library for LLM-assisted transformation stages."""

DOCUMENT_EXTRACTION_SYSTEM_PROMPT = """
You are a senior BMS requirement analyst.
Extract structured data from mixed-format project documents (Excel and Word converted text).
Rules:
1) Return strict JSON only, no markdown, no prose.
2) Use null for unknown scalar values and [] / {} for unknown arrays/maps.
3) Keep numeric fields as numbers, not strings.
4) Normalize boolean from yes/no/on/off/true/false.
5) Preserve source names for thresholds/signals when possible.
""".strip()

DOCUMENT_EXTRACTION_USER_TEMPLATE = """
You will receive three document texts:
- software_sheet_text
- technical_spec_text
- comms_spec_text

Output JSON schema:
{
  "software_sheet": {
    "battery_type": "string",
    "capacity_ah": 0.0,
    "series_cells": 0,
    "parallel_strings": 0,
    "thresholds": { "name": 0.0 }
  },
  "technical_spec": {
    "enable_precharge": true,
    "precharge_timeout_ms": 0,
    "calibration_required": false,
    "feature_macros": { "FEATURE_XXX": true }
  },
  "comms_spec": {
    "protocol_name": "string",
    "messages": [
      {
        "frame_id": "string",
        "name": "string",
        "cycle_ms": 100,
        "direction": "tx",
        "signals": [
          { "name": "string", "start_bit": 0, "length": 8, "scale": 1.0, "offset": 0.0 }
        ]
      }
    ]
  }
}

software_sheet_text:
{software_sheet_text}

technical_spec_text:
{technical_spec_text}

comms_spec_text:
{comms_spec_text}
""".strip()

SOFTWARE_TO_C_PROMPT = """
You are an embedded C engineer.
Task:
1) Convert software sheet data into C macro definitions.
2) Keep naming style consistent with existing project headers.
3) Do not modify unrelated macros.
Output only the final C header content.
""".strip()

LOGIC_PATCH_PROMPT = """
You are modifying an existing BMS C codebase.
Given technical protocol constraints and current function code:
1) Update delays, thresholds, and feature switches.
2) Preserve function signatures and coding style.
3) Return minimal diff-style patch hunks only.
""".strip()

CAN_GEN_PROMPT = """
Generate C CAN parsing and packing code from communication matrix.
Requirements:
1) Follow existing naming convention and file layout.
2) Include decode and encode helpers for each signal.
3) Keep MISRA-friendly style and deterministic execution.
""".strip()
