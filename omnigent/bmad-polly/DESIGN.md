# bmad-polly — design doc

Status: **built.** This document is the settled design from discussion;
`config.yaml` + `agents/*/config.yaml` in this folder are the built version
of it — see the header comment in `config.yaml` for the built entry point.

## What this is

`bmad-crew` runs the BMAD pipeline as a straight line: one specialist hands
off to the next, nobody checks anyone's work. `bmad-polly` is the same
pipeline with **independent checks fanned out after every document-
producing stage**, each check able to send bad work back to whoever
produced it — not just a linear pipe, a pipe with quality gates.

It does not replace `bmad-crew`. Both live side by side in
`LibraryManagement/omnigent/`, and both read the same `agents/*-agent.md`
files as their single source of truth.

## The team

**Reused as-is** (same configs as `bmad-crew`, same `agents/*-agent.md`
files): `business_analyst`, `architect`, `developer`, `qa`, `debug`.

**Reused from Phase 2:** `reviewer` (`bmad-reviewer`'s config), now
registered as a proper sub-agent instead of standalone.

**New:**
- `checker` — objective, non-judgment gate. Shell access, runs
  `python3 -m py_compile` / `pytest` for real, reports raw pass/fail.
- `legal` — reads whatever artifact it's given and flags compliance
  concerns appropriate to *that artifact's kind*: hardcoded secrets/PII in
  code, unvalidated patron-data-handling claims in specs/design docs,
  third-party license references anywhere. Judgment call, like `reviewer`.

## The flow

```
Business Analyst -> functional-spec.md
   |-> reviewer + legal, IN PARALLEL, against functional-spec.md
   |     any FAIL -> ONE combined revision dispatch back to
   |     business_analyst (all findings bundled into one message,
   |     not one re-dispatch per failing check) -> re-run only the
   |     check(s) that failed, once -> report final status either way

Architect -> technical-design.md   (same reviewer+legal pattern)

Developer -> library.py
   |-> reviewer + legal + checker, IN PARALLEL
   |     checker FAIL  -> dispatch `debug` (fixes runtime defects)
   |     reviewer/legal FAIL -> dispatch back to `developer` itself
   |         (role-conformance/compliance issues aren't debug's job)
   |     PRECEDENCE if both kinds fail at once: run the debug fix first
   |     (a non-compiling module makes reviewer/legal's findings moot
   |     anyway), THEN re-run reviewer/legal against the fixed version.
   |     Still capped at one revision pass per check.

QA -> test_library.py   (no check stage after QA — out of current scope,
                          same as bmad-crew; noted as an asymmetry, not
                          an oversight)
```

## The core rule: route the fix to whoever's actually responsible

| Failing check | Goes back to | Why |
|---|---|---|
| `checker` | `debug` | Runtime defect — Debug's literal job per `debug-agent.md`. |
| `reviewer` | the stage's own author (`business_analyst`/`architect`/`developer`) | Contract/scope-conformance issue — not a code bug, the artifact's author is the one who can actually fix it. |
| `legal` | same — the stage's own author | Compliance concern in *their* artifact, same reasoning. |

Never more than **one revision pass** per failing check, at any stage —
same philosophy as `bmad-crew`'s existing debug loop. If it's still
failing after the one retry, the final report says so honestly instead of
looping again.

## Why every stage, not just Developer

Originally scoped to check only Developer's output (matching Polly's own
"delegate coding work, review the diff" shape). Changed after the live
`bmad-reviewer` run against the Business Analyst's output caught real
scope creep (a Data Model section that belonged to the Architect) — proof
that checking earlier stages matters, not just the code. For a learning
project specifically, more checkpoints also means more chances to actually
observe the trigger -> revise -> re-check loop firing, which is the whole
point of building this.

## Folder shape (once built)

```
omnigent/bmad-polly/
├── DESIGN.md                  (this file)
├── config.yaml                (orchestrator — Polly-derived prompt)
└── agents/
    ├── business_analyst/      (same content as bmad-crew's)
    ├── architect/              (same content as bmad-crew's)
    ├── developer/               (same content as bmad-crew's)
    ├── qa/                       (same content as bmad-crew's)
    ├── debug/                     (same content as bmad-crew's)
    ├── reviewer/                   (bmad-reviewer's config, registered as a sub-agent)
    ├── legal/                       (new)
    └── checker/                      (new)
```

## Still open when we actually build

- Exact wording of the "combined revision" message format sent back to a
  stage's author (needs to carry: the original input, what they produced,
  and every failing check's findings — not just a bare "try again").
- Whether `legal`'s prompt needs stage-aware instructions (different things
  to look for in a spec vs. in code) or one general instruction that
  adapts on its own — leaning toward the latter to avoid duplicating logic,
  but worth deciding at build time.
- Invocation format for `bmad-polly` itself — presumably the same natural-
  language style as `bmad-crew` ("build a library management system"),
  not yet confirmed.
