"""Create the student notebook by emptying code cells not tagged ``keep``."""

from pathlib import Path

import nbformat

directory = Path(__file__).parent

notebook = nbformat.read(directory / "plasmapy-tutorial-completed.ipynb", as_version=4)

for cell in notebook.cells:
    if cell.cell_type == "code":
        cell.outputs = []
        cell.execution_count = None
        if "keep" not in cell.metadata.get("tags", []):
            cell.source = ""

nbformat.write(notebook, directory / "plasmapy-tutorial.ipynb")
