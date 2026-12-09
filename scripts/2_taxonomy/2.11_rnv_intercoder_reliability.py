"""
Intercoder reliability of the human annotations.

  python scripts/2_taxonomy/2.11_rnv_intercoder_reliability.py

Every annotator gets the same interface (the same 300 paths, same order, same suggestions), so the annotations can be
compared. Reads the CSVs the annotators downloaded from the interface, <ANNOTATION_ROOT>/annotation/testval/*.csv
(one file per annotator; the `annotator` column holds the name), and writes
results/02_taxonomy/reports/intercoder_reliability.json with:

  - Krippendorff's alpha (nominal; paths with at least two labels), overall and per platform
  - Cohen's kappa and the percentage of agreement for every pair of annotators

Paths that an annotator left without a label are skipped for that annotator. Labels are the label ids of the page.
"""

import glob
import itertools
import json
import os
from collections import Counter

import pandas as pd

# PYTHONPATH is the repo root (set by the launcher)
from src import config


def krippendorff_alpha(units):
    """Nominal alpha. units: list of lists of labels (one list per path, one label per annotator who labelled it)."""
    units = [u for u in units if len(u) >= 2]
    n = sum(len(u) for u in units)
    if n <= 1:
        return None
    observed = sum(sum(1 for a, b in itertools.permutations(u, 2) if a != b) / (len(u) - 1) for u in units)
    totals = Counter(label for u in units for label in u)
    expected = sum(totals[a] * totals[b] for a, b in itertools.permutations(totals, 2)) / (n - 1)
    return None if expected == 0 else round(1 - observed / expected, 4)


def cohen_kappa(a, b):
    n = len(a)
    if n == 0:
        return None, None
    agree = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    chance = sum(ca[k] * cb[k] for k in ca) / n ** 2
    return (None if chance == 1 else round((agree - chance) / (1 - chance), 4)), round(agree, 4)


def main():
    config.require("ANNOTATION_ROOT")
    files = sorted(glob.glob(os.path.join(config.annotation_dir("testval"), "*.csv")))
    if len(files) < 2:
        raise SystemExit(f"need the CSVs of at least two annotators in {config.annotation_dir('testval')}, found {len(files)}")
    ann = pd.concat([pd.read_csv(f, dtype=str) for f in files])
    ann = ann[ann["label_id"].notna() & (ann["label_id"].str.strip() != "")]
    ann["platform"] = ann["platform"].str.lower()
    ann["key"] = ann["platform"] + ":" + ann["path"]
    if ann.duplicated(["annotator", "key"]).any():
        raise SystemExit("an annotator has two rows for the same path: check the files")
    coders = sorted(ann["annotator"].unique())
    print(f"{len(coders)} annotators: {', '.join(coders)}; {ann['key'].nunique()} paths with a label")

    def alpha(rows):
        return krippendorff_alpha([list(g["label_id"]) for _, g in rows.groupby("key")])

    result = {"annotators": coders, "alpha": alpha(ann),
              "alpha_per_platform": {p: alpha(g) for p, g in ann.groupby("platform")}, "pairs": {}}
    for a, b in itertools.combinations(coders, 2):
        both = ann[ann["annotator"] == a].merge(ann[ann["annotator"] == b], on="key", suffixes=("_a", "_b"))
        kappa, agree = cohen_kappa(list(both["label_id_a"]), list(both["label_id_b"]))
        result["pairs"][f"{a} / {b}"] = {"n": len(both), "kappa": kappa, "agreement": agree}
        print(f"{a} / {b}: n={len(both)} kappa={kappa} agreement={agree}")
    print("Krippendorff's alpha:", result["alpha"], result["alpha_per_platform"])

    os.makedirs(config.REPORT_DIR, exist_ok=True)
    out = os.path.join(config.REPORT_DIR, "intercoder_reliability.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print("wrote", out)


if __name__ == "__main__":
    main()
