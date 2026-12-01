# Nigerian Banking Sector Health Check

This project assesses the health of the Nigerian banking sector across capital, liquidity and asset quality, and tracks how the main policy and credit indicators changed after the 2023 policy shifts. It uses official Central Bank of Nigeria publications and presents the results as a one-page dashboard, comparative charts and a short risk memo.

## Dashboard

The dashboard brings the main signals into one view: policy-rate changes, liquidity and lending ratios, credit to the private sector, latest soundness indicators and a risk read.

[Open the live dashboard](https://blueeloop.github.io/Nigerian-Banking-Sector-Health-Check/)


## Research question

How healthy is the banking sector on capital, liquidity and asset quality, and what changed after the 2023 policy shifts?

## Why this matters

Bank capital, liquidity and asset quality are core measures of financial-sector resilience. Looking at them together shows whether the sector has buffers to absorb shocks and whether credit growth is accompanied by rising risk.

## Data and scope

The analysis uses official Central Bank of Nigeria sources:

- Annual Statistical Bulletin, 2025 Financial Statistics.
- Annual Statistical Bulletin, 2025 Explanatory Notes.
- Economic Report, Q2 2026.
- Monetary Policy Decisions.

The annual panel covers 2013–2025. The quarterly policy panel covers 2023Q1–2025Q4. The latest financial soundness indicators are a Q2 2026 snapshot. Raw CBN files are downloaded by `src/fetch_cbn.py` and excluded from version control.

## Indicators

- Monetary Policy Rate (MPR).
- Cash Reserve Ratio (CRR).
- Liquidity ratio.
- Loan-to-deposit ratio.
- Credit to the private sector.
- Capital adequacy ratio (CAR).
- Non-performing loans (NPL) ratio.

## Approach

1. Downloaded the official CBN Financial Statistics workbook, explanatory notes and Q2 2026 Economic Report.
2. Extracted the policy, liquidity, credit and soundness tables.
3. Built a clean annual panel for 2013–2025 and a quarterly panel for 2023Q1–2025Q4.
4. Parsed the latest CAR, NPL and liquidity ratios from the Economic Report.
5. Produced comparative charts, a change heatmap and a one-page dashboard.
6. Wrote a short risk narrative focused on capital, liquidity and asset quality.

## Headline findings

- The MPR rose from **18.00% in 2023Q1** to **27.00% in 2025Q4**, with a peak of **27.50%**.
- The CRR for deposit money banks rose from **32.5%** to **45.0%**; the public-sector CRR reached **75.0%**.
- Credit to the private sector rose from **₦44.3 trillion** to **₦94.2 trillion**, an increase of **112.8%**.
- The liquidity ratio rose from **51.3%** to **58.9%**, while the loan-to-deposit ratio fell from **59.8%** to **48.1%**.
- The latest capital adequacy ratio is **13.15%**, above the **10%** minimum.
- The latest liquidity ratio is **71.18%**, above the **30%** minimum.
- The latest NPL ratio is **9.94%**, above the **5%** benchmark.

## Risk read

Capital and liquidity buffers remain above regulatory minima, but asset quality is the main pressure point. NPLs are close to double the prudential benchmark even as CAR and liquidity remain above their thresholds.

The patterns are descriptive: the data show what moved together, not proof that policy caused the changes.

## Why the thresholds matter

- **10% CAR:** the regulatory capital buffer. Higher ratios give banks more loss-absorbing capacity.
- **30% liquidity ratio:** the short-term liquidity buffer. Higher ratios imply more liquid assets relative to liabilities.
- **5% NPL benchmark:** the asset-quality threshold. Ratios above it signal higher credit risk and potential pressure on capital.

## What to watch

- Whether the NPL ratio moves back toward 5% or stays near double digits.
- Whether CAR holds above 10% if asset quality weakens.
- Whether liquidity stays comfortable while the CRR remains high.
- Whether credit growth continues without a matching rise in NPLs.

## Visual highlights

![Liquidity and lending capacity](reports/figures/liquidity_and_lending.png)

Liquidity improved over the period while the loan-to-deposit ratio declined, suggesting stronger liquidity buffers alongside slower lending relative to deposits.

![Credit to private sector](reports/figures/credit_to_private_sector.png)

Credit to the private sector expanded strongly, especially after 2022.

![Latest financial soundness indicators](reports/figures/fsi_latest_q2_2026.png)

Capital and liquidity are above minimum thresholds; the NPL ratio is the outlier.

Read the [risk memo](reports/memo.md) for the full interpretation.

## Tech stack

- **Python:** data download, extraction, panel construction and figure generation.
- **pandas:** table cleaning and panel assembly.
- **openpyxl:** reading CBN Excel tables.
- **pdfplumber:** extracting the latest indicators from the Economic Report.
- **matplotlib:** charts and heatmap.
- **HTML:** dashboard structure and content.
- **CSS:** responsive layout and dark dashboard theme.

View the [analysis scripts](src/), [dashboard source](dashboard/) and [data notes](notes/data_notes.md).

## Repository structure

```text
Nigerian-Banking-Sector-Health-Check/
├── README.md
├── requirements.txt
├── .gitattributes
├── .gitignore
├── data/
│   ├── raw/
│   │   ├── cbn_2025_financial_statistics.xlsx
│   │   ├── cbn_2025_explanatory_notes.pdf
│   │   └── cbn_2026_q2_economic_report.pdf
│   └── processed/
│       ├── banking_panel_annual.csv
│       ├── banking_panel_quarterly.csv
│       ├── fsi_latest.csv
│       └── policy_change_summary.csv
├── src/
│   ├── fetch_cbn.py
│   ├── build_panel.py
│   ├── generate_figures.py
│   └── build_dashboard.py
├── dashboard/
│   ├── index.html
│   ├── dashboard.css
│   └── *.png
├── docs/
│   ├── index.html
│   ├── dashboard.html
│   ├── dashboard.css
│   └── *.png
├── reports/
│   ├── memo.md
│   └── figures/
│       ├── policy_rates_2023_2025.png
│       ├── liquidity_and_lending.png
│       ├── credit_to_private_sector.png
│       ├── fsi_latest_q2_2026.png
│       └── banking_indicator_heatmap.png
└── notes/
    └── data_notes.md
```

## Reproducing the analysis

```powershell
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

py -3 src/fetch_cbn.py
py -3 src/build_panel.py
py -3 src/generate_figures.py
py -3 src/build_dashboard.py
```

## Limitations

- The analysis is descriptive and should not be interpreted as causal.
- Statistical Bulletin and Economic Report indicators may use different vintages and definitions.
- The latest soundness indicators are a Q2 2026 snapshot, not a full quarterly series.
- Sector-level ratios do not capture differences between individual banks.
- Stock measures such as credit to the private sector are not directly comparable with percentage ratios.

## Sources

- [CBN Annual Statistical Bulletin](https://www.cbn.gov.ng/documents/Statbulletin.html)
- [CBN Quarterly Statistical Bulletin](https://www.cbn.gov.ng/documents/QuarterlyStatbulletin.html)
- [CBN Monetary Policy Decisions](https://www.cbn.gov.ng/MonetaryPolicy/Decisions.html)
- [CBN Money and Credit Statistics](https://www.cbn.gov.ng/rates/mnycredit.html)

Source definitions and handling rules are documented in the [data notes](notes/data_notes.md).

## Processed data dictionary

All processed files are in `data/processed/`.

- `banking_panel_annual.csv` (13 rows, 2013-2025): `year`, year-end `date`, `mpr_pct`, `crr_prescribed_pct`, `crr_public_sector_pct`, `liquidity_ratio_pct`, `loan_to_deposit_ratio_pct` and `credit_to_private_sector_ngbn`.
- `banking_panel_quarterly.csv` (12 rows): the same indicators keyed by `period` (`2023Q1` to `2025Q4`) and quarter-end `date`.
- `liquidity_ratio_min_pct` (30) and `loan_to_deposit_ratio_max_pct` (80) are regulatory reference columns, not observed bank ratios.
- `fsi_latest.csv` (3 rows): Q2 2026 snapshots for `liquidity_ratio`, `capital_adequacy_ratio` and `npl_ratio`, with `value_pct`, `previous_value_pct` and `benchmark_pct`.
- `policy_change_summary.csv` (5 rows): precomputed changes with `metric`, `start`, `end`, `start_value`, `end_value`, `change` and `unit`. Rate changes are in percentage points; the credit-growth row is in per cent. `credit_to_private_sector_ngbn` is in naira billions.
