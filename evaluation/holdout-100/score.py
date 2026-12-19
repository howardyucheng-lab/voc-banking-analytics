"""Recalculate exact agreement from anonymous completed-case counts."""
import csv
from collections import defaultdict
from pathlib import Path

TOTAL = 100
COMPLETED = 94
FIELDS = ("ProcessStage", "RepeatContact", "UnauthorizedTransaction", "Urgency", "PrimaryFriction")

def main():
    counts = defaultdict(lambda: [0, 0])
    seen = set()
    with Path(__file__).with_name("pairs.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            field, ref, pred = (row[k] for k in ("field", "reference", "prediction"))
            n = int(row["count"])
            key = (field, ref, pred)
            if field not in FIELDS or not ref or not pred or n <= 0 or key in seen:
                raise ValueError(f"Invalid aggregate row: {row}")
            seen.add(key)
            counts[field][0] += n
            counts[field][1] += n * (ref == pred)
    print("field,correct,completed,total,completed_accuracy_pct,end_to_end_accuracy_pct")
    for field in FIELDS:
        n, correct = counts[field]
        if n != COMPLETED:
            raise ValueError(f"{field}: expected {COMPLETED} cases, got {n}")
        print(f"{field},{correct},{n},{TOTAL},{100*correct/n:.2f},{100*correct/TOTAL:.2f}")

if __name__ == "__main__":
    main()
