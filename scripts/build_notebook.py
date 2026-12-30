"""Generate the Kaggle notebook from the project sources, so the notebook never holds a second copy of the logic.

Usage: python scripts/build_notebook.py [--run]
  --run  also execute the code cells here and check the exported model matches web/model.json
"""

import json
import sys
from pathlib import Path

import nbformat
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK = ROOT / "notebooks" / "petfinder-cost-gap.ipynb"
EXPORT_DIR = "web_export"


def source(relative_path):
    """A project file as notebook code: no intra-project imports, no command-line entry point."""
    lines = (ROOT / relative_path).read_text(encoding="utf-8").split('if __name__ == "__main__":')[0].splitlines()
    return "\n".join(line for line in lines if not line.startswith("from petfund")).strip()


CELLS = [
    ("md", """# Sponsor the pets that will wait longest

**PetFinder.my - AI Fur Good.** A fundraising system needs to know where money is needed. This notebook trains the model behind our demo: it estimates how long a new listing will wait for adoption, and turns that wait into a **cost gap** a donor can sponsor.

`cost gap = expected days until adoption x the shelter's daily upkeep cost`

Everything here runs on the historical adoption dataset shipped with the competition. Nothing is read from the PetFinder.my site or app. The notebook is generated from the project repository (`scripts/build_notebook.py`), so the code below is the code the demo uses."""),
    ("md", """## 1. From probabilities to money

The label `AdoptionSpeed` has five bands: same day, 1-7 days, 8-30 days, 31-90 days, and *not adopted after 100 days*. We use the midpoint of each band as its length in days.

The last band is censored: we only know the wait was at least 100 days. We count it as exactly 100. This **understates** the cost of the longest waits, so every gap shown in the demo is a floor, not a forecast of the full bill.

The daily upkeep cost is never a constant in the code. It is supplied by the shelter."""),
    ("code", source("src/petfund/need.py")),
    ("md", """## 2. Validation that does not flatter the model

One rescuer posts many listings, written the same way and adopted at a similar pace. If listings of one rescuer land on both sides of a split, the model is scored on habits it has already seen. Every number below comes from 5 folds in which **each rescuer is entirely in one fold**, which is the situation of the live system: a listing from someone the model has not met.

The score is log loss, because the product consumes the probabilities themselves, not a single predicted band."""),
    ("code", source("src/petfund/validation.py")),
    ("md", """## 3. The model

A multinomial logistic regression over what a rescuer types when posting: age, breed, colours, size, health, vaccination, fee, state, number of photos and videos, length of the description, whether the pet has a name. No image and no free-text model.

The choice is deliberate. The whole model is a small JSON file of coefficients that the website evaluates in the visitor's browser: no server, no paid API, no key to leak, and a hosting cost that does not grow with use. The cost of that choice is accuracy we leave on the table by not using trees or images; the validation below shows what the simple model does deliver."""),
    ("code", source("src/petfund/model.py")),
    ("md", "## 4. Data"),
    ("code", """from pathlib import Path

import pandas as pd

TRAIN_CSV = "petfinder-adoption-prediction/train/train.csv"
found = sorted(Path("/kaggle/input").glob(f"**/{TRAIN_CSV}")) or [Path("data") / TRAIN_CSV]
df = pd.read_csv(found[0])
print(found[0], df.shape)"""),
    ("md", """## 5. The floor: guessing from frequencies

Before any model, how well does one do by predicting the share of each band seen in the other folds, overall and separately for dogs and cats? A model that cannot beat this is not doing real work."""),
    ("code", source("scripts/baseline.py") + "\n\n\nbaseline_report(df)"),
    ("md", """## 6. Cross-validated model

For each regularisation strength: log loss overall and per fold, and the mean absolute error of expected days. Then, for the best one:

- **Calibration** of the probability of the last band, by decile of prediction. The product multiplies probabilities by money, so a predicted 30% must mean 30%.
- **Ranking**: among the 20% of listings the model considers most likely to stay past 100 days, how many really did. This is the list donors see first.

The regularisation strength is picked on these same folds, so the best score is slightly optimistic."""),
    ("code", source("scripts/train.py") + "\n\n\nbest_l2 = cv_report(df)"),
    ("md", """## 7. Export for the website

Fit on every row and write `model.json`, plus 50 test cases the JavaScript implementation must reproduce to 1e-9. The test listings are synthetic: every field is drawn independently, so no row of the dataset leaves this notebook."""),
    ("code", f'export(df, best_l2, Path("{EXPORT_DIR}"))'),
    ("md", """## 8. What this does not show

- The cost gap is a floor (section 1), and the daily cost is whatever the shelter declares.
- The data is historical and Malaysian. Adoption pace today, or elsewhere, may differ.
- Scores on published folds say how well the model orders and calibrates past listings. They do not show that sponsorship raises money; in the demo, donors, payments and sample pets are simulated and labelled as such.
- A prediction describes listings like this one, not the fate of an individual animal."""),
]


def build():
    # Kaggle executes through papermill, which refuses a notebook without a kernel name.
    kernel = {"name": "python3", "display_name": "Python 3", "language": "python"}
    notebook = nbformat.v4.new_notebook(metadata={"kernelspec": kernel})
    make = {"md": nbformat.v4.new_markdown_cell, "code": nbformat.v4.new_code_cell}
    notebook.cells = [make[kind](text) for kind, text in CELLS]
    NOTEBOOK.parent.mkdir(exist_ok=True)
    nbformat.write(notebook, NOTEBOOK)
    print(f"wrote {NOTEBOOK.relative_to(ROOT)} ({len(notebook.cells)} cells)")


def run():
    """Execute the code cells in one namespace, from the repo root, and compare the export with the site's model."""
    namespace = {"__name__": "__notebook__"}
    for kind, text in CELLS:
        if kind == "code":
            exec(compile(text, "<notebook cell>", "exec"), namespace)
    out = ROOT / EXPORT_DIR
    exported = json.loads((out / "model.json").read_text(encoding="utf-8"))
    shipped = json.loads((ROOT / "web" / "model.json").read_text(encoding="utf-8"))
    same = exported["inputs"] == shipped["inputs"] and np.allclose(exported["coef"], shipped["coef"], atol=1e-12)
    for path in (out / "model.json", out / "fixtures" / "parity.json"):
        path.unlink()
    (out / "fixtures").rmdir()
    out.rmdir()
    print("notebook export matches web/model.json:", same)
    return same


if __name__ == "__main__":
    build()
    if "--run" in sys.argv and not run():
        sys.exit(1)
