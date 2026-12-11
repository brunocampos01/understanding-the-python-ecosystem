#!/bin/bash
set -euo pipefail
# Description:   Create a requirements file from notebooks
# Author:        brunocampos01
# Usage:         ./create_requirements_from_notebook.sh [NOTEBOOKS_DIR]
# Input:         a folder with .ipynb files (default: notebooks)
# Output:        requirements.txt in the current folder
# ----------------------------------- #

NOTEBOOKS_DIR="${1:-notebooks}"

if [ ! -d "$NOTEBOOKS_DIR" ]; then
    echo "Error: Directory '$NOTEBOOKS_DIR' not found."
    exit 1
fi

command -v jupyter >/dev/null 2>&1 || { echo "Error: jupyter is not installed."; exit 1; }
command -v pipreqs >/dev/null 2>&1 || { echo "Error: pipreqs is not installed."; exit 1; }

shopt -s nullglob
notebooks=("$NOTEBOOKS_DIR"/*.ipynb)
if [ ${#notebooks[@]} -eq 0 ]; then
    echo "Error: no .ipynb files in '$NOTEBOOKS_DIR'."
    exit 1
fi

# Convert the notebooks in a temporary folder, so the .py files that
# already exist in NOTEBOOKS_DIR are never overwritten or deleted.
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

# Convert files .ipynb to python
jupyter nbconvert --to python --output-dir "$TMP_DIR" "${notebooks[@]}"

# Generate requirements
pipreqs "$TMP_DIR" --force --savepath requirements.txt

# Show requirements
echo -e "Requirements for this project:\n"
cat requirements.txt
