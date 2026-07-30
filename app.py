"""
app.py
Streamlit web UI for the Automated Investment Banking Pitchbook Generator.

Wraps the same pipeline used by the CLI (main.py): fetch data -> LLM write-ups
-> charts -> PDF. Renders every section in the browser and offers a one-click
PDF download.

Run locally:
    streamlit run app.py

Deploy (Streamlit Community Cloud): push to GitHub, then add your key under
"Secrets" as either OPENAI_API_KEY or ANTHROPIC_API_KEY. The app reads it from
st.secrets automatically — never hardcode a key in this file.
"""

import os

import streamlit as st

import config
import charts
import pdf_builder

st.set_page_config(page_title="Pitchbook Generator", page_icon="📊", layout="wide")


# --------------------------------------------------------------------------
# Data pipeline (cached so re-rendering the page doesn't re-hit the APIs)
# --------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_demo_data():
    import sample_data
    return (
        sample_data.SAMPLE_PROFILE,
        sample_data.SAMPLE_FINANCIALS,
        sample_data.SAMPLE_NEWS,
        sample_data.SAMPLE_TEXTS,
    )


@st.cache_data(show_spinner=False)
def load_live_data(ticker: str, provider: str):
    """Cached by (ticker, provider) so identical requests don't re-spend API
    calls. The API key is intentionally NOT part of the cache key."""
    import data_fetcher
    import llm_writer

    config.validate_config()

    profile = data_fetcher.get_company_profile(ticker)
    financials = data_fetcher.get_financials(ticker)
    news = data_fetcher.get_recent_news(ticker)
    texts = {
        "company_overview": llm_writer.generate_company_overview(profile),
        "industry_overview": llm_writer.generate_industry_overview(profile),
        "swot": llm_writer.generate_swot(profile, financials),
        "competitor_analysis": llm_writer.generate_competitor_analysis(profile),
    }
    return profile, financials, news, texts


def build_charts(profile, financials):
    os.makedirs(config.CHARTS_DIR, exist_ok=True)
    return {
        "revenue_ebitda": charts.plot_revenue_ebitda_trend(
            profile["ticker"], financials["years"],
            financials["revenue"], financials["ebitda"],
        ),
        "margin_trend": charts.plot_margin_trend(
            profile["ticker"], financials["years"],
            financials["revenue"], financials["net_income"],
        ),
        "ratios": charts.plot_key_ratios(profile["ticker"], financials["ratios"]),
    }


def resolve_api_key(provider: str, typed_key: str) -> str | None:
    """Prefer a key typed into the sidebar; fall back to Streamlit secrets or
    an environment variable. Returns None if none is set."""
    env_name = "OPENAI_API_KEY" if provider == "openai" else "ANTHROPIC_API_KEY"
    if typed_key:
        return typed_key.strip()
    try:
        if env_name in st.secrets:
            return st.secrets[env_name]
    except Exception:
        pass  # no secrets.toml present — that's fine
    return os.getenv(env_name)


# --------------------------------------------------------------------------
# Sidebar controls
# --------------------------------------------------------------------------
with st.sidebar:
    st.header("Pitchbook Generator")
    st.caption("Auto-generated equity research pitchbooks from a stock ticker.")

    mode = st.radio(
        "Mode",
        ["Demo (no key/network)", "Live ticker"],
        help="Demo uses bundled sample data. Live fetches real data from Yahoo "
             "Finance and writes the narrative sections with an LLM.",
    )
    demo_mode = mode.startswith("Demo")

    st.divider()

    if demo_mode:
        ticker = "AAPL"
        provider = "openai"
        api_key = None
        st.info("Demo mode — no API key or network needed. Sample company: Apple Inc.")
    else:
        ticker = st.text_input("Ticker", value="AAPL", help="e.g. AAPL, MSFT, NVDA, TSLA").strip().upper()
        provider = st.selectbox("LLM provider", ["openai", "anthropic"])
        typed_key = st.text_input(
            f"{provider.title()} API key",
            type="password",
            help="Not stored. Or set it via Streamlit secrets / an env var instead.",
        )
        api_key = resolve_api_key(provider, typed_key)
        if api_key:
            st.success(f"{provider.title()} key detected.")
        else:
            st.warning(f"No {provider.title()} key set yet.")

    generate = st.button("Generate pitchbook", type="primary", use_container_width=True)

    st.divider()
    st.caption(
        "Financial data: Yahoo Finance (yfinance). Narrative sections are "
        "AI-assisted and should be reviewed before external use."
    )


# --------------------------------------------------------------------------
# Rendering helpers
# --------------------------------------------------------------------------
def _fmt_money(v):
    if v is None:
        return "N/A"
    if abs(v) >= 1e12:
        return f"${v/1e12:.2f}T"
    if abs(v) >= 1e9:
        return f"${v/1e9:.2f}B"
    if abs(v) >= 1e6:
        return f"${v/1e6:.1f}M"
    return f"${v:,.0f}"


def _fmt_pct(v):
    return "N/A" if v is None else f"{v*100:.1f}%"


def _fmt_ratio(v):
    return "N/A" if v is None else f"{v:.2f}"


