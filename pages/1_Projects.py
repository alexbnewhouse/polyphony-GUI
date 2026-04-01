"""
Polyphony GUI — Projects
========================
Create and manage QDA projects.
"""

import json
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))
from polyphony_gui.db import (
    list_projects,
    load_project,
    create_project,
    get_project_stats,
    get_project_db,
)

st.set_page_config(page_title="Projects — Polyphony", page_icon="📁", layout="wide")

# ─── Sidebar: project selector mirror ────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎼 Polyphony")
    st.caption("AI-assisted qualitative data analysis")
    st.divider()
    projects = list_projects()
    if projects:
        slugs = [p["slug"] for p in projects]
        names = {p["slug"]: p["name"] for p in projects}
        db_paths = {p["slug"]: p["db_path"] for p in projects}
        current = st.session_state.get("active_project_slug")
        if current not in slugs and slugs:
            current = slugs[0]
        selected = st.selectbox(
            "Active Project",
            options=slugs,
            format_func=lambda s: names.get(s, s),
            index=slugs.index(current) if current in slugs else 0,
        )
        if selected != st.session_state.get("active_project_slug"):
            st.session_state.active_project_slug = selected
            st.session_state.active_project_db = db_paths[selected]
            st.session_state.active_project = load_project(db_paths[selected])
            st.rerun()

# ─── Page ─────────────────────────────────────────────────────────────────────
st.title("📁 Projects")

tab_list, tab_new = st.tabs(["My Projects", "Create New Project"])

# ── Tab: list ─────────────────────────────────────────────────────────────────
with tab_list:
    projects = list_projects()
    if not projects:
        st.info("No projects found. Use the **Create New Project** tab to get started.")
    else:
        for p in projects:
            db = p["db_path"]
            stats = get_project_stats(db, p["id"])
            rqs = json.loads(p.get("research_questions") or "[]")

            STATUS_COLORS = {
                "setup": "🔵",
                "importing": "🟡",
                "inducing": "🟡",
                "calibrating": "🟠",
                "coding": "🟠",
                "irr": "🟠",
                "discussing": "🟠",
                "analyzing": "🟢",
                "done": "✅",
            }
            icon = STATUS_COLORS.get(p["status"], "⚪")

            with st.expander(f"{icon} **{p['name']}** — {p['methodology'].replace('_', ' ').title()}", expanded=False):
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Documents", stats["documents"])
                c2.metric("Segments", stats["segments"])
                c3.metric("Codes", stats["codes"])
                c4.metric("Status", p["status"].title())

                if rqs:
                    st.markdown("**Research Questions:**")
                    for i, q in enumerate(rqs, 1):
                        st.write(f"  {i}. {q}")

                if st.button(f"Set as Active Project", key=f"activate_{p['slug']}"):
                    st.session_state.active_project_slug = p["slug"]
                    st.session_state.active_project_db = db
                    st.session_state.active_project = load_project(db)
                    st.success(f"'{p['name']}' is now the active project.")
                    st.rerun()

