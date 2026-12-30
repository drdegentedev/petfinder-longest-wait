import json
from pathlib import Path

NOTEBOOK = Path(__file__).resolve().parent.parent / "notebooks" / "petfinder-cost-gap.ipynb"


def test_generated_notebook_names_its_kernel():
    # Kaggle runs notebooks through papermill, which refuses one without a kernel name.
    metadata = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["metadata"]
    assert metadata["kernelspec"]["name"] == "python3"
