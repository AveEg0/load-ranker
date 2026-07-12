import csv
import random
from pathlib import Path

CITIES = [
    ("Chicago, IL", 10),
    ("Joliet, IL", 45),
    ("Dallas, TX", 920),
    ("Atlanta, GA", 720),
    ("Denver, CO", 1000),
    ("Columbus, OH", 355),
    ("Kansas City, MO", 510),
    ("Memphis, TN", 530),
    ("Houston, TX", 1080),
    ("Minneapolis, MN", 400),
]
EQUIPMENT = ["van", "flatbed", "reefer", "stepdeck"]
DATA_DIR = Path(__file__).resolve().parent
OUT_PATH = DATA_DIR / "loads.csv"

random.seed(42)  # same data every run

with open(OUT_PATH, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(
        ["load_id", "origin", "dest", "equipment", "rate", "miles", "deadhead"]
    )
    for i in range(1, 100_001):
        origin, _ = random.choice(CITIES)
        dest, miles = random.choice(CITIES)
        while dest == origin:
            dest, miles = random.choice(CITIES)
        rate = int(miles * random.uniform(1.4, 3.4))
        row = [
            f"L{i:04d}",
            origin,
            dest,
            random.choice(EQUIPMENT),
            rate,
            miles,
            random.randint(5, 120),
        ]
        # ~8% deliberately broken rows
        dice = random.random()
        if dice < 0.03:
            row[4] = ""  # missing rate
        elif dice < 0.05:
            row[5] = 0  # zero miles
        elif dice < 0.08:
            row[4] = "CALL"  # rate is text
        writer.writerow(row)

print("loads.csv written")
