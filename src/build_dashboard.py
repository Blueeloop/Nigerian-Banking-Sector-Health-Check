from __future__ import annotations

from html import escape
from pathlib import Path
from shutil import copy2
from string import Template

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"
DASHBOARD = ROOT / "dashboard"
DOCS = ROOT / "docs"

CHARTS = [
    "policy_rates_2023_2025.png",
    "liquidity_and_lending.png",
    "credit_to_private_sector.png",
    "fsi_latest_q2_2026.png",
    "banking_indicator_heatmap.png",
]

STYLES = """* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: Segoe UI, Arial, sans-serif;
  color: #dbe7f3;
  background: #081623;
}
.dashboard { max-width: 1260px; margin: 0 auto; padding: 28px 24px 40px; }
.hero {
  background: linear-gradient(135deg, #0d2f43, #0b2233);
  border: 1px solid #1d3d55;
  border-radius: 16px;
  padding: 28px 32px;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
}
.eyebrow {
  font-size: 11px;
  letter-spacing: .16em;
  text-transform: uppercase;
  color: #9fb4c9;
  font-weight: 700;
}
.hero h1 { margin: 8px 0 7px; font-size: clamp(24px, 3vw, 34px); line-height: 1.15; color: #f4f8fc; }
.hero p { margin: 0; color: #9fb4c9; font-size: 14px; }
.period { text-align: right; min-width: 190px; }
.period span { display: block; font-size: 10px; letter-spacing: .12em; text-transform: uppercase; color: #9fb4c9; }
.period strong { display: block; margin-top: 6px; font-size: 20px; color: #f4f8fc; }
.kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; margin: 20px 0; }
.kpi, .panel {
  background: #10283b;
  border: 1px solid #21445c;
  border-radius: 14px;
  padding: 18px 20px;
  box-shadow: 0 12px 28px rgba(0, 0, 0, .22);
}
.panel { padding: 22px; }
.kpi .label { font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: #9fb4c9; font-weight: 800; }
.kpi .value { margin-top: 8px; font-size: 30px; font-weight: 800; color: #f4f8fc; line-height: 1; }
.kpi .meta { display: block; margin-top: 8px; color: #9fb4c9; font-size: 12px; }
.kpi .move { display: block; margin-top: 5px; color: #f0b46a; font-size: 12px; font-weight: 700; }
.panel h2 { margin: 0; font-size: 18px; color: #f4f8fc; }
.kicker { margin: 5px 0 16px; color: #9fb4c9; font-size: 12px; }
.summary { margin-bottom: 18px; border-left: 4px solid #37a6a6; }
.summary p { margin: 10px 0 0; font-size: 14px; line-height: 1.65; color: #c6d5e4; }
.risk-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-top: 16px; }
.risk { background: #0d2234; border: 1px solid #21445c; border-radius: 10px; padding: 14px 16px; }
.risk strong { display: block; color: #f4f8fc; font-size: 13px; margin-bottom: 4px; }
.risk span { color: #9fb4c9; font-size: 12px; line-height: 1.5; }
.main-grid, .chart-grid { display: grid; gap: 18px; }
.main-grid { grid-template-columns: minmax(0, 1.55fr) minmax(360px, 1fr); align-items: stretch; }
.chart-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); margin-top: 18px; }
.chart img {
  display: block;
  width: 100%;
  max-height: 390px;
  object-fit: contain;
  background: #fff;
  border: 1px solid #2b425b;
  border-radius: 10px;
}
.primary .chart img { max-height: 430px; }
table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
th {
  text-align: left;
  font-size: 10px;
  letter-spacing: .08em;
  text-transform: uppercase;
  color: #9fb4c9;
  padding: 0 8px 8px 0;
  border-bottom: 1px solid #2b425b;
}
td { padding: 10px 8px 10px 0; border-bottom: 1px solid #21445c; vertical-align: top; }
.num { text-align: right; white-space: nowrap; }
.up { color: #f0b46a; font-weight: 800; }
.down { color: #7fc7c7; font-weight: 800; }
footer {
  margin-top: 20px;
  padding: 16px 20px;
  display: flex;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  color: #9fb4c9;
  font-size: 11px;
}
@media (max-width: 980px) {
  .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .main-grid, .chart-grid, .risk-grid { grid-template-columns: 1fr; }
}
@media (max-width: 620px) {
  .dashboard { padding: 16px 12px 28px; }
  .hero { align-items: flex-start; flex-direction: column; padding: 22px; }
  .period { text-align: left; }
  .kpis { grid-template-columns: 1fr; }
  .panel { padding: 18px; }
}
"""


