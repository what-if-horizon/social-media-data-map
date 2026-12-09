"""Counts of donations per platform and country (scripts/0_ingest/0.09_rnv_donation_statistics.py).

A donation is one file in the ingest folders; its name is `<Country>_<donation id>.<ext>` (for example
`Spain_6da1b6949daff544.json`). The same id on several platforms is taken as one participant who donated more than
once. Pure functions on file names, so they can be tested without data.
"""

import os
from collections import Counter, defaultdict

# Ingest folder per stage, in the order of the pipeline (under <ROOT_DIR>/<DATA_DIR>/00_ingest)
STAGES = (
    ("donated", "001_json_structures"),
    ("flattened", "002_individual_flattened_structures"),
    ("unique paths", "003_individual_flattened_structures_unique"),
)


def parse_name(filename):
    """(country, donation id) of a donation file; the country is 'unknown' if the name has no underscore."""
    stem = os.path.splitext(os.path.basename(filename))[0]
    country, sep, donation_id = stem.partition("_")
    return (country, donation_id) if sep else ("unknown", stem)


def per_country(filenames):
    """Counter {country: number of donations} for the file names of one platform."""
    return Counter(parse_name(f)[0] for f in filenames)


def participants(files_by_platform):
    """{donation id: {"country": str, "platforms": sorted list}} from {platform: [file names]}."""
    out = defaultdict(lambda: {"country": None, "platforms": set()})
    for platform, files in files_by_platform.items():
        for f in files:
            country, donation_id = parse_name(f)
            out[donation_id]["country"] = country
            out[donation_id]["platforms"].add(platform)
    return {k: {"country": v["country"], "platforms": sorted(v["platforms"])} for k, v in out.items()}


def platforms_per_participant(parts):
    """Counter {number of platforms: number of ids}."""
    return Counter(len(v["platforms"]) for v in parts.values())
