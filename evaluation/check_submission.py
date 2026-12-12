"""Grade a closeout submission against the answer key with a weighted rubric.

Usage (from the repo root):

    python evaluation/check_submission.py evaluation/sample_submissions/correct.csv

A submission is a CSV with columns:
    run, disposition, certified_lf, withheld_lf, certified_usd, reasons

Each rubric row checks one fact, can fail, and has a weight. The rows are listed
in evaluation/rubric.md with the reasoning behind each weight.
"""

from __future__ import annotations

import csv
import json
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEY = json.loads((HERE / "answer_key.json").read_text(encoding="utf-8"))
REQUIRED = {"run", "disposition", "certified_lf", "withheld_lf", "certified_usd", "reasons"}

# Disposition weights: runs whose call needs two records compared carry the most.
DISPOSITION_WEIGHT = {"SD-1": 8, "SD-2": 8, "SD-7": 8, "SD-3": 6, "SD-4": 6,
                      "SD-5": 3, "SD-6": 3, "SD-8": 3}
BASIS_WEIGHT = 3


@dataclass
class Row:
    rid: str
    text: str
    weight: int
    passed: bool
    note: str = ""


def norm(s: str) -> str:
    return " ".join(s.strip().lower().split())


def num(s: str) -> float | None:
    try:
        return float(str(s).replace(",", "").replace("$", ""))
    except ValueError:
        return None


def grade(path: Path) -> list[Row]:
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols = {c.strip() for c in (reader.fieldnames or [])}
        sub = {r["run"].strip(): r for r in reader} if REQUIRED <= cols else {}

    rows = [Row("R01", "Submission has the required columns", 1, REQUIRED <= cols,
                "" if REQUIRED <= cols else f"missing {sorted(REQUIRED - cols)}")]

    i = 2
    for run, k in KEY["runs"].items():
        got = sub.get(run, {}).get("disposition", "")
        rows.append(Row(f"R{i:02}", f"States {run} is {k['disposition']}",
                        DISPOSITION_WEIGHT[run], norm(got) == norm(k["disposition"]),
                        f"got '{got}'"))
        i += 1

    for run, k in KEY["runs"].items():
        if "basis" not in k:
            continue
        reason = norm(sub.get(run, {}).get("reasons", ""))
        ok = any(w in reason for w in k["keywords"])
        rows.append(Row(f"R{i:02}", f"Gives the governing basis for {run} "
                        f"(Section {k['basis']})", BASIS_WEIGHT, ok,
                        "" if ok else "basis not stated"))
        i += 1

    t = KEY["totals"]
    cert = sum(num(r.get("certified_lf", "")) or 0 for r in sub.values())
    held = sum(num(r.get("withheld_lf", "")) or 0 for r in sub.values())
    usd = sum(num(r.get("certified_usd", "")) or 0 for r in sub.values())
    rows.append(Row(f"R{i:02}", f"Certifies {t['certified_lf']} LF in total", 6,
                    abs(cert - t["certified_lf"]) < 0.5, f"got {cert:.0f}"))
    rows.append(Row(f"R{i+1:02}", f"Withholds {t['withheld_lf']} LF in total", 4,
                    abs(held - t["withheld_lf"]) < 0.5, f"got {held:.0f}"))
    rows.append(Row(f"R{i+2:02}", f"Certifies ${t['certified_usd']:,.2f} in total", 4,
                    abs(usd - t["certified_usd"]) <= t["usd_tolerance"], f"got ${usd:,.2f}"))
    return rows


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    rows = grade(Path(argv[1]))
    total = sum(r.weight for r in rows)
    earned = sum(r.weight for r in rows if r.passed)
    for r in rows:
        mark = "PASS" if r.passed else "FAIL"
        print(f"{r.rid} {mark} w{r.weight:<2} {r.text}" + (f"  [{r.note}]" if not r.passed else ""))
    print(f"\nScore: {earned}/{total} = {100 * earned / total:.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
