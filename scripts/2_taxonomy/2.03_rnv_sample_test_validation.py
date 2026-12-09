"""
Draw the sample to annotate (test and validation together), then split the annotations.

  python scripts/2_taxonomy/2.03_rnv_sample_test_validation.py draw [--force]    # 1. before annotating
  python scripts/2_taxonomy/2.03_rnv_sample_test_validation.py split             # 2. after annotating

draw:  TEST_N + VALIDATION_N (60 + 240 = 300) unique paths in total are sampled at random from the CLEAN paths of the merged
structures (<ROOT_DIR>/<DATA_DIR>/00_ingest/006_cleaned_structures: run `make clean_paths`, ingest 0.04, first),
after removing the smoke sample (2.00) and the annotation examples (2.08), so these never share a path. The column is
called final_path, but it holds the clean path (no wrapper folders, no part numbers). The 300 are shared out over the
platforms in proportion to (number of clean paths) ** BALANCE_POWER (default 0.5, the square root: more data, more cases,
but the small platforms are not left with a handful; 1 = proportional, 0 = equal; at least 1 each; no YouTube). There is
ONE sample (for facebook and instagram half of it, DIVERSE_SHARE, is chosen dissimilar, as for the smoke sample: all pairs
with cosine similarity below SMOKE_MAX_SIM; the `selection` column says which; EMBEDDING_MODEL is needed): the model runs on it, the annotators all get it (2.09, platforms mixed, as in annotation_interface_smoke.html),
and test and validation are only split afterwards. Writes, per platform:

  <ANNOTATION_ROOT>/sample/testval/<platform>/<platform>_testval.csv     column final_path

split: after the annotation, reads the CSVs that the annotators downloaded from the interface
(<ANNOTATION_ROOT>/annotation/testval/*.csv), splits the annotated paths of every platform at random (seed SEED) into
test (TEST_N / (TEST_N + VALIDATION_N) of them) and validation, and writes, per split and platform,
<ANNOTATION_ROOT>/annotation/<split>/<platform>/<platform>_<split>_annotated.xlsx (columns final_path, the label column
and the annotator). All rows of a path go to the same split. 2.06 reads these.

Existing files are not overwritten by draw unless --force is given, because re-sampling would no longer match
annotations already made.
"""
import argparse
import glob
import os

import pandas as pd

# PYTHONPATH is the repo root (set by the launcher)
from src import config
from src.inference.similarity import select_below, select_diverse
from src.ingest.cleanedPaths import read_clean_paths


def read_paths(pattern):
    paths = set()
    for f in sorted(glob.glob(pattern)):
        paths |= set(pd.read_csv(f, dtype=str)["final_path"].dropna())
    return paths


def sample_file(split, platform):
    return os.path.join(config.sample_dir(split), platform, f"{platform}_{split}.csv")


def allocate(total, weights):
    """Split `total` over the keys of `weights` in proportion to the weights (largest remainder), every key >= 1."""
    wsum = sum(weights.values())
    exact = {k: total * w / wsum for k, w in weights.items()}
    out = {k: max(1, int(v)) for k, v in exact.items()}
    by_rest = sorted(exact, key=lambda k: exact[k] - int(exact[k]), reverse=True)
    while sum(out.values()) < total:
        out[by_rest[sum(out.values()) % len(by_rest)]] += 1
    while sum(out.values()) > total:
        out[max(out, key=out.get)] -= 1
    return out


def pick_diverse(model, candidates, k, platform):
    """k paths that are dissimilar (cosine similarity below SMOKE_MAX_SIM), as for the smoke sample (2.00)."""
    pool = pd.Series(candidates).sample(n=min(config.SMOKE_POOL, len(candidates)), random_state=config.SEED).tolist()
    emb = model.encode(pool, batch_size=128, show_progress_bar=False)
    try:
        idx, _ = select_diverse(emb, k, config.SMOKE_MAX_SIM, seed=config.SEED)
    except ValueError:      # no k paths that are all dissimilar: take as many as there are, the rest becomes random
        idx, _ = select_below(emb, k, config.SMOKE_MAX_SIM, seed=config.SEED)
        print(f"[WARNING] {platform}: only {len(idx)} of {k} paths with cosine similarity below "
              f"{config.SMOKE_MAX_SIM}; the rest is drawn at random", flush=True)
    return [pool[i] for i in idx]


