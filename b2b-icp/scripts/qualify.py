"""Offline triage of manually evidenced B2B accounts. Python 3.9+."""
import argparse
import csv
import sys
from pathlib import Path

FIT = dict(workflow=35, scale=25, integration=20, timing=20)
GATES = "pain owner feasible next_step".split()
FIELDS = ["account", "scope", *FIT, *GATES, "blocker", "evidence"]
OUT = ["fit", "coverage", "stage", "missing"]

def assess(row):
    for name in ("account", "scope", "evidence"):
        if not row[name]:
            raise ValueError("missing " + name)
    if row["evidence"].casefold() in {"无", "?", "待补充", "n/a", "-", "unknown"}:
        raise ValueError("missing evidence")
    for name in [*FIT, *GATES, "blocker"]:
        if row[name] not in ("1", "0", "?"):
            raise ValueError(name + " must be 1, 0 or ?")
    fit = sum(w for k, w in FIT.items() if row[k] == "1")
    coverage = sum(w for k, w in FIT.items() if row[k] != "?")
    missing = [k for k in GATES if row[k] != "1"]
    if row["blocker"] != "0":
        missing.append("blocker")
    if row["workflow"] != "1":
        missing.append("workflow")
    if row["integration"] == "0":
        missing.append("integration")
    if row["blocker"] == "1" or any(row[k] == "0" for k in ("workflow", "integration", "pain", "feasible")):
        stage = "暂停"
    elif not missing:
        stage = "早期有效商机"
    elif row["pain"] == "1" or row["next_step"] == "1":
        stage = "需求核实"
    else:
        stage = "目标账户"
    return dict(row, fit=fit, coverage=coverage, stage=stage, missing=" / ".join(missing))

def run(source, dest):
    rows, seen = [], set()
    with source.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if sorted(reader.fieldnames or []) != sorted(FIELDS):
            raise ValueError("expected columns " + ", ".join(FIELDS))
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"line {reader.line_num}: malformed row")
            row = {k:v.strip() for k,v in row.items()}
            key = tuple(row[k].casefold() for k in ("account","scope"))
            if key in seen:
                raise ValueError(f"line {reader.line_num}: duplicate account/scope")
            seen.add(key)
            try:
                rows.append(assess(row))
            except ValueError as exc:
                raise ValueError(f"line {reader.line_num}: {exc}") from exc
    if not rows:
        raise ValueError("no accounts")
    with dest.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, FIELDS + OUT)
        writer.writeheader()
        for row in sorted(rows, key=lambda r:-r["fit"]):
            writer.writerow({k:("'" + v if isinstance(v,str) and v.startswith(("=", "+", "-", "@")) else v)
                             for k,v in row.items()})

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        run(args.source, args.destination)
    except (OSError, ValueError, csv.Error) as exc:
        sys.exit(str(exc))
