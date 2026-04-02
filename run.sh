#!/bin/bash
# Launch the Polyphony GUI
# Usage: ./run.sh [--port 8501]

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Ensure polyphony package is installed
if ! python3 -c "import polyphony" 2>/dev/null; then
    echo "Installing polyphony package..."
    pip3 install -e "../polyphony" -q
fi

# Ensure GUI dependencies are installed
pip3 install -r requirements.txt -q

echo ""
echo "Starting Polyphony GUI..."
echo "Open your browser at: http://localhost:8501"
echo ""

python3 -m streamlit run app.py "$@"
