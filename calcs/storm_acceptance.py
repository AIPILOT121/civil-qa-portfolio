"""Storm sewer acceptance and pay quantity check.

Reads the project records in ../project/data, applies the acceptance criteria in
Section 33 41 00 (3.5) and the measurement rules (4.1), and writes:

    output/acceptance_summary.csv   one row per run
    output/acceptance_report.md     the closeout memo table with reasons

Standard library only. Run from the repo root:

    python calcs/storm_acceptance.py
"""

from __future__ import annotations

import csv
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "project" / "data"
OUT = ROOT / "output"

# Section 33 41 00 criteria
INVERT_TOL_FT = 0.05          # 3.5.1
SLOPE_TOL_PCT = 0.10          # 3.5.2, percentage points
MIN_COVER_FT = 3.0            # 3.5.3
DEFLECTION_WAIT_DAYS = 30     # 3.5.4
MAX_DEFLECTION_PCT = 5.0      # 3.5.4
MIN_SEPARATION_IN = 18.0      # 3.5.5

ACCEPTED = "Accepted"
CONDITIONAL = "Accepted with conditions"
REJECTED = "Rejected"


def read_csv(name: str) -> list[dict[str, str]]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@dataclass
class Run:
    run: str
    upstream: str
    downstream: str
    length_ft: float
    material: str
    id_in: float
    wall_in: float
    design_inv_up: float
    design_inv_dn: float
    asbuilt_inv_up: float
    asbuilt_inv_dn: float
    unit_price: float
    rejections: list[str] = field(default_factory=list)
    conditions: list[str] = field(default_factory=list)

    @property
    def flexible(self) -> bool:
        return self.material.upper().startswith("PVC")

    @property
    def outside_rise_ft(self) -> float:
        """Invert (inside bottom) to outside top of pipe."""
        return (self.id_in + self.wall_in) / 12.0

    @property
    def design_slope_pct(self) -> float:
        return 100.0 * (self.design_inv_up - self.design_inv_dn) / self.length_ft

    @property
    def asbuilt_slope_pct(self) -> float:
        return 100.0 * (self.asbuilt_inv_up - self.asbuilt_inv_dn) / self.length_ft

    def invert_at(self, dist_ft: float) -> float:
        """As-built invert at a distance downstream of the upstream structure."""
        return self.asbuilt_inv_up - (self.asbuilt_slope_pct / 100.0) * dist_ft

    @property
    def disposition(self) -> str:
        if self.rejections:
            return REJECTED
        if self.conditions:
            return CONDITIONAL
        return ACCEPTED

    @property
    def certified_lf(self) -> float:
        return self.length_ft if self.disposition == ACCEPTED else 0.0

    @property
    def withheld_lf(self) -> float:
        return self.length_ft if self.disposition == CONDITIONAL else 0.0


def load_runs() -> list[Run]:
    asbuilt = {r["run"]: r for r in read_csv("asbuilt_inverts.csv")}
    runs = []
    for r in read_csv("pipe_runs.csv"):
        a = asbuilt[r["run"]]
        runs.append(Run(
            run=r["run"], upstream=r["upstream"], downstream=r["downstream"],
            length_ft=float(r["length_ft"]), material=r["material"],
            id_in=float(r["id_in"]), wall_in=float(r["wall_in"]),
            design_inv_up=float(r["design_inv_up_ft"]),
            design_inv_dn=float(r["design_inv_dn_ft"]),
            asbuilt_inv_up=float(a["asbuilt_inv_up_ft"]),
            asbuilt_inv_dn=float(a["asbuilt_inv_dn_ft"]),
            unit_price=float(r["unit_price_usd_per_lf"]),
        ))
    return runs


def check_inverts_and_slope(run: Run) -> None:
    """3.5.1 and 3.5.2."""
    dev_up = run.asbuilt_inv_up - run.design_inv_up
    dev_dn = run.asbuilt_inv_dn - run.design_inv_dn
    slope_min = run.design_slope_pct - SLOPE_TOL_PCT
    slope_fail = run.asbuilt_slope_pct < slope_min - 1e-9 or run.asbuilt_slope_pct <= 0
    if slope_fail:
        run.rejections.append(
            f"3.5.2 slope {run.asbuilt_slope_pct:.3f}% is flatter than the "
            f"{slope_min:.2f}% minimum (design {run.design_slope_pct:.2f}%)")
    for end, dev in (("upstream", dev_up), ("downstream", dev_dn)):
        if abs(dev) > INVERT_TOL_FT + 1e-9:
            msg = f"3.5.1 {end} invert {dev:+.2f} ft from design (limit 0.05 ft)"
            (run.rejections if slope_fail else run.conditions).append(msg)


