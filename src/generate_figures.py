from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"

NAVY = "#0f2a43"
BLUE = "#2f6f9f"
TEAL = "#0f8b8d"
ORANGE = "#e07a2f"
RED = "#c0392b"
GREEN = "#2e7d32"
GREY = "#6b7280"
GRID = "#dbe3ec"

plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#cbd5e1",
        "axes.labelcolor": "#334155",
        "axes.titlecolor": NAVY,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "xtick.color": "#475569",
        "ytick.color": "#475569",
        "text.color": "#0f172a",
        "font.size": 10,
        "grid.color": GRID,
        "grid.alpha": 0.8,
        "legend.frameon": False,
    }
)


def save(fig: plt.Figure, filename: str) -> None:
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Wrote reports/figures/{filename}")


def policy_rates(quarterly: pd.DataFrame) -> None:
    q = quarterly.copy()
    q["date"] = pd.to_datetime(q["date"])

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(q["date"], q["mpr_pct"], color=RED, linewidth=2.8, marker="o", label="MPR")
    ax.plot(q["date"], q["crr_prescribed_pct"], color=BLUE, linewidth=2.4, marker="o", label="CRR (DMB)")
    ax.plot(
        q["date"],
        q["crr_public_sector_pct"],
        color=ORANGE,
        linewidth=2.0,
        linestyle="--",
        marker="o",
        label="CRR (public sector)",
    )

    ax.axvline(pd.Timestamp("2024-01-01"), color=GREY, linewidth=1, linestyle=":")
    ax.annotate(
        "MPR raised to 24.75%",
        xy=(pd.Timestamp("2024-03-31"), 24.75),
        xytext=(pd.Timestamp("2024-05-15"), 18.5),
        arrowprops={"arrowstyle": "->", "color": GREY, "lw": 1},
        fontsize=9,
        color=NAVY,
    )
    ax.annotate(
        "CRR cut to 45%\npublic-sector CRR 75%",
        xy=(pd.Timestamp("2025-09-30"), 75),
        xytext=(pd.Timestamp("2025-02-01"), 68),
        arrowprops={"arrowstyle": "->", "color": GREY, "lw": 1},
        fontsize=9,
        color=NAVY,
    )

    ax.set_title("Policy rates after the 2023 shift")
    ax.set_ylabel("Per cent")
    ax.set_xlabel("")
    ax.set_ylim(0, 82)
    ax.legend(loc="upper left", ncol=3)
    ax.grid(axis="y")
    save(fig, "policy_rates_2023_2025.png")


def liquidity_and_lending(annual: pd.DataFrame) -> None:
    a = annual.copy()
    a["date"] = pd.to_datetime(a["date"])

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(a["date"], a["liquidity_ratio_pct"], color=TEAL, linewidth=2.6, marker="o", label="Liquidity ratio")
    ax.plot(a["date"], a["loan_to_deposit_ratio_pct"], color=ORANGE, linewidth=2.6, marker="o", label="Loan-to-deposit ratio")
    ax.axhline(30, color=GREY, linewidth=1.2, linestyle="--", label="Liquidity minimum (30%)")
    ax.fill_between(a["date"], 0, a["liquidity_ratio_pct"], color=TEAL, alpha=0.08)
    ax.set_title("Bank liquidity and lending capacity")
    ax.set_ylabel("Per cent")
    ax.set_ylim(0, 112)
    ax.legend(loc="upper left", ncol=3)
    ax.grid(axis="y")
    save(fig, "liquidity_and_lending.png")


def credit_private_sector(annual: pd.DataFrame) -> None:
    a = annual.copy()
    a["date"] = pd.to_datetime(a["date"])
    credit = a["credit_to_private_sector_ngbn"] / 1000

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(a["date"], credit, color=NAVY, linewidth=2.8, marker="o")
    ax.fill_between(a["date"], 0, credit, color=BLUE, alpha=0.16)
    ax.set_title("Credit to the private sector")
    ax.set_ylabel("Naira trillion")
    ax.set_xlabel("")
    ax.set_ylim(0, credit.max() * 1.18)
    ax.grid(axis="y")

    start = credit.iloc[0]
    end = credit.iloc[-1]
    growth = (end / start - 1) * 100
    ax.annotate(
        f"{growth:.0f}% increase\nsince {int(a['year'].iloc[0])}",
        xy=(a["date"].iloc[-1], end),
        xytext=(a["date"].iloc[-4], end * 0.55),
        arrowprops={"arrowstyle": "->", "color": GREY, "lw": 1},
        fontsize=10,
        color=NAVY,
    )
    save(fig, "credit_to_private_sector.png")


