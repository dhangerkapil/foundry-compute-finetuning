"""Verify the installed Jupyter kernel can import the local harness, offline."""
import json
from pathlib import Path

import nbformat
from nbclient import NotebookClient

notebook = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(
    "import json, sys\n"
    "from pathlib import Path\n"
    "from fsi_ft import __version__\n"
    "from fsi_ft.data import sft_record\n"
    "assert Path(sys.prefix).name == '.venv', 'Select the repository .venv kernel'\n"
    "assert sft_record('Fixture question', 'A')['messages'][-1]['content'] == 'A'\n"
    "print(json.dumps({'ok': True, 'kernel_python': sys.version.split()[0], 'fsi_ft': __version__}))"
)])
NotebookClient(notebook, timeout=120, kernel_name="python3").execute()
output = "".join(o.get("text", "") for o in notebook.cells[0].outputs if o.output_type == "stream")
receipt = json.loads(output)
Path("evidence/t1-notebook.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
print(output.strip())
