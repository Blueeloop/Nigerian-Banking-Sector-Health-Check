# Data notes

## Source

Nigerian banking sector health check using official Central Bank of Nigeria publications.

Primary sources:

- [CBN Annual Statistical Bulletin](https://www.cbn.gov.ng/documents/Statbulletin.html)
- [CBN Quarterly Statistical Bulletin](https://www.cbn.gov.ng/documents/QuarterlyStatbulletin.html)
- [CBN Monetary Policy Decisions](https://www.cbn.gov.ng/MonetaryPolicy/Decisions.html)
- [CBN Money and Credit Statistics](https://www.cbn.gov.ng/rates/mnycredit.html)

Last checked: 2026-11-28.

## Raw files

| File | Source | Main use |
|---|---|---|
| `data/raw/cbn_2025_financial_statistics.xlsx` | 2025 Annual Statistical Bulletin, Financial Statistics | MPR, CRR, liquidity ratio and credit to private sector |
| `data/raw/cbn_2025_explanatory_notes.pdf` | 2025 Annual Statistical Bulletin, Contents and Explanatory Notes | Definitions, coverage and methodology |
| `data/raw/cbn_2026_q2_economic_report.pdf` | CBN Economic Report, Q2 2026 | Capital adequacy, NPL ratio and current financial soundness indicators |

## Indicator mapping

| Indicator | CBN table or section | Notes |
|---|---|---|
| Monetary Policy Rate | Financial Statistics workbook, sheet `A11` | Table A.11: Money Market Interest Rates |
| Cash Reserve Ratio | Financial Statistics workbook, sheet `A13 ` | Table A.13: Selected Financial Ratios of Commercial Banks |
| Liquidity ratio | Financial Statistics workbook, sheet `A13 ` | Actual and prescribed minimum are both shown |
| Credit to private sector | Financial Statistics workbook, sheet `A1.3` | Column `CPS` in Table A.1.3: Quarterly Monetary Aggregates |
| Non-performing loans ratio | Q2 2026 Economic Report | Financial Soundness Indicators section |
| Capital adequacy ratio | Q2 2026 Economic Report | Financial Soundness Indicators section |

## Processed outputs

- `data/processed/banking_panel_annual.csv`: 13 annual rows, 2013–2025.
- `data/processed/banking_panel_quarterly.csv`: 12 quarterly rows, 2023Q1–2025Q4.
- `data/processed/fsi_latest.csv`: latest capital adequacy, NPL and liquidity ratios from Q2 2026.

The annual panel starts in 2013 because earlier years do not have complete reporting for all selected ratio columns.

## Processing rules

- Use sector-level CBN series only; do not mix bank-level and consolidated bank data.
- Treat MPR, CRR, liquidity ratio, NPL ratio and capital adequacy ratio as percentage measures.
- Treat credit to private sector as a stock measure in naira billions.
- Keep stock and flow/rate variables on separate axes and avoid interpreting them as the same unit.
- Record policy changes from 2023 onward separately from long-run ratio movements.
- Do not interpolate missing values unless explicitly documented.
- Check explanatory notes before comparing definitions across years.

## Watch outs

- The `A13 ` worksheet name contains a trailing space.
- CBN definitions and prudential benchmarks can change over time.
- Economic Reports provide current soundness indicators, while the Statistical Bulletin provides longer historical series.
- Annual and quarterly publications may use different vintages; note the publication used for each indicator.
- CPI, exchange-rate and inflation adjustments are not applied to monetary balances in this stage.
