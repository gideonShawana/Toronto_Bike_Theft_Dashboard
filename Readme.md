# Toronto Bike Theft Data Quality Dashboard

A Python and Flask project for reviewing the quality of Toronto’s open bicycle theft records. The goal is to turn a raw CSV into a report that shows which records need review and why.

## Planned features

- Flag missing incident IDs, unparseable report dates, and exact duplicate rows.
- Show how many records were checked, how many were flagged, and which rules fired.
- Export the findings as a CSV with a record reference and reason for each flag.

## Project status

In development. My first milestone is to inspect the source CSV and test the validation rules on a small sample with known issues. Then I’ll connect the checker to a Flask dashboard.

## Data and project credits

- Data source: [Toronto Open Data — Bicycle Thefts](https://open.toronto.ca/dataset/bicycle-thefts), published by the Toronto Police Service.
- This is my independent follow-up to a [Centennial College group project](https://github.com/you1424/COMP309GroupProject/tree/main) that I led. The follow-up focuses on data validation and reporting.
