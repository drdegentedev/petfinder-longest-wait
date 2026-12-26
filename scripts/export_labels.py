"""Write the id -> name tables the listing form needs to web/labels.json.

Usage: python scripts/export_labels.py [DATA_DIR] [WEB_DIR]
"""

import json
import sys
from pathlib import Path

import pandas as pd


def main(data_dir, web_dir):
    breeds = pd.read_csv(data_dir / "BreedLabels.csv")
    colors = pd.read_csv(data_dir / "ColorLabels.csv")
    states = pd.read_csv(data_dir / "StateLabels.csv")
    labels = {
        "breeds": [{"id": int(b.BreedID), "type": int(b.Type), "name": b.BreedName} for b in breeds.itertuples()],
        "colors": [{"id": int(c.ColorID), "name": c.ColorName} for c in colors.itertuples()],
        "states": [{"id": int(s.StateID), "name": s.StateName} for s in states.itertuples()],
    }
    (web_dir / "labels.json").write_text(json.dumps(labels, ensure_ascii=False), encoding="utf-8")
    print({k: len(v) for k, v in labels.items()})


if __name__ == "__main__":
    args = sys.argv[1:]
    main(Path(args[0] if args else "data/petfinder-adoption-prediction"), Path(args[1] if len(args) > 1 else "web"))