def render_pitchbook(profile, financials, news, texts, chart_paths, pdf_path):
    st.title(f"{profile['name']} ({profile['ticker']})")
    st.caption(f"{profile.get('sector', 'N/A')}  •  {profile.get('industry', 'N/A')}")

    c1, c2, c3 = st.columns(3)
    c1.metric("Market Cap", _fmt_money(profile.get("market_cap")))
    c2.metric("Employees", f"{profile.get('employees', 'N/A'):,}"
              if isinstance(profile.get("employees"), int) else "N/A")
    c3.metric("Price", _fmt_money(profile.get("current_price")))

    with open(pdf_path, "rb") as f:
        st.download_button(
            "⬇ Download full PDF pitchbook",
            data=f.read(),
            file_name=os.path.basename(pdf_path),
            mime="application/pdf",
            use_container_width=True,
        )

    st.divider()
    st.subheader("Company Overview")
    st.write(texts.get("company_overview", "N/A"))

    st.subheader("Industry Overview")
    st.write(texts.get("industry_overview", "N/A"))

    st.subheader("Financial Snapshot")
    ratios = financials.get("ratios", {})
    snapshot = {
        "Trailing P/E": _fmt_ratio(ratios.get("trailing_pe")),
        "Forward P/E": _fmt_ratio(ratios.get("forward_pe")),
        "Price / Book": _fmt_ratio(ratios.get("price_to_book")),
        "Return on Equity": _fmt_pct(ratios.get("return_on_equity")),
        "Return on Assets": _fmt_pct(ratios.get("return_on_assets")),
        "Debt / Equity": _fmt_ratio(ratios.get("debt_to_equity")),
        "Current Ratio": _fmt_ratio(ratios.get("current_ratio")),
        "Gross Margin": _fmt_pct(ratios.get("gross_margin")),
        "Operating Margin": _fmt_pct(ratios.get("operating_margin")),
        "Profit Margin": _fmt_pct(ratios.get("profit_margin")),
    }
    st.table({"Metric": list(snapshot.keys()), "Value": list(snapshot.values())})

    st.subheader("Charts")
    if os.path.exists(chart_paths["revenue_ebitda"]):
        st.image(chart_paths["revenue_ebitda"], use_container_width=True)
    cc1, cc2 = st.columns(2)
    if os.path.exists(chart_paths["margin_trend"]):
        cc1.image(chart_paths["margin_trend"], use_container_width=True)
    if os.path.exists(chart_paths["ratios"]):
        cc2.image(chart_paths["ratios"], use_container_width=True)

    st.subheader("SWOT Analysis")
    swot = texts.get("swot", {})
    q1, q2 = st.columns(2)
    q3, q4 = st.columns(2)
    for col, key, label in [
        (q1, "strengths", "Strengths"), (q2, "weaknesses", "Weaknesses"),
        (q3, "opportunities", "Opportunities"), (q4, "threats", "Threats"),
    ]:
        with col:
            st.markdown(f"**{label}**")
            for item in swot.get(key, []) or ["N/A"]:
                st.markdown(f"- {item}")

    st.subheader("Competitor Analysis")
    st.write(texts.get("competitor_analysis", "N/A"))

    st.subheader("Recent News")
    if news:
        for item in news:
            st.markdown(f"- **{item['title']}** — {item.get('publisher', 'Unknown')}")
    else:
        st.write("No recent news available.")


# --------------------------------------------------------------------------
# Main action
# --------------------------------------------------------------------------
if generate:
    if not demo_mode and not ticker:
        st.error("Enter a ticker, or switch to Demo mode.")
        st.stop()
    if not demo_mode and not api_key:
        st.error(
            f"No {provider.title()} API key found. Type one in the sidebar, or add "
            f"it under Streamlit **Secrets** / as an environment variable."
        )
        st.stop()

    # Push runtime choices into config (keys stay out of source code).
    config.LLM_PROVIDER = provider
    if not demo_mode:
        if provider == "openai":
            config.OPENAI_API_KEY = api_key
        else:
            config.ANTHROPIC_API_KEY = api_key

    try:
        with st.status("Generating pitchbook…", expanded=True) as status:
            if demo_mode:
                st.write("Loading sample data…")
                profile, financials, news, texts = load_demo_data()
            else:
                st.write(f"Fetching data & writing sections for {ticker}…")
                profile, financials, news, texts = load_live_data(ticker, provider)

            st.write("Building charts…")
            chart_paths = build_charts(profile, financials)

            st.write("Compiling PDF…")
            os.makedirs(config.OUTPUT_DIR, exist_ok=True)
            pdf_path = os.path.join(config.OUTPUT_DIR, f"{profile['ticker']}_pitchbook.pdf")
            pdf_builder.build_pitchbook(profile, financials, texts, chart_paths, news, pdf_path)

            status.update(label="Pitchbook ready", state="complete", expanded=False)

        render_pitchbook(profile, financials, news, texts, chart_paths, pdf_path)

    except Exception as e:
        st.error(f"Something went wrong: {e}")
        st.exception(e)
else:
    st.title("📊 Investment Banking Pitchbook Generator")
    st.markdown(
        "Pick a company by ticker and get an auto-generated research pitchbook — "
        "company & industry overview, financial snapshot, revenue/EBITDA and margin "
        "charts, key ratios, SWOT, competitor analysis, and recent news — rendered "
        "here and downloadable as a formatted PDF."
    )
    st.info("Use the sidebar to configure and click **Generate pitchbook**. "
            "Start with **Demo mode** to see the full output instantly — no key or network needed.")
