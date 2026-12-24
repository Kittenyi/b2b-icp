"""Offline triage of product testing partners. Python 3.9+."""
import argparse
import csv
import sys
from pathlib import Path

CHECKS = "workflow sample access owner feedback retest".split()
FIELDS = ["account", "scope", *CHECKS, "blocker", "buying", "evidence"]
OUT = ["pilot_stage", "purchase_path", "missing"]

def classify(row):
    if row["blocker"] == "1" or any(row[k]=="0" for k in ("workflow","sample","access","feedback")):
        return "暂停"
    if row["blocker"] == "0" and all(row[k]=="1" for k in CHECKS):
        return "有效共测机会"
    if row["owner"] == "1" or row["feedback"] == "1":
        return "共测待核实"
    return "候选账户"

def assess(row):
    for name in ("account", "scope", "evidence"):
        if not row[name]:
            raise ValueError("missing " + name)
    if row["evidence"].casefold() in {"无", "?", "待补充", "n/a", "-", "unknown"}:
        raise ValueError("missing evidence")
    for name in [*CHECKS, "blocker", "buying"]:
        if row[name] not in ("1", "0", "?"):
            raise ValueError(name + " must be 1, 0 or ?")
    missing = [k for k in CHECKS if row[k] != "1"]
    if row["blocker"] != "0":
        missing.append("blocker")
    path = {"1":"有路径，待单独评估", "0":"暂无采购路径", "?":"待核实"}[row["buying"]]
    return dict(row, pilot_stage=classify(row), purchase_path=path, missing=" / ".join(missing))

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
        for row in rows:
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
