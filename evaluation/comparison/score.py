"""Recompute paired classification metrics from aggregate counts (Python 3.9+)."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path


def score(pairs):
    actual, predicted, correct = Counter(), Counter(), Counter()
    for (label, guess), count in pairs.items():
        actual[label] += count
        predicted[guess] += count
        if label == guess:
            correct[label] += count
    n = sum(actual.values())
    if n != 46:
        raise ValueError(f"Expected 46 paired cases, found {n}")
    classes = set(actual) | set(predicted)
    macro = sum(2 * correct[c] / (actual[c] + predicted[c])
                for c in sorted(classes)) / len(classes)
    hits = sum(correct.values())
    return n, hits, f"{hits/n:.6f}", f"{macro:.6f}"


def main():
    groups = defaultdict(Counter)
    with Path(__file__).with_name("pairs.csv").open(newline="") as source:
        for standard, version, task, label, guess, count in list(csv.reader(source))[1:]:
            groups[standard, version, task][label, guess] += int(count)
    if len(groups) != 42:
        raise ValueError("Expected two reference sets, three versions and seven tasks")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["reference", "version", "task", "n", "correct", "accuracy",
                  "macro_f1", "F06_TP", "F06_FP", "F06_FN"])
    for key, pairs in sorted(groups.items()):
        focus = [""] * 3
        if key[2] == "PrimaryFriction":
            focus = [pairs["F06", "F06"],
                     sum(v for (a, p), v in pairs.items() if p == "F06" and a != p),
                     sum(v for (a, p), v in pairs.items() if a == "F06" and a != p)]
        out.writerow([*key, *score(pairs), *focus])


if __name__ == "__main__":
    main()
