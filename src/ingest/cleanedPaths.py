"""The paths the samples are drawn from: the clean paths of the merged structures (ingest step 0.04, `make clean_paths`).

The samplers (2.00 smoke, 2.03 test and validation, 2.08 examples) draw from the clean paths, so that two paths that
only differ in a wrapper folder or a part number cannot both end up in the samples, and so that smoke, test and
validation share no path after cleaning either. The sample files keep the column name `final_path`, but it holds the
clean path.
"""

import glob
import os

import pandas as pd

from src import config
from src.ingest.cleanPaths import require_no_metadata


def read_clean_paths(platform):
    """Sorted unique clean paths of one platform, from <CLEANED_STRUCTURES_DIR>/<platform>/*.csv."""
    folder = os.path.join(config.CLEANED_STRUCTURES_DIR, platform)
    files = sorted(glob.glob(os.path.join(folder, "*.csv")))
    if not files:
        raise SystemExit(f"{folder} has no csv: run `make clean_paths` (ingest step 0.04) before sampling")
    paths = set()
    for f in files:
        paths |= set(pd.read_csv(f, dtype=str, usecols=["clean_path"])["clean_path"].dropna())
    require_no_metadata(platform, paths, "the cleaned structures")   # removed in ingest 0.01
    return sorted(paths)
