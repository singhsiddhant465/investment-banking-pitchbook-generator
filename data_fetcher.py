"""
data_fetcher.py
Pulls company profile, financial statements, computed ratios, and recent news
from Yahoo Finance via the yfinance library. This is the "pulling data from
APIs/databases and presenting it in consumable format" piece of the pipeline.

All functions return plain dicts/lists so the rest of the pipeline (LLM writer,
charts, PDF builder) never has to know where the data came from. That also
makes it easy to swap in `sample_data.py` for offline testing/demo mode.
"""

from __future__ import annotations
import datetime as dt
from typing import Any

import yfinance as yf

from config import FINANCIAL_HISTORY_YEARS


def get_company_profile(ticker: str) -> dict[str, Any]:
    """Basic company profile: name, sector, industry, description, key stats."""
    t = yf.Ticker(ticker)
    info = t.info or {}

    return {
        "ticker": ticker.upper(),
        "name": info.get("longName") or info.get("shortName") or ticker.upper(),
        "sector": info.get("sector", "N/A"),
        "industry": info.get("industry", "N/A"),
        "website": info.get("website", "N/A"),
        "employees": info.get("fullTimeEmployees", "N/A"),
        "description": info.get("longBusinessSummary", ""),
        "market_cap": info.get("marketCap"),
        "current_price": info.get("currentPrice"),
        "currency": info.get("currency", "USD"),
    }


def get_financials(ticker: str) -> dict[str, Any]:
    """
    Pulls the last few years of revenue, EBITDA, and computes standard ratios.
    yfinance exposes annual financials as a DataFrame with years as columns
    (most recent first), which we normalize into ordinary Python lists here.
    """
    t = yf.Ticker(ticker)
    info = t.info or {}

    income_stmt = t.financials  # annual income statement
    balance_sheet = t.balance_sheet

    years, revenue, ebitda, net_income = [], [], [], []

    if income_stmt is not None and not income_stmt.empty:
        cols = list(income_stmt.columns)[:FINANCIAL_HISTORY_YEARS]
        for col in cols:
            year = col.year if hasattr(col, "year") else str(col)
            years.append(year)
            revenue.append(_safe_row(income_stmt, "Total Revenue", col))
            ebitda.append(_safe_row(income_stmt, "EBITDA", col))
            net_income.append(_safe_row(income_stmt, "Net Income", col))

        # yfinance doesn't always expose an explicit EBITDA row; fall back to
        # Operating Income + Depreciation & Amortization if it's missing.
        if all(v is None for v in ebitda):
            op_income = [_safe_row(income_stmt, "Operating Income", c) for c in cols]
            d_and_a = [_safe_row(income_stmt, "Reconciled Depreciation", c) for c in cols]
            ebitda = [
                (oi or 0) + (da or 0) if oi is not None else None
                for oi, da in zip(op_income, d_and_a)
            ]

    ratios = {
        "trailing_pe": info.get("trailingPE"),
        "forward_pe": info.get("forwardPE"),
        "price_to_book": info.get("priceToBook"),
        "return_on_equity": info.get("returnOnEquity"),
        "return_on_assets": info.get("returnOnAssets"),
        "debt_to_equity": info.get("debtToEquity"),
        "current_ratio": info.get("currentRatio"),
        "gross_margin": info.get("grossMargins"),
        "operating_margin": info.get("operatingMargins"),
        "profit_margin": info.get("profitMargins"),
    }

    return {
        "years": years,          # most recent first
        "revenue": revenue,
        "ebitda": ebitda,
        "net_income": net_income,
        "ratios": ratios,
    }


def get_recent_news(ticker: str, limit: int = 5) -> list[dict[str, str]]:
    """Recent headlines for the ticker, newest first."""
    t = yf.Ticker(ticker)
    raw_news = t.news or []

    items = []
    for n in raw_news[:limit]:
        content = n.get("content", n)  # yfinance news schema has shifted over versions
        items.append({
            "title": content.get("title", "Untitled"),
            "publisher": content.get("provider", {}).get("displayName", "Unknown")
                if isinstance(content.get("provider"), dict) else n.get("publisher", "Unknown"),
            "link": content.get("canonicalUrl", {}).get("url", "")
                if isinstance(content.get("canonicalUrl"), dict) else n.get("link", ""),
        })
    return items


def _safe_row(df, row_name: str, col) -> float | None:
    try:
        val = df.loc[row_name, col]
        return None if val != val else float(val)  # NaN check without pandas import
    except (KeyError, Exception):
        return None
