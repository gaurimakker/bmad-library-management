"""
print_prompts.py - BMAD Prompt Printer

Prints the exact prompt for each agent so you can paste it into Claude Desktop,
run the agent manually, then save the response into outputs/.

Usage:
    python3 print_prompts.py                  # print all four agents
    python3 print_prompts.py --agent ba       # Business Analyst only
    python3 print_prompts.py --agent architect
    python3 print_prompts.py --agent developer
    python3 print_prompts.py --agent qa
"""

import argparse
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ROOT = Path(__file__).parent
AGENTS_DIR = ROOT / "agents"
OUTPUTS_DIR = ROOT / "outputs"

# ---------------------------------------------------------------------------
# Requirement — same string used by workflow_runner.py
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

# ---------------------------------------------------------------------------
# Pipeline definition
# ---------------------------------------------------------------------------

PIPELINE = [
    {
        "key": "ba",
        "name": "Business Analyst Agent",
        "agent_file": AGENTS_DIR / "business-analyst-agent.md",
        "output_file": OUTPUTS_DIR / "functional-spec.md",
        "input_file": None,
        "input_label": "Requirement (hardcoded in print_prompts.py)",
    },
    {
        "key": "architect",
        "name": "Architect Agent",
        "agent_file": AGENTS_DIR / "architect-agent.md",
        "output_file": OUTPUTS_DIR / "technical-design.md",
        "input_file": OUTPUTS_DIR / "functional-spec.md",
        "input_label": "outputs/functional-spec.md",
    },
    {
        "key": "developer",
        "name": "Developer Agent",
        "agent_file": AGENTS_DIR / "developer-agent.md",
        "output_file": OUTPUTS_DIR / "src" / "library.py",
        "input_file": OUTPUTS_DIR / "technical-design.md",
        "input_label": "outputs/technical-design.md",
    },
    {
        "key": "qa",
        "name": "QA Agent",
        "agent_file": AGENTS_DIR / "qa-agent.md",
        "output_file": OUTPUTS_DIR / "tests" / "test_library.py",
        "input_file": OUTPUTS_DIR / "src" / "library.py",
        "input_label": "outputs/src/library.py",
    },
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

DIVIDER = "=" * 60

def read_file(path: Path) -> str:
    return path.read_text()


def print_prompt(step: dict) -> None:
    name = step["name"]
    agent_file = step["agent_file"]
    input_file = step["input_file"]
    output_file = step["output_file"]
    input_label = step["input_label"]

    # Resolve input content
    if input_file is None:
        input_content = REQUIREMENT.strip()
    else:
        if not input_file.exists():
            print(DIVIDER)
            print(f"AGENT: {name}")
            print(DIVIDER)
            print(f"  SKIPPED — input file not found: {input_file.relative_to(ROOT)}")
            print(f"  Run the previous agent first and save its output there.")
            print()
            return
        input_content = read_file(input_file).strip()

    system_prompt = read_file(agent_file).strip()

    # Build the full paste-ready block
    full_prompt = (
        f"{system_prompt}\n\n"
        f"Requirement / Input:\n\n"
        f"{input_content}"
    )

    print(DIVIDER)
    print(f"AGENT:       {name}")
    print(f"INPUT:       {input_label}")
    print(f"SAVE OUTPUT: {output_file.relative_to(ROOT)}")
    print(DIVIDER)
    print()
    print(">>> PASTE THIS ENTIRE BLOCK INTO CLAUDE DESKTOP <<<")
    print()
    print(full_prompt)
    print()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Print BMAD agent prompts for manual execution in Claude Desktop."
    )
    parser.add_argument(
        "--agent",
        choices=["ba", "architect", "developer", "qa"],
        help="Print prompt for a single agent only.",
    )
    args = parser.parse_args()

    if args.agent:
        steps = [s for s in PIPELINE if s["key"] == args.agent]
    else:
        steps = PIPELINE

    for step in steps:
        print_prompt(step)

    if not args.agent:
        print(DIVIDER)
        print("Workflow order: ba -> architect -> developer -> qa")
        print("Save each Claude response before printing the next prompt.")
        print(DIVIDER)


if __name__ == "__main__":
    main()
