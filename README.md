# Library Management System — BMAD Workflow

A sequential multi-agent pipeline that generates a Library Management System
from a single requirement string, following the BMAD methodology (Business
Analyst → Architect → Developer → QA).

I'd read about multi-agent pipelines but every example I found either
hand-waved the handoffs between agents or let each agent see everything,
which felt like it defeated the point. I wanted to know what actually
happens if an agent can *only* see the previous stage's output — no original
requirement, no memory of earlier artifacts — so I built this to find out.
It started as a much smaller exercise on a student-management spec before I
rebuilt it properly here with real scoring and a dashboard.

## Pipeline

```
Requirement
  -> Business Analyst Agent  -> outputs/functional-spec.md
  -> Architect Agent         -> outputs/technical-design.md
  -> Developer Agent         -> outputs/src/library.py
  -> QA Agent                -> outputs/tests/test_library.py
```

Each agent receives **only** the artifact produced by the previous step.
No agent has access to the original requirement or any earlier artifact.

## Quick Start (Simulation Mode)

Simulation mode runs the full pipeline with placeholder outputs.
No API key or external tools required.

```bash
python3 workflow_runner.py
```

Outputs are written to `outputs/`.

## Connecting Real Execution (Claude Code CLI)

When you are ready to replace simulation with real LLM execution:

### Step 1 — Install Claude Code

```bash
npm install -g @anthropic-ai/claude-code
claude login
```

### Step 2 — Create the Claude CLI executor

Create `executors/claude_cli.py` with the following content:

```python
import subprocess
from pathlib import Path

def execute(system_prompt: str, user_message: str, output_file: Path) -> str:
    full_prompt = f"{system_prompt}\n\n{user_message}"
    result = subprocess.run(
        ["claude", "-p", full_prompt],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"claude CLI error:\n{result.stderr}")
    return result.stdout
```

### Step 3 — Swap the executor in workflow_runner.py

Change line 28 from:

```python
from executors.simulation import execute
```

to:

```python
from executors.claude_cli import execute
```

### Step 4 — Run

```bash
python3 workflow_runner.py
```

The pipeline runs identically — same sequencing, same file I/O, same
isolation contract — but each agent step is now a real Claude Code call
using your claude.ai session. No API key or credits required.

There's a second real executor already wired in: `executors/gemini_executor.py`
calls the Gemini API directly. Swap it in the same way, by changing the
import at the top of `workflow_runner.py`.

## DeepEval Scoring + Dashboard

`ENABLE_EVALUATION = True` in `workflow_runner.py` runs every stage's output
through DeepEval's `AnswerRelevancyMetric` right after it's generated
(`executors/evaluations/evaluator.py`), scoring it against the input it was
given. Evaluations are content-hashed and cached to `outputs/eval_cache.json`
so re-running the pipeline doesn't re-spend a rate-limited judge-model quota
on a stage that already passed.

```bash
pip install deepeval streamlit google-genai
echo "GEMINI_API_KEY=your-key-here" >> .env

streamlit run dashboard.py
```

The dashboard runs the pipeline one agent at a time and shows status, score,
the evaluation reasoning, and the generated artifact for each stage — click
"Run Next Agent" to advance.

## Running Agents Manually

If you'd rather not wire up an API key at all, `print_prompts.py` prints
each agent's full prompt (role definition + upstream artifact) so you can
paste it straight into Claude Desktop and save the response into `outputs/`
by hand:

```bash
python3 print_prompts.py --agent ba
```

## Rebuilding it on Omnigent

`workflow_runner.py` is a hand-rolled pipeline I wrote myself. Once it
worked, I wanted to see what the same pipeline looked like on top of
[Omnigent](https://github.com/omnigent-ai/omnigent), a real multi-agent
meta-harness, instead — partly to learn the tool, partly because a
hand-rolled orchestrator can't easily do the thing I built next (independent
review agents that can send work back). Everything below lives in
`omnigent/`, run from inside `LibraryManagement/` with `omni run <path>`,
and all of it still reads role definitions from the same `agents/*.md`
files — no duplication, no drift between the two engines.

I built it in three steps, each one still there and still runnable:

1. **`omnigent/bmad-crew/`** — the same BA → Architect → Developer → QA
   pipeline as `workflow_runner.py`, just dispatched through Omnigent's
   "Debby" pattern (a brain that hands work to named sub-agents) instead of
   my own Python loop. Straight-line, no checks — a 1:1 port, meant to prove
   the isolation contract survives the move before I changed anything.
