"""Rebuild V1 metrics using only aggregate confusion counts. Python 3.9+."""
import csv
from collections import Counter, defaultdict
from pathlib import Path

def score(matrix):
    total = sum(matrix.values())
    actual, predicted = Counter(), Counter()
    correct = 0
    for (human, ai), n in matrix.items():
        if ai == "REFUSAL":
            continue
        actual[human] += n
        predicted[ai] += n
        correct += n * (human == ai)
    completed = sum(actual.values())
    labels = set(actual) | set(predicted)
    macro = sum(2 * matrix[k, k] / (actual[k] + predicted[k])
                for k in sorted(labels)) / len(labels)
    return (completed, correct, correct / completed, macro,
            max(actual.values()) / completed, correct / total)

def main():
    matrices = defaultdict(Counter)
    with Path(__file__).with_name("counts.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            matrices[row["field"]][row["reference"], row["prediction"]] += int(row["count"])
    assert len(matrices) == 7
    print("Field,Hits,Accuracy,Macro F1,Majority baseline,End-to-end")
    for name, matrix in sorted(matrices.items()):
        n, hits, acc, f1, base, e2e = score(matrix)
        assert n == 49 and sum(matrix.values()) == 50
        print(f"{name},{hits}/{n},{acc:.2%},{f1:.2%},{base:.2%},{e2e:.2%}")
    urgency = matrices["Urgency"]
    assert urgency["High", "High"] == 3
    assert sum(n for (ref, _), n in urgency.items() if ref == "High") == 7

if __name__ == "__main__":
    main()
