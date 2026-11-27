"""Validate a Toronto Bicycle Thefts CSV without modifying the input."""
import argparse
import csv
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "data" / "sample.csv"
RULES = {
    "missing_id": "Missing incident ID",
    "missing_date": "Missing report date",
    "invalid_date": "Unparseable report date",
    "duplicate": "Exact duplicate row",
}

@dataclass(frozen=True)
class Finding:
    record: int
    row_id: str
    event_id: str
    report_date: str
    rule: str
    detail: str

@dataclass
class Report:
    checked: int
    findings: list[Finding]

    @property
    def flagged(self):
        return len({item.record for item in self.findings})

    @property
    def counts(self):
        return Counter(item.rule for item in self.findings)

def valid_date(value):
    # ISO 8601 (including Z or offsets), plus slash formats used in CSV exports.
    try:
        datetime.fromisoformat(value)
        return True
    except ValueError:
        pass
    for pattern in ("%Y/%m/%d %H:%M:%S%z", "%Y/%m/%d %H:%M:%S",
                    "%Y/%m/%d", "%m/%d/%Y %I:%M:%S %p",
                    "%m/%d/%Y %H:%M:%S", "%m/%d/%Y"):
        try:
            datetime.strptime(value, pattern)
            return True
        except ValueError:
            continue
    return False

def analyze(path):
    total_records = 0
    findings = []
    seen = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        names = reader.fieldnames or []
        absent = {"EVENT_UNIQUE_ID", "REPORT_DATE"} - set(names)
        if absent:
            raise ValueError("Missing required columns: " + ", ".join(sorted(absent)))
        if len(names) != len(set(names)):
            raise ValueError("The header contains duplicate column names.")
        for row in reader:
            total_records += 1
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"CSV record {total_records} has the wrong number of fields.")
            row_id = next((row.get(key, "").strip() for key in ("_id", "OBJECTID")
                           if row.get(key, "").strip()), "")
            event_id = row["EVENT_UNIQUE_ID"].strip()
            date = row["REPORT_DATE"].strip()

            def flag(rule, detail):
                findings.append(Finding(total_records, row_id, event_id, date, rule, detail))

            if not event_id:
                flag("missing_id", "EVENT_UNIQUE_ID is blank.")
            if not date:
                flag("missing_date", "REPORT_DATE is blank.")
            elif not valid_date(date):
                flag("invalid_date", "REPORT_DATE is not in a supported date format or is not a valid date.")
            key = tuple(row[name] for name in names)
            if key in seen:
                flag("duplicate", f"All fields match data record {seen[key]}.")
            else:
                seen[key] = total_records
    return Report(total_records, findings)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path, default=SAMPLE)
    args = parser.parse_args()
    try:
        report = analyze(args.csv)
    except (OSError, UnicodeError, ValueError, csv.Error) as exc:
        parser.exit(2, f"Could not read CSV: {exc}\n")
    print(f"Records checked: {report.checked}")
    print(f"Records flagged: {report.flagged}")
    for rule, label in RULES.items():
        print(f"{label}: {report.counts[rule]}")

if __name__ == "__main__":
    main()