"""
main.py
CLI entrypoint. Orchestrates: fetch data -> generate written sections via LLM
-> generate charts -> compile PDF pitchbook.

Usage:
    python main.py --ticker AAPL
    python main.py --ticker AAPL --provider anthropic
    python main.py --demo                      # no network/API key needed
"""

import argparse
import os
import sys

import config
import charts
import pdf_builder


def run_demo(ticker_label: str = "AAPL"):
    import sample_data
    profile = sample_data.SAMPLE_PROFILE
    financials = sample_data.SAMPLE_FINANCIALS
    news = sample_data.SAMPLE_NEWS
    texts = sample_data.SAMPLE_TEXTS
    print("[demo mode] Using sample data — no network or API key required.")
    return profile, financials, news, texts


def run_live(ticker: str):
    import data_fetcher
    import llm_writer

    config.validate_config()

    print(f"Fetching company profile for {ticker}...")
    profile = data_fetcher.get_company_profile(ticker)

    print("Fetching financial statements...")
    financials = data_fetcher.get_financials(ticker)

    print("Fetching recent news...")
    news = data_fetcher.get_recent_news(ticker)

    print(f"Generating written sections via {config.LLM_PROVIDER}...")
    texts = {
        "company_overview": llm_writer.generate_company_overview(profile),
        "industry_overview": llm_writer.generate_industry_overview(profile),
        "swot": llm_writer.generate_swot(profile, financials),
        "competitor_analysis": llm_writer.generate_competitor_analysis(profile),
    }
    return profile, financials, news, texts


def main():
    parser = argparse.ArgumentParser(description="Automated Investment Banking Pitchbook Generator")
    parser.add_argument("--ticker", help="Stock ticker, e.g. AAPL, MSFT, TSLA")
    parser.add_argument("--provider", choices=["openai", "anthropic"], default=None,
                         help="Override LLM provider for this run")
    parser.add_argument("--demo", action="store_true",
                         help="Run with bundled sample data, no network or API key needed")
    parser.add_argument("--output", default=None, help="Output PDF path")
    args = parser.parse_args()

    if args.provider:
        config.LLM_PROVIDER = args.provider

    if not args.demo and not args.ticker:
        parser.error("Provide --ticker AAPL, or use --demo to run with sample data.")

    if args.demo:
        profile, financials, news, texts = run_demo()
    else:
        profile, financials, news, texts = run_live(args.ticker)

    os.makedirs(config.CHARTS_DIR, exist_ok=True)
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)

    print("Generating charts...")
    chart_paths = {
        "revenue_ebitda": charts.plot_revenue_ebitda_trend(
            profile["ticker"], financials["years"], financials["revenue"], financials["ebitda"]
        ),
        "margin_trend": charts.plot_margin_trend(
            profile["ticker"], financials["years"], financials["revenue"], financials["net_income"]
        ),
        "ratios": charts.plot_key_ratios(profile["ticker"], financials["ratios"]),
    }

    output_path = args.output or os.path.join(
        config.OUTPUT_DIR, f"{profile['ticker']}_pitchbook.pdf"
    )

    print("Building PDF pitchbook...")
    pdf_builder.build_pitchbook(profile, financials, texts, chart_paths, news, output_path)

    print(f"\nDone. Pitchbook saved to: {output_path}")


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(__file__))
    main()
