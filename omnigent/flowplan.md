Omnigent × BMAD: wrap the LibraryManagement agent pipeline in Omnigent
Context
LibraryManagement/ already runs a hand-rolled BMAD-style pipeline: workflow_runner.py reads each role's spec from agents/*.md (business-analyst, architect, developer, qa, debug — each a structured Role/Purpose/Responsibilities/Inputs/Outputs/Skills Used/Success Criteria doc), calls executors/gemini_executor.py in strict sequence with an isolation contract (each stage sees only the prior stage's output file), writes artifacts to outputs/, and scores each with DeepEval.

The ask is to reproduce and extend this using Omnigent (github.com/omnigent-ai/omnigent), a real open-source multi-agent meta-harness, whose two reference orchestrators are:

Debby — a brain that fans a question out to named plain sub-agents and shows their answers side by side.
Polly — a brain that plans, delegates coding work to sub-agents each in its own worktree, and routes results through an independent reviewer.
Both are just config.yaml (+ agents/<name>/config.yaml per declared sub-agent, + optional skills/). Confirmed schema (pulled from examples/debby and examples/polly in the real repo):

spec_version: 1
name: <agent-name>
description: <one-liner>
executor:
  type: omnigent
  config:
    harness: claude-sdk        # brain's model harness
os_env:                        # grants filesystem/shell tools
  type: caller_process
  cwd: .
  sandbox:
    type: none
guardrails:
  policies:
    blast_radius:              # standard safety policy Debby/Polly both use
      type: function
      on: [tool_call]
      function:
        path: omnigent.inner.nessie.policies.blast_radius
        arguments: { gate_pushes: false }
tools:
  agents: [name1, name2, ...]  # each resolves to agents/<name>/config.yaml
prompt: |
  <orchestrator system prompt: how/when to dispatch via sys_session_send,
   collect via sys_read_inbox, never busy-poll>
Each declared sub-agent under agents/<name>/config.yaml is itself a self-contained mini agent (same spec_version/executor/prompt shape).

