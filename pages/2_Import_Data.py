"""
Polyphony GUI — Import Data
============================
Upload documents and segment them for coding.
"""

import sys
import tempfile
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))
from polyphony_gui.db import (
    list_projects,
    load_project,
    get_documents,
    get_segments_preview,
    update_project_status,
)

st.set_page_config(page_title="Import Data — Polyphony", page_icon="📄", layout="wide")

# ─── Sidebar ──────────────────────────────────────────────────────────────────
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

# ─── Guard ────────────────────────────────────────────────────────────────────
if not st.session_state.get("active_project"):
    st.warning("Please select or create a project first.")
    st.stop()

p = st.session_state.active_project
db_path = st.session_state.active_project_db
project_id = p["id"]
project_dir = Path(db_path).parent

# ─── Page ─────────────────────────────────────────────────────────────────────
st.title("📄 Import Data")
st.markdown(f"**Project:** {p['name']}")

# ── Existing documents ────────────────────────────────────────────────────────
docs = get_documents(db_path, project_id)
if docs:
    st.markdown(f"### Corpus ({len(docs)} document{'s' if len(docs) != 1 else ''})")

    import pandas as pd
    df = pd.DataFrame([{
        "Filename": d["filename"],
        "Type": d.get("media_type", "text").title(),
        "Segments": d.get("segment_count", "—"),
        "Words": d.get("word_count") or "—",
        "Imported": (d.get("created_at") or "")[:16],
    } for d in docs])
    st.dataframe(df, use_container_width=True, hide_index=True)

    with st.expander("Preview first 20 segments"):
        segs = get_segments_preview(db_path, project_id, limit=20)
        for s in segs:
            txt = s.get("text", "")
            if s.get("media_type") == "image":
                st.markdown(f"**📷 {s['filename']}** — Image segment")
            else:
                preview = (txt[:200] + "…") if len(txt) > 200 else txt
                st.markdown(f"**{s['filename']}** › Segment {s['segment_index'] + 1}")
                st.caption(preview)
            st.divider()

    st.divider()

# ── Upload form ───────────────────────────────────────────────────────────────
st.markdown("### Upload Documents")
st.markdown(
    "Supported formats: **plain text** (.txt), **Word** (.docx), **CSV**, **JSON**, "
    "and **images** (.png, .jpg, etc.)"
)

with st.form("import_form"):
    uploaded_files = st.file_uploader(
        "Choose files to upload",
        accept_multiple_files=True,
        type=["txt", "md", "docx", "csv", "json", "png", "jpg", "jpeg", "gif", "webp", "bmp"],
        help="You can select multiple files at once.",
    )

    st.markdown("**Segmentation Strategy**")
    st.caption(
        "Segments are the units that get coded. Choose how to split your documents."
    )
    strategy_choice = st.radio(
        "Split documents into segments by:",
        options=["paragraph", "sentence", "manual", "fixed"],
        format_func=lambda x: {
            "paragraph": "Paragraph — split on blank lines (recommended for interview transcripts)",
            "sentence": "Sentence — split on sentence boundaries (good for short responses)",
            "manual": "Manual — each file is one segment (good for short documents)",
            "fixed": "Fixed window — split into fixed-size word chunks",
        }[x],
        index=0,
        label_visibility="collapsed",
    )

    window_size = None
    if strategy_choice == "fixed":
        window_size = st.number_input("Words per window", min_value=10, max_value=1000, value=100)

    content_col = st.text_input(
        "CSV content column name",
        value="content",
        help="For CSV files: which column contains the text to be coded?",
    )

    submitted = st.form_submit_button("Import Files", type="primary")

if submitted:
    if not uploaded_files:
        st.error("Please select at least one file to import.")
    else:
        strategy = strategy_choice
        if strategy == "fixed" and window_size:
            strategy = f"fixed:{window_size}"

        # Write uploaded files to a temp directory and call import_documents
        from polyphony.db.connection import connect
        from polyphony.io.importers import import_documents

        conn = connect(Path(db_path))

        temp_paths = []
        with tempfile.TemporaryDirectory() as tmpdir:
            for uf in uploaded_files:
                dest = Path(tmpdir) / uf.name
                dest.write_bytes(uf.read())
                temp_paths.append(dest)

            progress_bar = st.progress(0, text="Importing files…")
            try:
                result = import_documents(
                    conn=conn,
                    project_id=project_id,
                    paths=temp_paths,
                    segment_strategy=strategy,
                    content_col=content_col,
                    project_dir=project_dir,
                )
                conn.commit()
                progress_bar.progress(100, text="Done!")

                total_docs = result.get("total_docs", 0)
                total_segs = result.get("total_segments", 0)
                skipped = result.get("skipped", [])

                st.success(
                    f"Imported **{total_docs}** document(s) → **{total_segs}** segments."
                )
                if skipped:
                    st.warning(f"Skipped {len(skipped)} file(s): {', '.join(skipped)}")

                update_project_status(db_path, project_id, "importing")
                st.rerun()
            except Exception as e:
                st.error(f"Import failed: {e}")
            finally:
                conn.close()

# ── Guidance ──────────────────────────────────────────────────────────────────
with st.expander("ℹ️ Tips for importing data"):
    st.markdown("""
**Interview transcripts (.txt):**
Use paragraph segmentation. Each paragraph becomes a segment.

**Survey responses (.csv):**
Make sure the column containing responses is named `content` (or specify its name above).
Use sentence or paragraph segmentation.

**Word documents (.docx):**
Polyphony extracts all text from the document. Use paragraph segmentation.

**Images:**
Each image is treated as one segment. The AI will analyze the visual content.

**Large corpora:**
If you have many files, import them in batches. Polyphony deduplicates by content hash,
so re-importing the same file is safe.
""")
