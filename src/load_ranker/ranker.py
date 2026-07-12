import pandas as pd


def load_and_clean(csv_path):
    df = pd.read_csv(csv_path)
    initial_count = len(df)
    df["rate"] = pd.to_numeric(df["rate"], errors="coerce")
    df = df.dropna(subset=["rate"])
    required = ["origin", "dest", "equipment"]
    df = df.dropna(subset=required)
    df = df[
        (df["miles"] > 0)
        & df[required].apply(lambda s: s.str.strip().ne("")).all(axis=1)
    ]
    df["rate"] = df["rate"].astype(int)
    df = add_rpm(df)
    skipped = initial_count - len(df)
    return df, skipped


def add_rpm(df):
    df = df.copy()
    df["rpm"] = (df["rate"] / df["miles"]).round(2)
    df["true_rpm"] = (df["rate"] / (df["miles"] + df["deadhead"])).round(2)
    return df


def rank(df, equipment, min_rpm, top):
    df = df.copy()
    if equipment is not None:
        df = df[df["equipment"] == equipment]
    df = df[df["true_rpm"] >= min_rpm]
    df = df.sort_values("true_rpm", ascending=False).head(top)
    return df


def filter_by_origin(df, origin_substring):
    df = df.copy()
    df = df[df["origin"].str.contains(origin_substring, case=False, regex=False)]
    return df
