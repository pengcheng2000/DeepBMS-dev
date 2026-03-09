"""Prompt library for LLM-assisted transformation stages."""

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
