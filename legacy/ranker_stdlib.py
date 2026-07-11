import argparse
import csv
import time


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
        p.error("--min_rpm must be greater than 0")
    return args


def main():
    t0 = time.perf_counter()
    args = parse_args()
    csv_path = args.csv_path
    try:
        loads, skipped = load_and_clean(csv_path)
    except FileNotFoundError:
        print("\nNo file found")
        return
    t1 = time.perf_counter()
    print(f"Loaded {len(loads)} loads (skipped {skipped} as invalid)")
    loads = add_rpm(loads)
    equipment = args.equipment
    equipment_set = (
        {equipment} if equipment is not None else {load["equipment"] for load in loads}
    )
    for e in equipment_set:
        filtered_loads = filter_by_equipment(loads, e)
        filtered_loads = filter_min_true_rpm(filtered_loads, args.min_rpm)
        top = sorted(filtered_loads, key=lambda load: load["true_rpm"], reverse=True)[
            : args.top
        ]
        if len(top) == 0:
            print(f"No valid loads found for {e}")
        else:
            print(f"\nTop {len(top)} {e} loads by $/mile:")
            for load in top:
                print(
                    f"{load['load_id']} {load['origin']:<18} -> {load['dest']:<18} "
                    f"{load['rate']:>6}$ {load['miles']:>5}mi {load['true_rpm']:.2f}$/mi"
                )

            s = summary(filtered_loads)
            print(
                f"\n{s['count']} {e} loads, avg {s['avg_true_rpm']}$/mi, "
                f"total ${s['total_revenue']}\n"
            )
    t2 = time.perf_counter()
    print(
        f"stdlib total time: {time.perf_counter() - t0:.3f}s"
        f"\nstdlib parse time: {t1 - t0:.3f}s"
        f"\nstdlib compute time: {t2 - t1:.3f}s"
    )


def load_and_clean(path):
    rows = load_rows(path)
    parsed = [parse_row(r) for r in rows]
    good = [p for p in parsed if p is not None]
    skipped = len(parsed) - len(good)
    return good, skipped


def load_rows(path):
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def parse_row(row):
    """Convert one raw CSV row (all strings) into a typed dict.
    Returns None if the row is unusable"""
    try:
        load = {
            "load_id": row["load_id"],
            "origin": row["origin"],
            "dest": row["dest"],
            "equipment": row["equipment"],
            "rate": int(row["rate"]),
            "miles": int(row["miles"]),
            "deadhead": int(row["deadhead"]),
        }
    except (ValueError, KeyError):
        return None
    if load["miles"] <= 0 or load["rate"] <= 0:
        return None
    if any(v is None or v == "" for v in load.values()):
        return None
    return load


def filter_by_equipment(loads, equipment):
    return [load for load in loads if load["equipment"] == equipment]


def filter_min_true_rpm(loads, min_rpm):
    return [load for load in loads if load["true_rpm"] >= min_rpm]


def add_rpm(loads):
    return [
        {
            **load,
            "rpm": round(load["rate"] / load["miles"], 2),
            "true_rpm": round(load["rate"] / (load["miles"] + load["deadhead"]), 2),
        }
        for load in loads
    ]


def best_load(loads):
    return max(loads, key=lambda load: load["rpm"], default=None)


def loads_from(loads, city_substring):
    return [load for load in loads if city_substring.lower() in load["origin"].lower()]


def summary(loads):
    if not loads:
        return {"count": 0, "avg_true_rpm": 0.0, "total_revenue": 0}
    return {
        "count": len(loads),
        "avg_true_rpm": round(sum(load["true_rpm"] for load in loads) / len(loads), 2),
        "total_revenue": sum(load["rate"] for load in loads),
    }


if __name__ == "__main__":
    main()
