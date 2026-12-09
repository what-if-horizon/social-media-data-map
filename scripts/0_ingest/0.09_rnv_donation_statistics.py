"""
Basic statistics on the donations: how many per platform, and from which country.

  make donation_stats

A donation is one file in the ingest folders, named <Country>_<donation id>.<ext> (src/ingest/donationStats.py). For
every platform and country it counts the donations at three stages of the ingest, so you also see how many get lost on
the way (a structure that cannot be flattened drops out): donated (001_json_structures), flattened (002) and with
unique paths (003). It also counts the participants (the same id on several platforms) per country and how many
platforms each of them donated.

Prints the tables and writes <repo>/results/00_ingest/donation_statistics.csv (columns platform, country, stage,
donations; one row per combination).
"""

import os

import pandas as pd

# PYTHONPATH is the repo root (set by the launcher)
from src import config
from src.ingest.donationStats import STAGES, participants, per_country, platforms_per_participant


def list_donations(stage_folder):
    """{platform: [file names]} of one ingest stage."""
    root = os.path.join(config.ROOT_DIR, config.DATA_DIR, "00_ingest", stage_folder)
    if not os.path.isdir(root):
        raise SystemExit(f"{root} does not exist: run the ingest first")
    return {p: sorted(os.listdir(os.path.join(root, p))) for p in sorted(os.listdir(root))
            if os.path.isdir(os.path.join(root, p))}


def main():
    config.require("ROOT_DIR", "DATA_DIR")
    stages = {name: list_donations(folder) for name, folder in STAGES}

    rows = [{"platform": p, "country": c, "stage": stage, "donations": n}
            for stage, by_platform in stages.items()
            for p, files in by_platform.items() for c, n in per_country(files).items()]
    df = pd.DataFrame(rows)

    donated = df[df["stage"] == STAGES[0][0]].pivot_table(index="platform", columns="country", values="donations",
                                                           aggfunc="sum", fill_value=0)
    donated["total"] = donated.sum(axis=1)
    donated.loc["all platforms"] = donated.sum()
    shares = (100 * donated.drop(columns="total").div(donated["total"], axis=0)).round(0).astype(int).astype(str) + "%"
    print("Donations per platform and country (" + STAGES[0][1] + ")\n")
    print(donated.to_string(), "\n\nShare of each country within the platform")
    print(shares.to_string())

    per_stage = df.pivot_table(index="platform", columns="stage", values="donations", aggfunc="sum", fill_value=0)
    per_stage = per_stage[[name for name, _ in STAGES]]
    print("\nDonations that make it through the ingest\n")
    print(per_stage.to_string())

    parts = participants(stages[STAGES[0][0]])
    by_country = pd.Series([v["country"] for v in parts.values()]).value_counts()
    print(f"\nParticipants (same id): {len(parts)}; by country: {by_country.to_dict()}")
    print("Number of platforms per participant:",
          dict(sorted(platforms_per_participant(parts).items())))

    out_dir = os.path.join(str(config.PROJ_ROOT), "results", "00_ingest")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "donation_statistics.csv")
    df.sort_values(["stage", "platform", "country"]).to_csv(out, index=False)
    print("\nwritten to", out)


if __name__ == "__main__":
    main()
