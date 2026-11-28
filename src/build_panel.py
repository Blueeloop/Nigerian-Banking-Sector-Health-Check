from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
WORKBOOK = RAW / "cbn_2025_financial_statistics.xlsx"
ECONOMIC_REPORT = RAW / "cbn_2026_q2_economic_report.pdf"
START_YEAR = 2013
START_PERIOD = "2023Q1"


def clean_label(value: object) -> str:
    return str(value).strip().replace("*", "").replace("\n", " ") if pd.notna(value) else ""


def quarter_period(year: int | None, value: object) -> str | None:
    label = clean_label(value)
    match = re.fullmatch(r"Q([1-4])", label)
    if not match or year is None:
        return None
    return f"{year}Q{match.group(1)}"


def extract_a11() -> pd.DataFrame:
    sheet = pd.read_excel(WORKBOOK, sheet_name="A11", header=None)
    rows = []
    year = None
    for _, row in sheet.iterrows():
        label = clean_label(row.iloc[0])
        year_match = re.fullmatch(r"(19|20)\d{2}", label)
        if year_match:
            year = int(label)
            continue
        period = quarter_period(year, row.iloc[0])
        if period is None:
            continue
        value = pd.to_numeric(row.iloc[2], errors="coerce")
        if pd.notna(value):
            rows.append({"period": period, "mpr_pct": value})
    return pd.DataFrame(rows)


def extract_a13() -> pd.DataFrame:
    sheet = pd.read_excel(WORKBOOK, sheet_name="A13 ", header=None)
    rows = []
    year = None
    for _, row in sheet.iterrows():
        label = clean_label(row.iloc[0])
        year_match = re.fullmatch(r"(19|20)\d{2}", label)
        if year_match:
            year = int(label)
            continue
        period = quarter_period(year, row.iloc[0])
        if period is None:
            continue
        values = {
            "liquidity_ratio_pct": pd.to_numeric(row.iloc[1], errors="coerce"),
            "liquidity_ratio_min_pct": pd.to_numeric(row.iloc[2], errors="coerce"),
            "crr_prescribed_pct": pd.to_numeric(row.iloc[3], errors="coerce"),
            "crr_public_sector_pct": pd.to_numeric(row.iloc[4], errors="coerce"),
            "loan_to_deposit_ratio_pct": pd.to_numeric(row.iloc[5], errors="coerce"),
            "loan_to_deposit_ratio_max_pct": pd.to_numeric(row.iloc[6], errors="coerce"),
        }
        if pd.notna(values["liquidity_ratio_pct"]):
            rows.append({"period": period, **values})
    return pd.DataFrame(rows)


def extract_a13_cps() -> pd.DataFrame:
    sheet = pd.read_excel(WORKBOOK, sheet_name="A1.3", header=None)
    rows = []
    year = None
    for _, row in sheet.iterrows():
        label = clean_label(row.iloc[0])
        year_match = re.match(r"^((19|20)\d{2})", label)
        if year_match:
            year = int(year_match.group(1))
            continue
        period = quarter_period(year, row.iloc[0])
        if period is None:
            continue
        value = pd.to_numeric(row.iloc[3], errors="coerce")
        if pd.notna(value):
            rows.append({"period": period, "credit_to_private_sector_ngbn": value})
    return pd.DataFrame(rows)


def extract_a11_annual() -> pd.DataFrame:
    sheet = pd.read_excel(WORKBOOK, sheet_name="A11", header=None)
    rows = []
    for _, row in sheet.iterrows():
        label = clean_label(row.iloc[0])
        if not re.fullmatch(r"(19|20)\d{2}", label):
            continue
        value = pd.to_numeric(row.iloc[2], errors="coerce")
        if pd.notna(value):
            rows.append({"year": int(label), "mpr_pct": value})
    return pd.DataFrame(rows)


def extract_a13_annual() -> pd.DataFrame:
    sheet = pd.read_excel(WORKBOOK, sheet_name="A13 ", header=None)
    rows = []
    for _, row in sheet.iterrows():
        label = clean_label(row.iloc[0])
        if not re.fullmatch(r"(19|20)\d{2}", label):
            continue
        values = {
            "liquidity_ratio_pct": pd.to_numeric(row.iloc[1], errors="coerce"),
            "liquidity_ratio_min_pct": pd.to_numeric(row.iloc[2], errors="coerce"),
            "crr_prescribed_pct": pd.to_numeric(row.iloc[3], errors="coerce"),
            "crr_public_sector_pct": pd.to_numeric(row.iloc[4], errors="coerce"),
            "loan_to_deposit_ratio_pct": pd.to_numeric(row.iloc[5], errors="coerce"),
            "loan_to_deposit_ratio_max_pct": pd.to_numeric(row.iloc[6], errors="coerce"),
        }
        if pd.notna(values["liquidity_ratio_pct"]):
            rows.append({"year": int(label), **values})
    return pd.DataFrame(rows)


