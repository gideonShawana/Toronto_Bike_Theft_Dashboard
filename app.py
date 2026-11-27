"""Local, read-only review dashboard."""
import argparse
import csv
import io
from pathlib import Path

from charts import findings_chart

from flask import Flask, Response, render_template, request

from check_data import ROOT, RULES, analyze

DEMO = ROOT / "data" / "demo.csv"

PAGE_SIZE = 50

def spreadsheet_safe(value):
    # CSV quoting alone does not stop spreadsheets treating cells as formulas.
    if value and (value.lstrip().startswith(("=", "+", "-", "@"))
                  or value[0] in "\t\r\n"):
        return "'" + value
    return value

def create_app(csv_path=DEMO):
    app = Flask(__name__)
    path = Path(csv_path)
    report = analyze(path)

    def select():
        rule = request.args.get("rule", "")
        if rule not in RULES:
            rule = ""
        query = request.args.get("q", "").strip()[:120]
        results = [item for item in report.findings if (not rule or item.rule == rule)
                   and (not query or any(query.casefold() in field.casefold() for field in
                        (str(item.record), item.row_id, item.event_id, item.report_date, item.detail)))]
        return rule, query, results

    @app.get("/findings-chart.png")
    def chart_image():
        png = findings_chart(report, RULES)
        return Response(png, mimetype="image/png", headers={"Cache-Control": "no-store"})

    @app.get("/")
    def dashboard():
        rule, query, results = select()
        pages = max(1, (len(results) + PAGE_SIZE - 1) // PAGE_SIZE)
        page = max(1, min(pages, request.args.get("page", 1, type=int)))
        return render_template("index.html", report=report, rules=RULES, filename=path.name,
                               demo=path.resolve() == DEMO.resolve(),
                               results=results[(page-1)*PAGE_SIZE:page*PAGE_SIZE],
                               matching=len(results), rule=rule, query=query, page=page, pages=pages)

    @app.get("/export.csv")
    def export():
        _, _, results = select()
        output = io.StringIO(newline="")
        writer = csv.writer(output)
        writer.writerow(["record_number", "source_row_id", "event_unique_id", "report_date", "rule", "detail"])
        for item in results:
            writer.writerow([item.record, spreadsheet_safe(item.row_id), spreadsheet_safe(item.event_id),
                             spreadsheet_safe(item.report_date), item.rule, item.detail])
        return Response(output.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": 'attachment; filename="bike-theft-findings.csv"',
                                 "X-Content-Type-Options": "nosniff"})

    return app

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEMO)
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    try:
        app = create_app(args.csv)
    except (OSError, UnicodeError, ValueError, csv.Error) as exc:
        parser.exit(2, f"Could not read CSV: {exc}\n")
    app.run(host="127.0.0.1", port=args.port)