def fmt(value: float, digits: int = 1) -> str:
    return f"{value:,.{digits}f}"


def change_text(metric: str, value: float) -> str:
    css = "up" if value > 0 else "down"
    text = f"+{value:.1f}%" if metric == "Credit to private sector" else f"{value:+.1f}pp"
    return f"<span class='{css}'>{text}</span>"


def main() -> None:
    DASHBOARD.mkdir(exist_ok=True)
    DOCS.mkdir(exist_ok=True)
    (DASHBOARD / "dashboard.css").write_text(STYLES, encoding="utf-8")
    (DOCS / "dashboard.css").write_text(STYLES, encoding="utf-8")

    annual = pd.read_csv(PROCESSED / "banking_panel_annual.csv")
    quarterly = pd.read_csv(PROCESSED / "banking_panel_quarterly.csv")
    fsi = pd.read_csv(PROCESSED / "fsi_latest.csv").set_index("indicator")
    summary = pd.read_csv(PROCESSED / "policy_change_summary.csv")

    first = quarterly.iloc[0]
    last = quarterly.iloc[-1]
    mpr_change = last["mpr_pct"] - first["mpr_pct"]
    crr_change = last["crr_prescribed_pct"] - first["crr_prescribed_pct"]
    credit_change = (last["credit_to_private_sector_ngbn"] / first["credit_to_private_sector_ngbn"] - 1) * 100

    car = float(fsi.loc["capital_adequacy_ratio", "value_pct"])
    npl = float(fsi.loc["npl_ratio", "value_pct"])
    lr = float(fsi.loc["liquidity_ratio", "value_pct"])
    car_bench = float(fsi.loc["capital_adequacy_ratio", "benchmark_pct"])
    npl_bench = float(fsi.loc["npl_ratio", "benchmark_pct"])
    lr_bench = float(fsi.loc["liquidity_ratio", "benchmark_pct"])

    rows = []
    for _, row in summary.iterrows():
        metric = row["metric"]
        if metric == "Credit to private sector":
            start_value = f"₦{row['start_value'] / 1000:.1f}tn"
            end_value = f"₦{row['end_value'] / 1000:.1f}tn"
        else:
            start_value = f"{row['start_value']:.1f}%"
            end_value = f"{row['end_value']:.1f}%"
        rows.append(
            "<tr><td>{metric}</td><td class='num'>{start}</td><td class='num'>{end}</td><td class='num'>{change}</td></tr>".format(
                metric=escape(metric),
                start=start_value,
                end=end_value,
                change=change_text(metric, float(row["change"])),
            )
        )

    narrative = (
        f"Capital and liquidity buffers remain above regulatory minima: CAR is {car:.2f}% "
        f"against a {car_bench:.0f}% minimum, and the liquidity ratio is {lr:.2f}% against {lr_bench:.0f}%. "
        f"Asset quality is the main pressure point: NPLs are {npl:.2f}%, above the {npl_bench:.0f}% benchmark. "
        f"Between {first['period']} and {last['period']}, the MPR rose by {mpr_change:.1f} percentage points "
        f"and the CRR by {crr_change:.1f} points, while credit to the private sector rose by {credit_change:.1f}%."
    )

    for chart in CHARTS:
        copy2(FIGURES / chart, DASHBOARD / chart)
        copy2(FIGURES / chart, DOCS / chart)

    html = Template(
        """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nigerian Banking Sector Health Check</title>
<link rel="stylesheet" href="dashboard.css">
</head>
<body>
<div class="dashboard">
  <header class="hero">
    <div>
      <div class="eyebrow">Banking sector monitor</div>
      <h1>Nigerian Banking Sector Health Check</h1>
      <p>Capital, liquidity and asset quality after the 2023 policy shift</p>
    </div>
    <div class="period">
      <span>Coverage</span>
      <strong>2013–2025</strong>
      <span style="margin-top:8px">Latest FSI: Q2 2026</span>
    </div>
  </header>

  <section class="kpis">
    <div class="kpi">
      <div class="label">Policy rate</div>
      <div class="value">$mpr%</div>
      <span class="meta">MPR · $last_period</span>
      <span class="move">$mpr_move since 2023Q1</span>
    </div>
    <div class="kpi">
      <div class="label">Cash reserve ratio</div>
      <div class="value">$crr%</div>
      <span class="meta">CRR · deposit money banks</span>
      <span class="move">$crr_move since 2023Q1</span>
    </div>
    <div class="kpi">
      <div class="label">Credit to private sector</div>
      <div class="value">₦$credit_tn tn</div>
      <span class="meta">$last_period</span>
      <span class="move">$credit_move since 2023Q1</span>
    </div>
    <div class="kpi">
      <div class="label">NPL ratio</div>
      <div class="value">$npl%</div>
      <span class="meta">Q2 2026 · benchmark $npl_bench%</span>
      <span class="move">Above prudential benchmark</span>
    </div>
  </section>

  <section class="panel summary">
    <h2>Risk read</h2>
    <p>$narrative</p>
    <div class="risk-grid">
      <div class="risk"><strong>Capital</strong><span>CAR $car% vs $car_bench% minimum.</span></div>
      <div class="risk"><strong>Liquidity</strong><span>Liquidity ratio $lr% vs $lr_bench% minimum.</span></div>
      <div class="risk"><strong>Asset quality</strong><span>NPL ratio $npl% vs $npl_bench% benchmark.</span></div>
    </div>
  </section>

  <div class="main-grid">
    <section class="panel primary">
      <h2>Policy rates after 2023</h2>
      <p class="kicker">MPR and CRR, quarterly</p>
      <div class="chart"><img src="policy_rates_2023_2025.png" alt="Policy rates after 2023"></div>
    </section>

    <section class="panel">
      <h2>Policy change since 2023Q1</h2>
      <p class="kicker">Direction and size of the shift</p>
      <table>
        <thead>
          <tr><th>Indicator</th><th class="num">2023Q1</th><th class="num">2025Q4</th><th class="num">Change</th></tr>
        </thead>
        <tbody>$rows</tbody>
      </table>
    </section>
  </div>

  <div class="chart-grid">
    <section class="panel">
      <h2>Liquidity and lending capacity</h2>
      <p class="kicker">Annual ratios, 2013–2025</p>
      <div class="chart"><img src="liquidity_and_lending.png" alt="Liquidity and lending ratios"></div>
    </section>

    <section class="panel">
      <h2>Credit to private sector</h2>
      <p class="kicker">Annual stock, naira trillion</p>
      <div class="chart"><img src="credit_to_private_sector.png" alt="Credit to private sector"></div>
    </section>

    <section class="panel">
      <h2>Latest soundness indicators</h2>
      <p class="kicker">Q2 2026 actual vs benchmark</p>
      <div class="chart"><img src="fsi_latest_q2_2026.png" alt="Latest financial soundness indicators"></div>
    </section>

    <section class="panel">
      <h2>Change since 2023Q1</h2>
      <p class="kicker">Quarterly percentage-point change</p>
      <div class="chart"><img src="banking_indicator_heatmap.png" alt="Banking indicator heatmap"></div>
    </section>
  </div>

  <footer>
    <span>Source: Central Bank of Nigeria Statistical Bulletin and Economic Report.</span>
    <span>Latest financial soundness indicators: Q2 2026.</span>
  </footer>
</div>
</body>
</html>
"""
    ).substitute(
        mpr=fmt(float(last["mpr_pct"]), 2),
        crr=fmt(float(last["crr_prescribed_pct"]), 1),
        credit_tn=fmt(float(last["credit_to_private_sector_ngbn"]) / 1000, 1),
        npl=fmt(npl, 2),
        npl_bench=fmt(npl_bench, 0),
        car=fmt(car, 2),
        car_bench=fmt(car_bench, 0),
        lr=fmt(lr, 2),
        lr_bench=fmt(lr_bench, 0),
        last_period=escape(str(last["period"])),
        mpr_move=f"{mpr_change:+.1f}pp",
        crr_move=f"{crr_change:+.1f}pp",
        credit_move=f"+{credit_change:.1f}%",
        narrative=escape(narrative),
        rows="".join(rows),
    )

    (DASHBOARD / "index.html").write_text(html, encoding="utf-8")
    (DOCS / "dashboard.html").write_text(html, encoding="utf-8")
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    print("Wrote dashboard/index.html, docs/dashboard.html and docs/index.html")


if __name__ == "__main__":
    main()