def draw(force):
    total = config.TEST_N + config.VALIDATION_N
    platforms = config.ANNOTATION_PLATFORMS
    clean, taken = {}, {}
    for platform in platforms:
        clean[platform] = set(read_clean_paths(platform))
        taken[platform] = read_paths(os.path.join(config.sample_dir("smoke"), platform, "*.csv"))
        # annotation examples (2.08) are shown to the annotators, so they must not be annotated themselves
        taken[platform] |= read_paths(os.path.join(config.sample_dir("examples"), platform, "*.csv"))
        if not taken[platform]:
            print(f"[WARNING] {platform}: no smoke sample found, run 2.00 first")
    candidates = {p: sorted(clean[p] - taken[p]) for p in platforms}

    # more data, more cases, but evened out: the paths are shared out in proportion to (number of clean paths) ** BALANCE_POWER
    n_platform = allocate(total, {p: len(clean[p]) ** config.BALANCE_POWER for p in platforms})
    for p in platforms:
        if len(candidates[p]) < n_platform[p]:
            raise SystemExit(f"{p}: {len(candidates[p])} candidate paths, need {n_platform[p]}")

    targets = [sample_file("testval", p) for p in platforms]
    existing = [f for f in targets if os.path.exists(f)]
    if existing and not force:
        raise SystemExit(f"already exists ({existing[0]}, ...); use --force to re-sample")

    model = None
    for platform in platforms:
        n = n_platform[platform]
        diverse = []
        if platform in config.DIVERSE_PLATFORMS:
            if model is None:
                from sentence_transformers import SentenceTransformer   # heavy, only needed here
                model = SentenceTransformer(config.require("EMBEDDING_MODEL"))
            diverse = pick_diverse(model, candidates[platform], round(n * config.DIVERSE_SHARE), platform)
        rest = sorted(set(candidates[platform]) - set(diverse))
        random_part = pd.Series(rest).sample(n=n - len(diverse), random_state=config.SEED).tolist()
        drawn = diverse + random_part
        assert not taken[platform] & set(drawn), f"{platform}: smoke paths drawn"

        f = sample_file("testval", platform)
        os.makedirs(os.path.dirname(f), exist_ok=True)
        pd.DataFrame({"final_path": drawn, "selection": ["diverse"] * len(diverse) + ["random"] * len(random_part)}
                     ).to_csv(f, index=False)
        print(f"{platform}: {len(clean[platform])} clean paths, {len(taken[platform])} excluded -> "
              f"{len(drawn)} to annotate ({len(diverse)} diverse, {len(random_part)} random) -> {f}")
    print(f"total {sum(n_platform.values())} paths")
    print("all paths to annotate:", os.path.join(config.sample_dir("testval"), "<platform>", "<platform>_testval.csv"))


def split():
    """Split the annotations downloaded from the interface into a file per split and platform."""
    files = sorted(glob.glob(os.path.join(config.annotation_dir("testval"), "*.csv")))
    if not files:
        raise SystemExit(f"no annotation CSVs in {config.annotation_dir('testval')}: put the files the annotators "
                         "downloaded from the interface there")
    ann = pd.concat([pd.read_csv(f, dtype=str).assign(file=os.path.basename(f)) for f in files])
    ann = ann[ann["label"].notna() & (ann["label"].str.strip() != "")]
    ann["platform"] = ann["platform"].str.lower()
    print(f"{len(ann)} annotated paths in {len(files)} file(s)")
    share = config.TEST_N / (config.TEST_N + config.VALIDATION_N)
    for platform in config.ANNOTATION_PLATFORMS:
        mine = ann[ann["platform"] == platform]
        # random split of the paths of this platform (seed SEED), so all annotators' rows of a path stay together
        paths = pd.Series(sorted(mine["path"].unique())).sample(frac=1, random_state=config.SEED).tolist()
        n_test = round(len(paths) * share)
        chosen = {"test": set(paths[:n_test]), "validation": set(paths[n_test:])}
        for s_, part_paths in chosen.items():
            part = mine[mine["path"].isin(part_paths)]
            out = os.path.join(config.annotation_dir(s_), platform, f"{platform}_{s_}_annotated.xlsx")
            os.makedirs(os.path.dirname(out), exist_ok=True)
            pd.DataFrame({"final_path": part["path"], config.LABEL_COL: part["label"],
                          "annotator": part["annotator"]}).to_excel(out, index=False)
            print(f"{platform}: {s_:10s} {len(part_paths)} paths, {len(part)} annotations -> {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=["draw", "split"])
    parser.add_argument("--force", action="store_true", help="draw: overwrite existing files")
    args = parser.parse_args()

    config.require("ROOT_DIR", "DATA_DIR")
    draw(args.force) if args.step == "draw" else split()


if __name__ == "__main__":
    main()
