"""Donation counts from file names (src/ingest/donationStats.py)."""
from src.ingest.donationStats import parse_name, participants, per_country, platforms_per_participant


def test_parse_name():
    assert parse_name("Spain_6da1b6949daff544.json") == ("Spain", "6da1b6949daff544")
    assert parse_name("Netherlands_0ABAA76B-B2C0.csv") == ("Netherlands", "0ABAA76B-B2C0")
    assert parse_name("noid.json") == ("unknown", "noid")


def test_counts_per_country_and_participants():
    files = {"instagram": ["Spain_a.json", "Spain_b.json", "Netherlands_c.json"], "tiktok": ["Spain_a.json"]}
    assert per_country(files["instagram"]) == {"Spain": 2, "Netherlands": 1}
    parts = participants(files)
    assert parts["a"] == {"country": "Spain", "platforms": ["instagram", "tiktok"]}
    assert platforms_per_participant(parts) == {2: 1, 1: 2}
