from io import BytesIO

import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure


def findings_chart(report, rules):
    # One row per finding; count each source record only once per rule.
    findings = pd.DataFrame(
        [(item.rule, item.record) for item in report.findings],
        columns=["rule", "record"],
    )
    counts = (
        findings.groupby("rule")["record"]
        .nunique()
        .reindex(list(rules), fill_value=0)
        .to_numpy(dtype=int)
    )
    rates = counts * (100.0 / report.checked) if report.checked else np.zeros(len(counts))

    figure = Figure(figsize=(8, 3.2), dpi=125, layout="constrained")
    axis = figure.subplots()
    bars = axis.barh(list(rules.values()), counts, color="#145b54")
    axis.invert_yaxis()
    axis.set_xlim(0, max(1, int(counts.max())) * 1.45)
    axis.set_xticks(range(0, int(counts.max()) + 1, max(1, int(np.ceil(counts.max() / 6)))))
    axis.set_xlabel("Records flagged")
    axis.set_title("Records flagged by validation rule", loc="left")
    axis.bar_label(
        bars,
        labels=[
            f"{count:,} ({rate:.1f}%)" if report.checked else "0 (n/a)"
            for count, rate in zip(counts, rates)
        ],
        padding=5,
    )
    axis.spines[["top", "right"]].set_visible(False)

    png = BytesIO()
    FigureCanvasAgg(figure).print_png(png)
    return png.getvalue()