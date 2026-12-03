import json
from collections import Counter

import polars as pl
from kloppy import statsbomb

from fdf.statsbomb import load_events

# --- Load the same match both ways ---------------------------------------

mine = load_events("data/statsbomb/events/8658.json")

# Kloppy: downloads the match from StatsBomb  data
dataset = statsbomb.load_open_data(match_id=8658, coordinates="statsbomb")

# Convert kloppy's dataset into a Polars DataFrame (a table).
df = dataset.to_df(engine="polars")

# --- Broad view --

print("my rows:", len(mine), " kloppy rows:", df.height)
print("kloppy columns:", df.columns)

# Count how many events of each type each side has.
print("my types:", Counter(r["type"] for r in mine).most_common())
print("kloppy types:", df["event_type"].value_counts())

# --- Side Uniqueness -----
# Sets of event IDs make it easy to see what one side has and the other lacks.
mine_ids = {r["event_id"] for r in mine}  # one ID per record in my list
k_ids = set(df["event_id"])  # one ID per row in kloppy's table
print("in mine, not in kloppy:", len(mine_ids - k_ids))
print("in kloppy, not in mine:", len(k_ids - mine_ids))

pl.Config.set_tbl_rows(25)

extra_ids = k_ids - mine_ids  # events kloppy has that I dont
missing_ids = mine_ids - k_ids  # events I have that kloppy dropped

# The kloppy rows with IDs not in my data.
extra = df.filter(pl.col("event_id").is_in(list(extra_ids)))
print(extra.select("event_id", "event_type", "period_id", "timestamp").head(15))

# types of event extra rows?
print(extra.group_by("event_type").len().sort("len", descending=True))

print([r for r in mine if r["event_id"] in missing_ids])

print("kloppy unique ids:", df["event_id"].n_unique(), " rows:", df.height)

# -what are prefixes? --

src = extra["event_id"].str.replace(r"^[a-z]+-", "")

print("derived ids found in my data:", src.is_in(list(mine_ids)).sum(), "of", extra.height)

mine_df = pl.DataFrame(mine, infer_schema_length=None)

print(
    mine_df.filter(pl.col("event_id").is_in(src))
    .group_by("type")
    .len()
    .sort("len", descending=True)
)

# --- The rows that share an ID ----
# Kloppy rows whose event_id appears more than once.
print(df.filter(pl.col("event_id").is_duplicated()).select("event_id", "event_type", "timestamp"))
derived = extra.select("event_id", "event_type").with_columns(
    src_id=pl.col("event_id").str.replace(r"^[a-z]+-", "")
)

raw = json.load(open("data/statsbomb/events/8658.json", encoding="utf-8"))
raw_by_id = {e["id"]: e for e in raw}

for kind in ["BALL_OUT", "DUEL", "INTERCEPTION"]:
    row = derived.filter(pl.col("event_type") == kind).row(0, named=True)
    e = raw_by_id[row["src_id"]]
    print(kind, "<- source event type:", e["type"]["name"])
    print(json.dumps(e, indent=2, ensure_ascii=False)[:1500])
    # Kloppy's own row(s) for that same source event:
    print(
        df.filter(pl.col("event_id") == row["src_id"]).select("event_id", "event_type", "timestamp")
    )
    print("-" * 60)
