"""
BMAD Workflow Runner - Library Management System

Sequential agent pipeline:

  Requirement
    -> Business Analyst Agent  -> outputs/functional-spec.md
    -> Architect Agent         -> outputs/technical-design.md
    -> Developer Agent         -> outputs/src/library.py
    -> QA Agent                -> outputs/tests/test_library.py

Each agent receives only the artifact produced by the previous step.
The executor is the only component that changes between simulation and
real execution. See executors/ for available executors.

Usage:
    python3 workflow_runner.py
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Executor selection
#
# Swap this import to change the execution engine.
#
# Simulation (static placeholder output, no API calls):
#     from executors.simulation import execute
#
# Gemini (real LLM generation, same GEMINI_API_KEY used for evaluation):
#     from executors.gemini_executor import execute
# ---------------------------------------------------------------------------

from executors.gemini_executor import execute
from executors.evaluations.evaluator import evaluate_with_cache

# Toggle DeepEval on/off
ENABLE_EVALUATION = True

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ROOT = Path(__file__).parent
AGENTS_DIR = ROOT / "agents"
OUTPUTS_DIR = ROOT / "outputs"

# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

PIPELINE = [
    {
        "name": "Business Analyst Agent",
        "agent_file": AGENTS_DIR / "business-analyst-agent.md",
        "output_file": OUTPUTS_DIR / "functional-spec.md",
    },
    {
        "name": "Architect Agent",
        "agent_file": AGENTS_DIR / "architect-agent.md",
        "output_file": OUTPUTS_DIR / "technical-design.md",
        "input_file": OUTPUTS_DIR / "functional-spec.md",
    },
    {
        "name": "Developer Agent",
        "agent_file": AGENTS_DIR / "developer-agent.md",
        "output_file": OUTPUTS_DIR / "src" / "library.py",
        "input_file": OUTPUTS_DIR / "technical-design.md",
    },
    {
        "name": "QA Agent",
        "agent_file": AGENTS_DIR / "qa-agent.md",
        "output_file": OUTPUTS_DIR / "tests" / "test_library.py",
        "input_file": OUTPUTS_DIR / "src" / "library.py",
    },
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def read_file(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Expected file not found: {path}")
    return path.read_text()


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    print(f"    Written -> {path.relative_to(ROOT)}")


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def run_step(step_index: int, requirement: str) -> dict:
    """
    Run a single pipeline stage and return its structured result.

    Every stage after the first reads its input straight from the previous
    stage's output file on disk, so any stage can be (re)run on its own as
    long as its upstream artifact already exists. This lets a caller (e.g.
    a UI) advance the pipeline one agent at a time instead of always
    running the full sequence.
    """
    step = PIPELINE[step_index]
    name = step["name"]
    agent_file = step["agent_file"]
    output_file = step["output_file"]

    print(f"\n[{name}]")

    system_prompt = read_file(agent_file)

    current_input = read_file(step["input_file"]) if "input_file" in step else requirement
    user_message = f"Requirement / Input:\n\n{current_input}"

    print("    Executing...")
    output = execute(system_prompt, user_message, output_file)

    write_file(output_file, output)

    score = None
    reason = None

    if ENABLE_EVALUATION:
        print("    Evaluating...")
        try:
            evaluation = evaluate_with_cache(name, user_message, output)
            score = evaluation["score"]
            reason = evaluation["reason"]

        except Exception as e:
            reason = str(e)
            print(f"    Evaluation failed: {e}")

    return {
        "agent": name,
        "status": "Completed",
        "score": score,
        "reason": reason,
        "artifact": output_file,
    }


def run_workflow(requirement: str) -> list:
    """Run every pipeline stage in order and return a result per agent."""
    print("BMAD Workflow Runner")
    print("=" * 40)

    results = [run_step(i, requirement) for i in range(len(PIPELINE))]

    print("\n" + "=" * 40)
    print("Workflow complete.")
    print(f"Outputs written to: {OUTPUTS_DIR.relative_to(ROOT)}/")

    return results


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

REQUIREMENT = """
Build a Library Management System.

The system allows librarians to manage books and users to borrow and return books.

Core features required:
- Add a book (title, author, ISBN)
- View all books in inventory
- Borrow a book (marks it as unavailable)
- Return a book (marks it as available again)
- Remove a book from inventory
"""

if __name__ == "__main__":
    run_workflow(REQUIREMENT)