2. **`omnigent/bmad-reviewer/`** — a standalone agent that checks one BMAD
   role's actual output against that role's own declared contract
   (Inputs/Outputs/Skills Used/Success Criteria in `agents/*-agent.md`) and
   reports scope creep — e.g. catching a functional spec that snuck in a
   full data model, which is the Architect's job, not the Business
   Analyst's. It only reports; it never edits. Running it standalone against
   the Business Analyst's real output is what surfaced that exact scope-creep
   case, which is why every stage gets checked in the next step, not just
   the code.
3. **`omnigent/bmad-polly/`** — the full pipeline again, this time on
   Omnigent's "Polly" pattern: `reviewer` (from step 2) plus a new `legal`
   agent (compliance/PII scan) fan out after every document-producing stage,
   and a new `checker` agent actually runs `py_compile`/`pytest` after the
   Developer stage — no LLM judgment, just real pass/fail. A failing
   `checker` routes to `debug`; a failing `reviewer`/`legal` routes back to
   whoever wrote that artifact, since a scope or compliance issue isn't
   Debug's job to fix. Capped at one revision pass per check, same as the
   base pipeline's own debug loop — if it's still failing after that, the
   report says so honestly instead of looping forever.

`omnigent/bmad-polly/DESIGN.md` has the fuller reasoning (in particular, why
checking every stage beat my original plan of only checking the Developer's
code). `omnigent/with-langfuse.sh` is optional — source it before `omni run`
if you want traces exported to Langfuse; nothing above needs it.

## Project Structure

```
LibraryManagement/
├── workflow_runner.py          # Orchestrator — runs the pipeline
├── dashboard.py                 # Streamlit UI: pipeline progress + DeepEval scores
├── print_prompts.py             # Prints agent prompts for manual/Claude Desktop use
├── executors/
│   ├── __init__.py
│   ├── simulation.py           # Placeholder executor (active by default)
│   ├── gemini_executor.py      # Real generation via the Gemini API
│   └── evaluations/
│       └── evaluator.py        # DeepEval scoring + disk cache
├── agents/
│   ├── business-analyst-agent.md
│   ├── architect-agent.md
│   ├── developer-agent.md
│   ├── qa-agent.md
│   └── debug-agent.md
├── omnigent/
│   ├── bmad-crew/              # Same pipeline, run through Omnigent (Debby pattern)
│   ├── bmad-reviewer/          # Standalone agent: checks one role's output against its own spec
│   ├── bmad-polly/             # Full pipeline again, with reviewer + legal + checker gates
│   ├── flowplan.md             # Build plan this was implemented from
│   └── with-langfuse.sh        # Optional: source before `omni run` for tracing
├── outputs/                    # Generated by the pipeline (git-ignored)
│   ├── functional-spec.md
│   ├── technical-design.md
│   ├── src/
│   │   └── library.py
│   └── tests/
│       └── test_library.py
├── src/
│   └── library.py              # Hand-crafted original (unchanged)
├── tests/
│   └── test_library.py         # Hand-crafted original (unchanged)
└── README.md
```

## Verifying the Workflow

After running in simulation mode:

```bash
# All four output files exist and are non-empty
ls -lh outputs/ outputs/src/ outputs/tests/

# Generated code is valid Python
python3 -m py_compile outputs/src/library.py && echo "Syntax OK"

# Generated tests pass against generated code
PYTHONPATH=outputs python3 -m pytest outputs/tests/test_library.py -v
```

## Rough edges / what I'd do differently

- Only `AnswerRelevancyMetric` is wired into the DeepEval scoring. It tells
  you the output is relevant to the input, not that it's *correct* —
  `FaithfulnessMetric` would catch an Architect stage that quietly
  contradicts the spec it was handed, which relevancy alone won't.
- The isolation contract is enforced by convention (each executor is just
  never given anything but the previous artifact), not by anything that
  would fail loudly if I broke it later by passing extra context in by
  accident. A stricter version would validate that at the orchestrator level.
- Evaluation is per-agent-step. I never got to scoring the whole pipeline
  end-to-end as a single trace, which would catch drift that only shows up
  after two or three handoffs compound.
- `workflow_runner.py` and the three `omnigent/bmad-*` variants are now
  four separate ways of running a version of this pipeline, built at
  different points and never consolidated. They all still work, but
  maintaining that many orchestrators for one pipeline is exactly the kind
  of duplication I'd clean up first if I kept building on this — probably
  by retiring `workflow_runner.py` in favor of `bmad-polly` once I trust it
  as much as the original.
