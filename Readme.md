# Toronto Bike Theft Data Quality Dashboard

A Flask dashboard for validating Toronto bicycle theft records. It flags missing incident IDs, missing or unparseable report dates, and exact duplicate rows. Reviewers can filter findings, download them as CSV, and see the percentage of records flagged by each rule in a chart built with pandas, NumPy, and Matplotlib.

## Run the demo

From the repository root, using Python in a virtual environment:

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000/. The bundled synthetic demo shows **6 records checked, 4 flagged records, and 5 findings**. A record can trigger more than one rule.

## Use the Toronto dataset

Download the CSV from [Toronto Open Data](https://open.toronto.ca/dataset/bicycle-thefts/), then run `python app.py --csv "path/to/bicycle-thefts.csv"`. The official CSV is downloaded separately.

This project follows up on a [Centennial College group project](https://github.com/you1424/COMP309GroupProject) I led. The original project explored prediction. This dashboard focuses on data validation and reporting.