def extract_a13_cps_annual() -> pd.DataFrame:
    quarterly = extract_a13_cps()
    rows = []
    for _, row in quarterly.iterrows():
        if not row["period"].endswith("Q4"):
            continue
        rows.append(
            {
                "year": int(row["period"][:4]),
                "credit_to_private_sector_ngbn": row["credit_to_private_sector_ngbn"],
            }
        )
    return pd.DataFrame(rows)


def report_text() -> str:
    with pdfplumber.open(ECONOMIC_REPORT) as pdf:
        text = "\n".join((page.extract_text() or "") for page in pdf.pages)
    return text.replace("’", "'").replace("–", "-")


def extract_fsi() -> pd.DataFrame:
    text = report_text()
    lr = re.search(
        r"liquidity ratio \(LR\) increased by [\d.]+\s+percentage\s+points? to ([\d.]+) per cent from ([\d.]+) per cent",
        text,
        re.I,
    )
    car = re.search(
        r"capital adequacy ratio \(CAR\) declined marginally by [\d.]+\s+percentage\s+points? to ([\d.]+) per cent from ([\d.]+) per cent",
        text,
        re.I,
    )
    npl = re.search(
        r"non-performing loans \(NPLs\) ratio was unchanged at ([\d.]+) per cent",
        text,
        re.I,
    )
    lr_benchmark = re.search(r"above the\s+([\d.]+) per cent regulatory minimum threshold", text, re.I)
    car_benchmark = re.search(r"above the\s+([\d.]+) per cent minimum regulatory threshold", text, re.I)
    npl_benchmark = re.search(r"above the\s+([\d.]+) per cent prudential benchmark", text, re.I)

    if not all([lr, car, npl, lr_benchmark, car_benchmark, npl_benchmark]):
        raise RuntimeError("Could not parse financial soundness indicators from the Economic Report")

    return pd.DataFrame(
        [
            {
                "indicator": "liquidity_ratio",
                "period": "2026Q2",
                "value_pct": float(lr.group(1)),
                "previous_value_pct": float(lr.group(2)),
                "benchmark_pct": float(lr_benchmark.group(1)),
            },
            {
                "indicator": "capital_adequacy_ratio",
                "period": "2026Q2",
                "value_pct": float(car.group(1)),
                "previous_value_pct": float(car.group(2)),
                "benchmark_pct": float(car_benchmark.group(1)),
            },
            {
                "indicator": "npl_ratio",
                "period": "2026Q2",
                "value_pct": float(npl.group(1)),
                "previous_value_pct": float(npl.group(1)),
                "benchmark_pct": float(npl_benchmark.group(1)),
            },
        ]
    )


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)

    quarterly = (
        extract_a11()
        .merge(extract_a13(), on="period", how="outer")
        .merge(extract_a13_cps(), on="period", how="outer")
        .sort_values("period")
        .reset_index(drop=True)
    )
    quarterly = quarterly[quarterly["period"] >= START_PERIOD].copy()
    quarterly["date"] = quarterly["period"].apply(lambda value: pd.Period(value, freq="Q").end_time.date())

    annual = (
        extract_a11_annual()
        .merge(extract_a13_annual(), on="year", how="outer")
        .merge(extract_a13_cps_annual(), on="year", how="outer")
        .sort_values("year")
        .reset_index(drop=True)
    )
    annual = annual[annual["year"] >= START_YEAR].copy()
    annual["date"] = pd.to_datetime(annual["year"].astype(str) + "-12-31").dt.date

    measure_columns = [
        "mpr_pct",
        "crr_prescribed_pct",
        "crr_public_sector_pct",
        "liquidity_ratio_pct",
        "liquidity_ratio_min_pct",
        "loan_to_deposit_ratio_pct",
        "loan_to_deposit_ratio_max_pct",
        "credit_to_private_sector_ngbn",
    ]
    quarterly = quarterly[["period", "date", *measure_columns]]
    annual = annual[["year", "date", *measure_columns]]

    annual.to_csv(PROCESSED / "banking_panel_annual.csv", index=False)
    quarterly.to_csv(PROCESSED / "banking_panel_quarterly.csv", index=False)
    extract_fsi().to_csv(PROCESSED / "fsi_latest.csv", index=False)

    print(f"Wrote banking_panel_annual.csv ({len(annual)} rows)")
    print(f"Year range: {annual['year'].iloc[0]} to {annual['year'].iloc[-1]}")
    print(annual[measure_columns].isna().sum().to_string())
    print(f"Wrote banking_panel_quarterly.csv ({len(quarterly)} rows)")
    print(f"Period range: {quarterly['period'].iloc[0]} to {quarterly['period'].iloc[-1]}")
    print(quarterly[measure_columns].isna().sum().to_string())


if __name__ == "__main__":
    main()
