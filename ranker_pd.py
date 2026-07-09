import pandas as pd
import argparse
import time

def parse_args():
    p = argparse.ArgumentParser(description="Rank freight loads by $/mile")
    p.add_argument("csv_path", help="path to loads CSV")
    p.add_argument("--equipment", default=None,
                   choices=["van", "flatbed", "reefer", "stepdeck"], help="filter by equipment")
    p.add_argument("--min-rpm", type=float, default=0.0)
    p.add_argument("--top", type=int, default=10, help="top n loads")
    args = p.parse_args()
    if args.top <= 0:
        p.error("--top must be greater than 0")
    if args.min_rpm < 0:
        p.error("--min-rpm must be greater than 0")
    return args

def main():
    t0 = time.perf_counter()
    args = parse_args()
    csv_path = args.csv_path
    try:
        loads, skipped = load_and_clean(csv_path)
    except FileNotFoundError:
        print(f"\nError: {csv_path} not found")
        return
    t1 = time.perf_counter()
    print(f"Loaded {len(loads)} loads (skipped {skipped} as invalid)")
    loads = rank(loads, args.equipment, args.min_rpm, args.top)
    if loads.empty:
        print("No loads found")
        return
    recap = loads.groupby("equipment").agg(
        count=("load_id", "count"),
        avg_true_rpm=("true_rpm", "mean"),
        total_revenue=("rate", "sum")
        ).round(2)
    t2 = time.perf_counter()
    print(f"\nTop {len(loads)} loads by $/mile:")
    print(loads.to_string(index=False))
    print(f"\n{recap.to_string()}")
    print(f"\npandas total time: {time.perf_counter() - t0:.3f}s"
          f"\npandas parse time: {t1 - t0:.3f}s"
          f"\npandas compute time: {t2 - t1:.3f}s")

def load_and_clean(csv_path):
    df = pd.read_csv(csv_path)
    initial_count = len(df)
    df["rate"] = pd.to_numeric(df["rate"], errors="coerce")
    df = df.dropna(subset=["rate"])
    required = ["origin", "dest", "equipment"]
    df = df.dropna(subset=required)
    df = df[(df["miles"] > 0) & df[required].apply(lambda s: s.str.strip().ne("")).all(axis=1)]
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
    df = df[df["origin"].str.contains(origin_substring, case=False)]
    return df

if __name__ == "__main__":
    main()