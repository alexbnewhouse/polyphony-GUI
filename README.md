# Polyphony GUI

A web-based graphical interface for [Polyphony](../polyphony/), the AI-assisted qualitative data analysis tool. Designed for social scientists who prefer a point-and-click interface over the command line.

## Quick Start

```bash
cd polyphony-GUI
./run.sh
```

Then open **http://localhost:8501** in your browser.

## Requirements

- Python 3.10+
- The `polyphony` package (sibling directory `../polyphony/`)
- `streamlit` and `plotly` (installed automatically by `run.sh`)
- An LLM provider: [Ollama](https://ollama.ai) (local), OpenAI API key, or Anthropic API key

## Pages

| Page | Purpose |
|------|---------|
| **Home** | Overview and project selector |
| **Projects** | Create and manage QDA projects |
| **Import Data** | Upload documents and segment them |
| **Codebook** | Build and manage your coding scheme |
| **Calibrate** | Align AI coders before full coding |
| **Code Data** | Run independent coding on the full corpus |
| **IRR Dashboard** | Measure inter-rater reliability |
| **Discuss** | Resolve disagreements and write memos |
| **Analysis** | Code frequencies, saturation, themes |
| **Export** | Download results and replication packages |

## Workflow

1. **Create a project** — name it, choose your methodology, configure AI coders
2. **Import data** — upload .txt, .docx, .csv, .json, or image files
3. **Build codebook** — use AI induction to generate codes, then review and edit
4. **Calibrate** — run a calibration round; aim for Krippendorff's α ≥ 0.80
5. **Code** — let both AI coders independently process the full corpus
6. **Check IRR** — measure agreement; go back to calibrate if needed
7. **Discuss** — resolve flagged cases and document your decisions as memos
8. **Analyze** — explore frequencies, saturation, and themes
9. **Export** — download a full replication package for publication

## Configuration

Set environment variables before running:

```bash
# For Ollama (default, runs locally):
export POLYPHONY_OLLAMA_HOST="http://localhost:11434"

# For OpenAI:
export OPENAI_API_KEY="sk-..."

# For Anthropic:
export ANTHROPIC_API_KEY="sk-ant-..."

# Custom projects directory (default: ~/.polyphony/projects/):
export POLYPHONY_PROJECTS_DIR="/path/to/projects"
```

## Manual Install

```bash
pip3 install streamlit plotly
pip3 install -e ../polyphony
streamlit run app.py
```
