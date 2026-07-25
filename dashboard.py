import streamlit as st
from pathlib import Path

from workflow_runner import run_step, PIPELINE

AGENT_NAMES = [step["name"] for step in PIPELINE]

# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="BMAD Workflow Dashboard",
    page_icon="🤖",
    layout="wide"
)

# --------------------------------------------------
# Title
# --------------------------------------------------

st.title("🤖 BMAD Workflow Dashboard")

st.markdown(
    """
Run the BMAD multi-agent workflow and inspect the generated artifacts
along with their DeepEval evaluation results.
"""
)

# --------------------------------------------------
# Requirement
# --------------------------------------------------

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

st.subheader("📋 Project Requirement")

st.text_area(
    "Requirement",
    REQUIREMENT,
    height=220,
    disabled=True
)

st.divider()

# --------------------------------------------------
# Helpers
# --------------------------------------------------

STAGE_ICON = {"waiting": "⏳ Waiting...", "up_next": "⏳ Up next", "done": "✅ Done"}


def render_agent_card(result: dict) -> None:
    with st.container(border=True):

        st.subheader(result["agent"])

        col1, col2 = st.columns([1, 1])

        # ---------------- Status ----------------

        with col1:
            st.success(f"Status: {result['status']}")

        # ---------------- Score ----------------

        with col2:
            if result["score"] is not None:
                st.metric(label="⭐ DeepEval Score", value=f"{result['score']:.2f}")
            else:
                st.warning("⚠ Evaluation Failed")

        # ---------------- Reason ----------------

        if result["reason"]:
            with st.expander("📝 Evaluation Details"):
                st.write(result["reason"])

        # ---------------- Artifact ----------------

        artifact = Path(result["artifact"])

        if artifact.exists():
            with st.expander(f"📄 View {artifact.name}"):
                if artifact.suffix == ".py":
                    st.code(artifact.read_text(), language="python")
                else:
                    st.markdown(artifact.read_text())
        else:
            st.warning(f"⚠ Artifact not found: {artifact.name}")


# --------------------------------------------------
# Pipeline state
#
# Agents are run one at a time (not all four per click) since DeepEval
# calls the free-tier Gemini API, which has a small daily quota. Results
# already collected in this session are kept in st.session_state so the
# board and cards persist across reruns.
# --------------------------------------------------

if "eval_results" not in st.session_state:
    st.session_state.eval_results = []

next_index = len(st.session_state.eval_results)

st.subheader("⚙️ Pipeline Progress")

with st.container(border=True):
    for i, name in enumerate(AGENT_NAMES):
        if i < next_index:
            state = "done"
        elif i == next_index:
            state = "up_next"
        else:
            state = "waiting"
        st.markdown(f"**{name}** — {STAGE_ICON[state]}")

st.divider()

col_run, col_reset = st.columns([2, 1])

with col_run:
    if next_index < len(PIPELINE):
        run_clicked = st.button(
            f"▶ Run Next Agent: {AGENT_NAMES[next_index]}", type="primary"
        )
    else:
        st.success("✅ All agents completed")
        run_clicked = False

with col_reset:
    if st.button("🔄 Restart Workflow"):
        st.session_state.eval_results = []
        st.rerun()

if run_clicked:
    with st.spinner(f"Running {AGENT_NAMES[next_index]}..."):
        try:
            result = run_step(next_index, REQUIREMENT)
            st.session_state.eval_results.append(result)
        except Exception as e:
            st.error(f"{AGENT_NAMES[next_index]} failed: {e}")
    st.rerun()

# --------------------------------------------------
# Results
# --------------------------------------------------

if st.session_state.eval_results:
    st.divider()

    st.header("📊 Workflow Results")

    for result in st.session_state.eval_results:
        render_agent_card(result)