def check_cover(run: Run, grades: dict[str, float], caps: dict[tuple[str, str], str]) -> None:
    """3.5.3, checked at both ends (cover varies linearly between them)."""
    for end, struct, inv in (("upstream", run.upstream, run.asbuilt_inv_up),
                             ("downstream", run.downstream, run.asbuilt_inv_dn)):
        cover = grades[struct] - (inv + run.outside_rise_ft)
        if cover < MIN_COVER_FT - 1e-9:
            installed = caps.get((run.run, f"{struct} end"), "").strip().upper() == "Y"
            if not installed:
                run.conditions.append(
                    f"3.5.3 cover {cover:.2f} ft at {struct} is under 3.0 ft and no "
                    f"concrete cap (Detail SD-12) is recorded")


def check_deflection(run: Run, tests: dict[str, dict[str, str]]) -> None:
    """3.5.4, flexible pipe only."""
    if not run.flexible:
        return
    t = tests.get(run.run)
    if t is None:
        run.conditions.append("3.5.4 no mandrel deflection test on record")
        return
    defl = float(t["max_deflection_pct"])
    days = (date.fromisoformat(t["test_date"]) - date.fromisoformat(t["backfill_complete"])).days
    if days < DEFLECTION_WAIT_DAYS:
        run.conditions.append(
            f"3.5.4 mandrel test made {days} days after backfill (minimum 30); "
            f"the {defl:.1f}% result does not count and the test must be repeated")
    elif defl > MAX_DEFLECTION_PCT:
        run.rejections.append(f"3.5.4 deflection {defl:.1f}% exceeds 5.0%")


def check_crossings(run: Run, crossings: list[dict[str, str]]) -> None:
    """3.5.5, separation computed from as-built profile and pothole elevation."""
    for c in crossings:
        if c["run"] != run.run:
            continue
        top = run.invert_at(float(c["distance_from_upstream_ft"])) + run.outside_rise_ft
        sep_in = (float(c["utility_bottom_elev_ft"]) - top) * 12.0
        if sep_in < MIN_SEPARATION_IN - 1e-9 and not c["encasement_record"].strip():
            run.conditions.append(
                f"3.5.5 separation to {c['utility']} is {sep_in:.1f} in (minimum 18 in) "
                f"and no encasement (Detail SD-15) is recorded")


def evaluate() -> list[Run]:
    runs = load_runs()
    grades = {r["structure"]: float(r["finished_grade_ft"]) for r in read_csv("structures.csv")}
    caps = {(r["run"], r["location"]): r["cap_installed"] for r in read_csv("cover_caps.csv")}
    tests = {r["run"]: r for r in read_csv("deflection_tests.csv")}
    crossings = read_csv("crossings.csv")
    for run in runs:
        check_inverts_and_slope(run)
        check_cover(run, grades, caps)
        check_deflection(run, tests)
        check_crossings(run, crossings)
    return runs


def write_outputs(runs: list[Run]) -> None:
    OUT.mkdir(exist_ok=True)
    with open(OUT / "acceptance_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["run", "disposition", "asbuilt_slope_pct", "certified_lf",
                    "withheld_lf", "certified_usd", "reasons"])
        for r in runs:
            w.writerow([r.run, r.disposition, f"{r.asbuilt_slope_pct:.3f}",
                        f"{r.certified_lf:.0f}", f"{r.withheld_lf:.0f}",
                        f"{r.certified_lf * r.unit_price:.2f}",
                        "; ".join(r.rejections + r.conditions)])

    cert = sum(r.certified_lf for r in runs)
    held = sum(r.withheld_lf for r in runs)
    usd = sum(r.certified_lf * r.unit_price for r in runs)
    lines = [
        "# Storm sewer acceptance: SD-1 to SD-8 (fictional project)", "",
        "| Run | Disposition | As-built slope | Certified LF | Withheld LF | Basis |",
        "|---|---|---|---|---|---|",
    ]
    for r in runs:
        basis = "<br>".join(r.rejections + r.conditions) or "Meets 3.5.1 to 3.5.5"
        lines.append(f"| {r.run} | {r.disposition} | {r.asbuilt_slope_pct:.3f}% | "
                     f"{r.certified_lf:.0f} | {r.withheld_lf:.0f} | {basis} |")
    lines += ["", f"**Certified this pay application:** {cert:.0f} LF, ${usd:,.2f}",
              f"**Withheld pending conditions:** {held:.0f} LF", ""]
    (OUT / "acceptance_report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    runs = evaluate()
    write_outputs(runs)
    for r in runs:
        print(f"{r.run:5} {r.disposition:26} certified {r.certified_lf:5.0f} LF")
    print(f"Total certified {sum(r.certified_lf for r in runs):.0f} LF; "
          f"withheld {sum(r.withheld_lf for r in runs):.0f} LF")
    return 0


if __name__ == "__main__":
    sys.exit(main())
