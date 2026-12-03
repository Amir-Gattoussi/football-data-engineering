import polars as pl

from fdf.statsbomb import load_events

fm = load_events("data/statsbomb/events/8658.json")
df = pl.DataFrame(fm, infer_schema_length=None)

print("Shape: ", df.shape)
print("Columns: ", df.columns)
print(df.head(5))
