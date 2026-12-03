from kloppy import statsbomb

dataset = statsbomb.load_open_data(match_id=8658, coordinates="statsbomb")
df = dataset.to_df(engine="polars")

print(df.shape)
print(df.columns)
print(df.head(5))