# ── Tab: create ───────────────────────────────────────────────────────────────
with tab_new:
    st.markdown("### Create a New Project")
    st.markdown(
        "Fill in the details below. You can always add or edit research questions later."
    )

    with st.form("new_project_form", clear_on_submit=False):
        name = st.text_input(
            "Project Name *",
            placeholder="e.g. Housing Precarity Study 2026",
            help="A short, descriptive name for your project.",
        )
        description = st.text_area(
            "Description",
            placeholder="Brief summary of what this project is about.",
            height=80,
        )
        methodology = st.selectbox(
            "Methodology *",
            options=["grounded_theory", "thematic_analysis", "content_analysis"],
            format_func=lambda x: {
                "grounded_theory": "Grounded Theory — inductive, theory-building from data",
                "thematic_analysis": "Thematic Analysis — identify patterns and themes",
                "content_analysis": "Content Analysis — systematic, often deductive coding",
            }[x],
            help="Choose the QDA approach that matches your research design.",
        )

        st.markdown("**Research Questions** (add up to 5)")
        rqs = []
        for i in range(1, 6):
            q = st.text_input(f"RQ {i}", key=f"rq_{i}", placeholder=f"Research question {i} (optional)")
            if q.strip():
                rqs.append(q.strip())

        st.divider()
        st.markdown("**AI Coder Settings**")
        st.caption(
            "Polyphony uses two independent AI coders. You can use the same model with "
            "different seeds for reproducibility, or different models for diversity."
        )

        PROVIDER_HELP = {
            "ollama": "Ollama — run models locally on your computer (free, private)",
            "openai": "OpenAI — use GPT-4o via the cloud (requires API key)",
            "anthropic": "Anthropic — use Claude via the cloud (requires API key)",
        }

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**Coder A**")
            provider_a = st.selectbox(
                "Provider A",
                options=["ollama", "openai", "anthropic"],
                format_func=lambda x: PROVIDER_HELP[x],
                key="provider_a",
            )
            model_a = st.text_input(
                "Model A",
                value="llama3.1:8b" if provider_a == "ollama" else ("gpt-4o" if provider_a == "openai" else "claude-sonnet-4-5-20250514"),
                help="Model name (e.g. llama3.1:8b, gpt-4o, claude-sonnet-4-5-20250514)",
                key="model_a",
            )
            seed_a = st.number_input("Seed A", value=42, min_value=0, max_value=99999, key="seed_a",
                                     help="Random seed — ensures reproducible results.")

        with col_b:
            st.markdown("**Coder B**")
            provider_b = st.selectbox(
                "Provider B",
                options=["ollama", "openai", "anthropic"],
                format_func=lambda x: PROVIDER_HELP[x],
                key="provider_b",
            )
            model_b = st.text_input(
                "Model B",
                value="llama3.1:8b" if provider_b == "ollama" else ("gpt-4o" if provider_b == "openai" else "claude-sonnet-4-5-20250514"),
                key="model_b",
            )
            seed_b = st.number_input("Seed B", value=137, min_value=0, max_value=99999, key="seed_b",
                                     help="Use a different seed than Coder A for independent variation.")

        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=1.0,
            value=0.1,
            step=0.05,
            help="Lower = more deterministic and reproducible. Higher = more creative. "
                 "For qualitative coding, 0.0–0.2 is recommended.",
        )

        submitted = st.form_submit_button("Create Project", type="primary")

    if submitted:
        if not name.strip():
            st.error("Please enter a project name.")
        elif not rqs:
            st.warning("No research questions entered. You can add them later from the project settings.")
            # still create the project
            try:
                p = create_project(
                    name=name.strip(),
                    description=description.strip(),
                    methodology=methodology,
                    research_questions=rqs,
                    model_a=model_a.strip(),
                    model_b=model_b.strip(),
                    provider_a=provider_a,
                    provider_b=provider_b,
                    seed_a=int(seed_a),
                    seed_b=int(seed_b),
                    temperature=float(temperature),
                )
                db = str(get_project_db(p["slug"]))
                st.session_state.active_project_slug = p["slug"]
                st.session_state.active_project_db = db
                st.session_state.active_project = p
                st.success(f"Project **{p['name']}** created! Navigate to **Import Data** to add documents.")
                st.rerun()
            except ValueError as e:
                st.error(str(e))
        else:
            try:
                p = create_project(
                    name=name.strip(),
                    description=description.strip(),
                    methodology=methodology,
                    research_questions=rqs,
                    model_a=model_a.strip(),
                    model_b=model_b.strip(),
                    provider_a=provider_a,
                    provider_b=provider_b,
                    seed_a=int(seed_a),
                    seed_b=int(seed_b),
                    temperature=float(temperature),
                )
                db = str(get_project_db(p["slug"]))
                st.session_state.active_project_slug = p["slug"]
                st.session_state.active_project_db = db
                st.session_state.active_project = p
                st.success(f"Project **{p['name']}** created! Navigate to **Import Data** to add documents.")
                st.rerun()
            except ValueError as e:
                st.error(str(e))
