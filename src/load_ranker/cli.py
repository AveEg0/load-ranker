import argparse

from load_ranker.ranker import load_and_clean, rank


def parse_args():
    p = argparse.ArgumentParser(description="Rank freight loads by $/mile")
    p.add_argument("csv_path", help="path to loads CSV")
    p.add_argument(
        "--equipment",
        default=None,
        choices=["van", "flatbed", "reefer", "stepdeck"],
        help="filter by equipment",
    )
    p.add_argument("--min-rpm", type=float, default=0.0)
    p.add_argument("--top", type=int, default=10, help="top n loads")
    args = p.parse_args()
    if args.top <= 0:
        p.error("--top must be greater than 0")
    if args.min_rpm < 0:
        p.error("--min-rpm must be greater than 0")
    return args


def main():
    args = parse_args()
    csv_path = args.csv_path
    try:
        loads, skipped = load_and_clean(csv_path)
    except FileNotFoundError:
        print(f"\nError: {csv_path} not found")
        return
    print(f"Loaded {len(loads)} loads (skipped {skipped} as invalid)")
    loads = rank(loads, args.equipment, args.min_rpm, args.top)
    if loads.empty:
        print("No loads found")
        return
    recap = (
        loads.groupby("equipment")
        .agg(
            count=("load_id", "count"),
            avg_true_rpm=("true_rpm", "mean"),
            total_revenue=("rate", "sum"),
        )
        .round(2)
    )
    print(f"\nTop {len(loads)} loads by $/mile:")
    print(loads.to_string(index=False))
    print(f"\n{recap.to_string()}")

if __name__ == "__main__":
    main()
