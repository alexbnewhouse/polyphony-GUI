"""
polyphony_gui.components
========================
Shared UI components used across all pages — primarily the sidebar project
selector and page guard clause.  Import these instead of copy-pasting the
20-line sidebar block into every page.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))
from polyphony_gui.db import list_projects, load_project


def render_sidebar() -> None:
    """Render the standard Polyphony sidebar with the active-project selector.

    Call this once near the top of every page, inside ``with st.sidebar:`` is
    NOT required — this function opens its own sidebar context internally.
    """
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
            if current not in slugs:
                current = slugs[0]

            selected = st.selectbox(
                "Active Project",
                options=slugs,
                format_func=lambda s: names.get(s, s),
                index=slugs.index(current) if current in slugs else 0,
                key="sidebar_project_select",
            )
            if selected != st.session_state.get("active_project_slug"):
                st.session_state.active_project_slug = selected
                st.session_state.active_project_db = db_paths[selected]
                st.session_state.active_project = load_project(db_paths[selected])
                st.rerun()

            # Ensure session state is always populated even on first load
            if st.session_state.get("active_project_slug") and not st.session_state.get("active_project"):
                slug = st.session_state.active_project_slug
                if slug in db_paths:
                    st.session_state.active_project_db = db_paths[slug]
                    st.session_state.active_project = load_project(db_paths[slug])
        else:
            st.info("No projects yet. Go to **Projects** to create one.")

        st.divider()
        st.caption("Navigate using the pages in the sidebar.")


def require_project() -> tuple[dict, str, int]:
    """Guard: stop execution if no project is active.

    Returns ``(project_row, db_path, project_id)`` when a project is active.
    Calls ``st.stop()`` otherwise, so the caller never needs to check.
    """
    project = st.session_state.get("active_project")
    db_path = st.session_state.get("active_project_db")
    if not project or not db_path:
        st.warning("Please select or create a project first.")
        st.stop()
    return project, str(db_path), int(project["id"])