def latest_fsi(fsi: pd.DataFrame) -> None:
    labels = {
        "capital_adequacy_ratio": "Capital adequacy",
        "npl_ratio": "NPL ratio",
        "liquidity_ratio": "Liquidity ratio",
    }
    order = ["capital_adequacy_ratio", "npl_ratio", "liquidity_ratio"]
    data = fsi.set_index("indicator").reindex(order)
    y = np.arange(len(order))
    colors = [GREEN, RED, TEAL]

    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    ax.barh(y + 0.18, data["value_pct"], height=0.34, color=colors, label="Q2 2026")
    ax.barh(y - 0.18, data["benchmark_pct"], height=0.34, color="#cbd5e1", label="Prudential benchmark")

    for index, row in data.iterrows():
        position = order.index(index)
        ax.text(row["value_pct"] + 1, position + 0.18, f"{row['value_pct']:.2f}%", va="center", fontsize=9, color=NAVY)
        ax.text(row["benchmark_pct"] + 1, position - 0.18, f"{row['benchmark_pct']:.2f}%", va="center", fontsize=9, color=GREY)

    ax.set_yticks(y)
    ax.set_yticklabels([labels[item] for item in order])
    ax.set_xlim(0, 80)
    ax.set_xlabel("Per cent")
    ax.set_title("Latest financial soundness indicators, Q2 2026")
    ax.legend(loc="lower right", ncol=2)
    ax.grid(axis="x")
    save(fig, "fsi_latest_q2_2026.png")


def indicator_heatmap(quarterly: pd.DataFrame) -> None:
    q = quarterly.copy()
    columns = ["mpr_pct", "crr_prescribed_pct", "liquidity_ratio_pct", "loan_to_deposit_ratio_pct"]
    labels = ["MPR", "CRR (DMB)", "Liquidity ratio", "Loan-to-deposit ratio"]
    changes = q[columns] - q[columns].iloc[0]
    matrix = changes.to_numpy().T

    fig, ax = plt.subplots(figsize=(12, 4.8))
    image = ax.imshow(matrix, aspect="auto", cmap="RdBu_r", vmin=-15, vmax=15)
    ax.set_xticks(np.arange(len(q)))
    ax.set_xticklabels(q["period"], rotation=0, fontsize=9)
    ax.set_yticks(np.arange(len(labels)))
    ax.set_yticklabels(labels)
    ax.set_title("Change since 2023Q1")
    ax.set_xlabel("")
    ax.grid(False)

    for row in range(matrix.shape[0]):
        for col in range(matrix.shape[1]):
            value = matrix[row, col]
            color = "white" if abs(value) > 8 else NAVY
            ax.text(col, row, f"{value:+.1f}", ha="center", va="center", fontsize=8.5, color=color)

    colorbar = fig.colorbar(image, ax=ax, pad=0.02)
    colorbar.set_label("Percentage-point change")
    save(fig, "banking_indicator_heatmap.png")


def policy_summary(annual: pd.DataFrame, quarterly: pd.DataFrame, fsi: pd.DataFrame) -> None:
    first = quarterly.iloc[0]
    last = quarterly.iloc[-1]
    rows = [
        {"metric": "MPR", "start": first["period"], "end": last["period"], "start_value": first["mpr_pct"], "end_value": last["mpr_pct"], "change": last["mpr_pct"] - first["mpr_pct"], "unit": "percentage points"},
        {"metric": "CRR (DMB)", "start": first["period"], "end": last["period"], "start_value": first["crr_prescribed_pct"], "end_value": last["crr_prescribed_pct"], "change": last["crr_prescribed_pct"] - first["crr_prescribed_pct"], "unit": "percentage points"},
        {"metric": "Liquidity ratio", "start": first["period"], "end": last["period"], "start_value": first["liquidity_ratio_pct"], "end_value": last["liquidity_ratio_pct"], "change": last["liquidity_ratio_pct"] - first["liquidity_ratio_pct"], "unit": "percentage points"},
        {"metric": "Loan-to-deposit ratio", "start": first["period"], "end": last["period"], "start_value": first["loan_to_deposit_ratio_pct"], "end_value": last["loan_to_deposit_ratio_pct"], "change": last["loan_to_deposit_ratio_pct"] - first["loan_to_deposit_ratio_pct"], "unit": "percentage points"},
        {"metric": "Credit to private sector", "start": first["period"], "end": last["period"], "start_value": first["credit_to_private_sector_ngbn"], "end_value": last["credit_to_private_sector_ngbn"], "change": (last["credit_to_private_sector_ngbn"] / first["credit_to_private_sector_ngbn"] - 1) * 100, "unit": "per cent"},
    ]
    summary = pd.DataFrame(rows)
    summary.to_csv(PROCESSED / "policy_change_summary.csv", index=False)

    latest = fsi.copy()
    latest.to_csv(PROCESSED / "fsi_latest.csv", index=False)
    print("Wrote data/processed/policy_change_summary.csv")


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    annual = pd.read_csv(PROCESSED / "banking_panel_annual.csv")
    quarterly = pd.read_csv(PROCESSED / "banking_panel_quarterly.csv")
    fsi = pd.read_csv(PROCESSED / "fsi_latest.csv")

    policy_rates(quarterly)
    liquidity_and_lending(annual)
    credit_private_sector(annual)
    latest_fsi(fsi)
    indicator_heatmap(quarterly)
    policy_summary(annual, quarterly, fsi)


if __name__ == "__main__":
    main()
