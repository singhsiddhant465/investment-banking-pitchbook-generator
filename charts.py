"""
charts.py
Generates the chart images (PNG) that get embedded into the PDF pitchbook.
Uses matplotlib in the non-interactive "Agg" backend so it works headlessly.
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from config import CHARTS_DIR

# Consistent, professional-looking style across all charts
plt.rcParams.update({
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#333333",
    "figure.facecolor": "white",
})

NAVY = "#1f3a5f"
GOLD = "#c9972a"
GREY = "#8a8a8a"


def _billions(values):
    return [v / 1e9 if v is not None else None for v in values]


def plot_revenue_ebitda_trend(ticker: str, years, revenue, ebitda) -> str:
    """Grouped bar chart: revenue vs EBITDA by year, in $B."""
    os.makedirs(CHARTS_DIR, exist_ok=True)

    years_rev = list(reversed(years))
    rev = list(reversed(_billions(revenue)))
    ebd = list(reversed(_billions(ebitda)))

    x = range(len(years_rev))
    width = 0.35

    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.bar([i - width / 2 for i in x], rev, width, label="Revenue", color=NAVY)
    ax.bar([i + width / 2 for i in x], ebd, width, label="EBITDA", color=GOLD)

    ax.set_xticks(list(x))
    ax.set_xticklabels(years_rev)
    ax.set_ylabel("$ Billions")
    ax.set_title(f"{ticker.upper()} — Revenue vs. EBITDA Trend")
    ax.legend(frameon=False)
    fig.tight_layout()

    path = os.path.join(CHARTS_DIR, f"{ticker.lower()}_revenue_ebitda.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_margin_trend(ticker: str, years, revenue, net_income) -> str:
    """Line chart: net margin % over time."""
    os.makedirs(CHARTS_DIR, exist_ok=True)

    years_rev = list(reversed(years))
    margins = []
    for rev, ni in zip(reversed(revenue), reversed(net_income)):
        if rev and ni is not None and rev != 0:
            margins.append(100 * ni / rev)
        else:
            margins.append(None)

    fig, ax = plt.subplots(figsize=(6, 2.8))
    ax.plot(years_rev, margins, marker="o", color=NAVY, linewidth=2)
    ax.set_ylabel("Net Margin (%)")
    ax.set_title(f"{ticker.upper()} — Net Margin Trend")
    fig.tight_layout()

    path = os.path.join(CHARTS_DIR, f"{ticker.lower()}_margin_trend.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_key_ratios(ticker: str, ratios: dict) -> str:
    """Horizontal bar chart of a handful of key ratios that are on a
    comparable percentage-like scale (margins, ROE, ROA)."""
    os.makedirs(CHARTS_DIR, exist_ok=True)

    labels_keys = [
        ("Gross Margin", "gross_margin"),
        ("Operating Margin", "operating_margin"),
        ("Profit Margin", "profit_margin"),
        ("Return on Equity", "return_on_equity"),
        ("Return on Assets", "return_on_assets"),
    ]
    labels, values = [], []
    for label, key in labels_keys:
        v = ratios.get(key)
        if v is not None:
            labels.append(label)
            values.append(v * 100)

    fig, ax = plt.subplots(figsize=(6, 2.8))
    if values:
        ax.barh(labels, values, color=NAVY)
    ax.set_xlabel("%")
    ax.set_title(f"{ticker.upper()} — Key Profitability Ratios")
    fig.tight_layout()

    path = os.path.join(CHARTS_DIR, f"{ticker.lower()}_ratios.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
