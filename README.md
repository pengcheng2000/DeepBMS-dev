# DeepBMS

DeepBMS is an AI-agent framework for automating BMS software development from requirement documents.

## Features

- Polished interactive CLI (`typer` + `rich`)
- Document parsing for software sheets and Word protocols
- Template-based C code parameter injection
- Logic adaptation workflow for feature switches and state-machine knobs
- Communication protocol code generation (CAN)
- Agent orchestration with explicit stage outputs

## Install uv

macOS / Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Verify:

```bash
uv --version
```

## Quick Start

Use `uv` to prepare the environment, then run `deepbms` directly.

```bash
cd DeepBMS
uv sync --no-editable
source .venv/bin/activate
python -c "import deepbms; print(deepbms.__version__)"
deepbms --help
```

## CLI Usage

Configure LLM first (required):

```bash
deepbms llm --api-key "sk-..." --model "gpt-4.1-mini"
```

Run full pipeline (non-interactive):

```bash
deepbms run \
  --software-sheet ./input/software_sheet.xlsx \
  --technical-spec ./input/technical_protocol.docx \
  --comms-spec ./input/comms_matrix.xlsx \
  --template-root ./templates \
  --output-dir ./build_out
```

Interactive shell (Claude-code style, concise and command-driven):

```bash
deepbms shell
```

Show help:

```bash
deepbms --help
deepbms run --help
```

## Interactive Shell Commands

Inside `deepbms shell`, use:

- `/set software <path>`
- `/set technical <path>`
- `/set comms <path>`
- `/set template <path>`
- `/set output <path>`
- `/llm show`
- `/llm key <token>`
- `/llm model <name>`
- `/llm base <url>`
- `/show`
- `/dry-run`
- `/edit`
- `/history [n]`
- `/run`
- `/help`
- `/exit`

## Input Documents

DeepBMS now uses an LLM-first parser. Excel/Word are converted into text snapshots, then the model extracts structured JSON for:
- software sheet
- technical logic spec
- communication matrix

Document extraction is executed through `AutoGen` (`pyautogen`) with your configured OpenAI-compatible model endpoint.

### 1) Software Sheet (`.xlsx`)

Expected key-value rows in first two columns:

- `battery_type`: e.g. `LFP`, `NMC`
- `capacity_ah`: numeric
- `series_cells`: integer
- `parallel_strings`: integer

Optional threshold table in columns C-D:

- Column C: threshold name
- Column D: threshold value

### 2) Technical Protocol (`.docx`)

Current parser expects simple key lines in paragraphs:

- `enable_precharge=false`
- `precharge_timeout_ms=5000`
- `calibration=true`

### 3) Communication Protocol (`.xlsx`)

Expected matrix columns from row 2:

1. `frame_id`
2. `msg_name`
3. `cycle_ms`
4. `direction` (`tx` / `rx`)
5. `sig_name`
6. `start_bit`
7. `length`
8. `scale`
9. `offset`

## Output

After a run, DeepBMS writes:

- `Source/ProjectCfg/Inc/DeepBms_AutoConfig.h` (base battery and threshold config)
- `Source/ProjectCfg/Inc/DeepBms_LogicFlags.h` (logic switches and timing constants)
- `Source/Services/CommuSrv/Can/DeepBms_CanAuto.c` (generated CAN parse skeleton)

## End-to-End Example

```bash
mkdir -p input templates/generic_base
# Put your .xlsx/.docx files into ./input first.
source .venv/bin/activate
deepbms run \
  --software-sheet ./input/software_sheet.xlsx \
  --technical-spec ./input/technical_protocol.docx \
  --comms-spec ./input/comms_matrix.xlsx \
  --template-root ./templates \
  --output-dir ./build_out
```

## Troubleshooting

If `deepbms shell` fails with `ModuleNotFoundError: No module named 'deepbms'`, run:

```bash
uv sync --no-editable
source .venv/bin/activate
deepbms --help
```

Temporary fallback (from project root):

```bash
python -m deepbms.cli shell
```

If you see `Missing LLM API key`, configure it first:

```bash
deepbms llm --api-key "sk-..."
```

## Project Layout

- `deepbms/cli.py`: CLI entrypoint and user workflows
- `deepbms/agents/orchestrator.py`: Main pipeline coordinator
- `deepbms/parsers/`: Excel/Word parsers
- `deepbms/template/`: Template selection and parameter injection
- `deepbms/logic/`: Logic adaptation layer
- `deepbms/comms/`: Communication code generation
- `deepbms/prompts/`: Prompt library for LLM-driven transformations
- `assets/logo/`: Color and monochrome logo drafts
