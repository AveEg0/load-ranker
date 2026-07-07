import csv

def main():
    try:
        loads, skipped = load_and_clean("loads.csv")
    except FileNotFoundError:
        print("\nNo file found")
        return
    print(f"Loaded {len(loads)} loads (skipped {skipped} as invalid)")

    loads = add_rpm(loads)

    for e in {l["equipment"] for l in loads}:
        filtered_loads = filter_by_equipment(loads, e)
        filtered_loads = filter_min_true_rpm(filtered_loads, 2.0)
        top = sorted(filtered_loads, key=lambda l: l["true_rpm"], reverse=True)[:3]

        print(f"\nTop {len(top)} {e} loads by $/mile:")
        for l in top:
            print(f"{l['load_id']} {l['origin']:<18} -> {l['dest']:<18} "
              f"{l['rate']:>6}$ {l['miles']:>5}mi {l['true_rpm']:.2f}$/mi")

        s = summary(filtered_loads)
        print(f"\n{s['count']} {e} loads, avg {s['avg_rpm']}$/mi, "
          f"total ${s['total_revenue']}\n")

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
    return load


def filter_by_equipment(loads, equipment):
    return [l for l in loads if l["equipment"] == equipment]

def filter_min_true_rpm(loads, min_rpm):
    return [l for l in loads if l["true_rpm"] >= min_rpm]

def add_rpm(loads):
    return [{**l, "rpm": round(l["rate"] / l["miles"], 2),
             "true_rpm": round(l["rate"]/(l["miles"] + l["deadhead"]),2)} for l in loads]

def best_load(loads):
    return max(loads, key=lambda l: l["rpm"], default=None)

def loads_from(loads, city_substring):
    return [l for l in loads if city_substring.lower() in l["origin"].lower()]


def summary(loads):
    if not loads:
        return {"count": 0, "avg_rpm": 0.0, "total_revenue": 0}
    return {
        "count": len(loads),
        "avg_rpm": round(sum(l["true_rpm"] for l in loads) / len(loads), 2),
        "total_revenue": sum(l["rate"] for l in loads),
    }


if __name__ == "__main__":
    main()
