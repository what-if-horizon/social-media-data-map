"""
Clean the paths of the merged structures and of the catalogue (the largest donation).

Donations of one platform differ in wrapper folders (ig/, meta-2025-…/instagram-…/, takeout-…/) and in part
numbers of split files (posts_1.json, posts_2.json). This step removes exactly those two things (see
src/ingest/cleanPaths.py) and stores the result as a new column `clean_path` next to the original `final_path`.
Nothing is overwritten and `final_path` is never changed. This step comes BEFORE the sampling: the samplers (2.00, 2.03,
2.08) draw from the `clean_path` column of the cleaned structures (src/ingest/cleanedPaths.py).

  <DATA_DIR>/00_ingest/005_merged_structures/<platform>/*.csv     ->  006_cleaned_structures/<platform>/*.csv
  <DATA_DIR>/00_ingest/004_largest_donation/<platform>/*.csv      ->  006_cleaned_largest_donation/<platform>/*.csv

Paths in metadata files of the export (X: data/manifest.js) are removed earlier, in 0.01; this step stops if its
input still has them (then the input is older than 0.01, and the ingest has to be run again from 0.01).

The path standardisation (1.02) reads the cleaned files. Per platform this prints how many paths changed, how many
different paths now share one clean path, and how many paths that were not in the catalogue now are.
"""

import glob
import os

import pandas as pd

# PYTHONPATH is the repo root (set by the launcher)
from src import config
from src.ingest.cleanPaths import clean_path, drop_part_number, match_key, require_no_metadata, strip_wrappers


def clean_folder(src_root, dst_root, platform):
    """Clean every csv of src_root/platform; returns the concatenated cleaned data."""
    parts = []
    for f in sorted(glob.glob(os.path.join(src_root, platform, "*.csv"))):
        df = pd.read_csv(f, dtype=str)
        require_no_metadata(platform, df["final_path"].dropna(), f)
        df["clean_path"] = df["final_path"].map(lambda p: clean_path(p) if isinstance(p, str) else p)
        out = os.path.join(dst_root, platform, os.path.basename(f))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        df.to_csv(out, index=False)
        parts.append(df)
    # files of an earlier run that have no source any more (fewer chunks now) would be read as data: remove them
    written = {os.path.basename(f) for f in glob.glob(os.path.join(src_root, platform, "*.csv"))}
    for stale in glob.glob(os.path.join(dst_root, platform, "*.csv")):
        if os.path.basename(stale) not in written:
            os.remove(stale)
            print(f"removed {stale} (no source file)", flush=True)
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["final_path", "clean_path"])


def main():
    config.require("ROOT_DIR", "DATA_DIR")
    for platform in config.PLATFORMS:
        merged = clean_folder(config.MERGED_STRUCTURES_DIR, config.CLEANED_STRUCTURES_DIR, platform)
        cat = clean_folder(config.REF_DIR, config.CLEANED_CATALOGUE_DIR, platform)

        paths = merged["final_path"].dropna().drop_duplicates()
        wrapped = sum(strip_wrappers(p) != p.strip() for p in paths)
        parted = sum(drop_part_number(strip_wrappers(p)) != strip_wrappers(p) for p in paths)
        clean = paths.map(clean_path)
        shared = int(clean.duplicated(keep=False).sum())          # different paths that now share a clean path

        cat_raw = set(cat["final_path"].dropna())
        cat_keys = {match_key(x) for x in cat["clean_path"].dropna()}
        outside = [p for p in paths if p not in cat_raw]
        now_in = sum(match_key(clean_path(p)) in cat_keys for p in outside)
        cat_dupes = int(cat["clean_path"].dropna().duplicated().sum())

        print(f"{platform:10s} {len(paths):6d} paths | wrapper removed: {wrapped:5d} | part number dropped: {parted:5d} | "
              f"paths sharing a clean path: {shared:5d} | catalogue: {len(cat_raw)} paths, {cat_dupes} lost to part numbers | "
              f"not in catalogue: {len(outside)}, of which now found after cleaning: {now_in}", flush=True)
    print("written to", config.CLEANED_STRUCTURES_DIR, "and", config.CLEANED_CATALOGUE_DIR)


if __name__ == "__main__":
    main()
