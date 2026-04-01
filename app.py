"""
Polyphony GUI — Home
====================
Welcome screen, project selector, and workflow overview.
"""

import sys
from pathlib import Path

import streamlit as st

# Make sure the polyphony package is importable
_POLY_PATH = Path(__file__).parent.parent / "polyphony"
if str(_POLY_PATH) not in sys.path:
    sys.path.insert(0, str(_POLY_PATH))

sys.path.insert(0, str(Path(__file__).parent))
from polyphony_gui.db import list_projects, load_project

# ─── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Polyphony — Qualitative Analysis",
    page_icon="🎼",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Session state defaults ───────────────────────────────────────────────────
if "active_project_slug" not in st.session_state:
    st.session_state.active_project_slug = None
if "active_project_db" not in st.session_state:
    st.session_state.active_project_db = None
if "active_project" not in st.session_state:
    st.session_state.active_project = None

# ─── Sidebar: project selector ────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎼 Polyphony")
    st.caption("AI-assisted qualitative data analysis")
    st.divider()

    projects = list_projects()

    if projects:
        slugs = [p["slug"] for p in projects]
        names = {p["slug"]: p["name"] for p in projects}
        db_paths = {p["slug"]: p["db_path"] for p in projects}

        current_slug = st.session_state.active_project_slug
        if current_slug not in slugs:
            current_slug = slugs[0]

        selected = st.selectbox(
            "Active Project",
            options=slugs,
            format_func=lambda s: names.get(s, s),
            index=slugs.index(current_slug) if current_slug in slugs else 0,
            key="sidebar_project_select",
        )
        if selected != st.session_state.active_project_slug:
            st.session_state.active_project_slug = selected
            st.session_state.active_project_db = db_paths[selected]
            st.session_state.active_project = load_project(db_paths[selected])
            st.rerun()

        if st.session_state.active_project_slug and not st.session_state.active_project_db:
            st.session_state.active_project_db = db_paths.get(st.session_state.active_project_slug)
            st.session_state.active_project = load_project(st.session_state.active_project_db)

    else:
        st.info("No projects yet. Go to **Projects** to create one.")

    st.divider()
    st.caption("Navigate using the pages in the sidebar.")

# ─── Main content ─────────────────────────────────────────────────────────────
st.title("🎼 Polyphony")
st.subheader("AI-Assisted Qualitative Data Analysis")

st.markdown("""
Polyphony lets you conduct rigorous qualitative research using AI language models as independent
coders — replicating the methodological standards of multi-researcher studies, without needing a
full team.
""")

# Workflow overview cards
st.markdown("### How it works")

STEPS = [
    ("📁", "1. Create Project", "Set your research questions, methodology, and AI model preferences."),
    ("📄", "2. Import Data", "Upload interview transcripts, survey responses, documents, or images."),
    ("🏷️", "3. Build Codebook", "Let the AI suggest codes from your data, then review and refine them."),
    ("⚖️", "4. Calibrate", "Run a calibration round so both AI coders agree on how to apply codes."),
    ("🤖", "5. Code Data", "Both AI coders independently code every segment of your corpus."),
    ("📊", "6. Check Agreement", "Measure inter-rater reliability (Krippendorff's α, Cohen's κ)."),
    ("💬", "7. Resolve Disagreements", "Review cases where coders disagreed and make final decisions."),
    ("🔍", "8. Analyze", "Explore code frequencies, saturation, and emerging themes."),
    ("📦", "9. Export", "Download your codebook, coded data, and a full replication package."),
]

cols = st.columns(3)
for i, (icon, title, desc) in enumerate(STEPS):
    with cols[i % 3]:
        with st.container(border=True):
            st.markdown(f"**{icon} {title}**")
            st.caption(desc)

st.divider()

# Active project summary
if st.session_state.active_project:
    p = st.session_state.active_project
    import json

    rqs = json.loads(p.get("research_questions") or "[]")

    st.markdown(f"### Current Project: {p['name']}")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Methodology", p["methodology"].replace("_", " ").title())
    with col2:
        STATUS_LABELS = {
            "setup": "⚙️ Setup",
            "importing": "📄 Importing Data",
            "inducing": "🏷️ Building Codebook",
            "calibrating": "⚖️ Calibrating",
            "coding": "🤖 Coding",
            "irr": "📊 Checking Agreement",
            "discussing": "💬 Resolving",
            "analyzing": "🔍 Analyzing",
            "done": "✅ Complete",
        }
        label = STATUS_LABELS.get(p["status"], p["status"])
        st.metric("Status", label)
    with col3:
        db_path = st.session_state.active_project_db
        if db_path:
            from polyphony_gui.db import get_project_stats
            stats = get_project_stats(db_path, p["id"])
            st.metric("Documents", stats["documents"])

    if rqs:
        with st.expander("Research Questions"):
            for i, q in enumerate(rqs, 1):
                st.write(f"**RQ{i}:** {q}")

    st.markdown("Use the **sidebar** to navigate to each step of the workflow.")
else:
    st.info("👈 Select or create a project using the **Projects** page to get started.")

st.divider()
st.caption(
    "Polyphony is open-source software for qualitative data analysis. "
    "All data is stored locally on your machine."
)