Rather than duplicating the BMAD role text into new YAML, sub-agents will be given filesystem access (os_env) and instructed to sys_os_read the existing agents/*.md files at runtime — so LibraryManagement/agents/*.md stays the single source of truth for role definitions, and edits to those files automatically flow through to the Omnigent pipeline with no drift.

Build order (per your instructions): Agent 1 (BMAD-on-Debby) → Agent 2 (reviewer) → confirm both work → Phase 3 graduates to a Polly-style multi-agent workflow adding legal and checker.

All new files live under a new LibraryManagement/omnigent/ folder, alongside (not replacing) the existing Python engine. All omni run commands are meant to be invoked from inside LibraryManagement/ so the relative paths (agents/*.md, outputs/...) resolve the same way workflow_runner.py already does.

Phase 0 — Install & verify Omnigent
Prereqs already satisfied on this machine: Python 3.14.6, Node v26.3.0, tmux 3.7b, Homebrew.

brew install omnigent-ai/tap/omnigent
omni setup — configure a Claude-compatible provider (the wizard auto-detects existing credentials; this machine already runs Claude Code, so it likely finds a usable session/subscription without a new API key). Only claude-sdk harness is needed for our agents (unlike Debby's stock example, we don't need an OpenAI credential since none of our sub-agents use codex).
Sanity check with the stock example: omni debby (from anywhere) to confirm the install actually works before building on top of it.
Phase 1 — Agent 1: bmad-crew (Debby pattern applied to the BMAD agents)
LibraryManagement/omnigent/bmad-crew/:

config.yaml
agents/
  business_analyst/config.yaml
  architect/config.yaml
  developer/config.yaml
  qa/config.yaml
  debug/config.yaml
Top-level config.yaml: brain on claude-sdk, tools.agents lists the five names above, os_env with cwd: . (unsandboxed, same as Debby/Polly) so it can read/write outputs/. Prompt encodes the exact pipeline order and isolation contract from workflow.md/workflow_runner.py: Business Analyst → Architect → Developer → QA (Debug is available but only invoked if QA reports failures) — dispatched sequentially (unlike Debby's parallel fan-out, each stage here depends on the last), each sys_session_send passing ONLY the previous stage's output file content, writing every result to the same outputs/*.md / outputs/src/library.py / outputs/tests/test_library.py paths workflow_runner.py already uses — so this is a drop-in alternate execution engine for the same pipeline, not a parallel/competing directory structure.
Each agents/<name>/config.yaml: plain responder on claude-sdk, os_env granted so it can sys_os_read its own spec from ../../../agents/<role>-agent.md relative to LibraryManagement/ (i.e. the existing files — not copied), read whatever upstream artifact path it's told about, and write its output file. Prompt is thin: "read your role spec, read the given input path, produce exactly the Output(s) your spec lists, nothing else."
Phase 2 — Agent 2: bmad-reviewer
LibraryManagement/omnigent/bmad-reviewer/config.yaml (single agent, no sub-agents needed — modeled on Polly's purpose: "review" contract: judges, never edits).

os_env filesystem access to read both a role's spec file (agents/<role>-agent.md) and the artifact that role produced.
Prompt: parse every declared Input / Output / Skills Used / Success Criteria line from the spec as a checklist, check the artifact against each item explicitly, and return a structured verdict — PASS/FAIL per parameter, not just a vague opinion. This is the "checks the bmad agent on parameters and makes sure it works" piece, and gives a real quality gate the existing DeepEval AnswerRelevancyMetric check doesn't (that one only scores relevance, not conformance to the role's own contract).
Runnable standalone against any (role, artifact) pair, e.g. reviewing developer-agent.md against outputs/src/library.py.
Checkpoint: run both agents against the current outputs/ (already populated) and confirm bmad-reviewer produces a real PASS/FAIL report before moving to Phase 3.

Phase 3 — bmad-polly: full multi-agent workflow with legal + checker
LibraryManagement/omnigent/bmad-polly/:

config.yaml
agents/
  business_analyst/ , architect/ , developer/ , qa/ , debug/   (reused from Phase 1)
  reviewer/config.yaml     (Phase 2's agent, registered as a sub-agent)
  legal/config.yaml        (new)
  checker/config.yaml      (new)
checker: the objective, non-LLM-judgment gate — os_env with shell access, runs python3 -m py_compile outputs/src/library.py and PYTHONPATH=outputs/src pytest outputs/tests/test_library.py, reports the raw pass/fail + output. This is the automated counterpart to reviewer's judgment call (mirrors the README's own "Verifying the Workflow" section).
legal: reads every generated artifact (spec, design, code, tests) and flags compliance concerns relevant to a library system handling patron data — hardcoded secrets/PII in generated code, third-party license references, unvalidated data-handling claims in the spec. Reports findings, does not edit.
Orchestrator config.yaml (Polly-derived prompt): plans and delegates Business Analyst → Architect → Developer, then fans out reviewer + legal + checker in parallel against the Developer's output (they're independent), then QA, with a Debug-agent retry loop if checker reports a failing gate. Same sys_session_send/sys_read_inbox discipline as Debby/Polly — dispatch, end turn, let the inbox wake it, never busy-poll.
Verification
Phase 0: omni debby runs and responds — confirms install + credentials.
Phase 1: cd LibraryManagement && omni run omnigent/bmad-crew with a requirement prompt; confirm it (re)writes outputs/functional-spec.md, outputs/technical-design.md, outputs/src/library.py, outputs/tests/test_library.py in the same shape workflow_runner.py produces today.
Phase 2: omni run omnigent/bmad-reviewer pointed at developer-agent.md + outputs/src/library.py; confirm the report itemizes each Input/Output/Success-Criterion as pass or fail rather than a generic summary.
Phase 3: omni run omnigent/bmad-polly; confirm checker's report contains real py_compile/pytest output (not paraphrased), legal produces findings (or an explicit "none found"), and the final QA stage only proceeds after checker gates green — trigger a deliberate failure (e.g. break outputs/src/library.py syntax) to confirm the Debug retry loop actually fires.