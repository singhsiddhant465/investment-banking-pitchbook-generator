# Automated Investment Banking Pitchbook Generator

Select a public company by ticker and get an auto-generated research pitchbook:
company overview, industry overview, financial snapshot, revenue/EBITDA and
margin trend charts, key ratios, SWOT analysis, competitor analysis, and
recent news — compiled into a single PDF.

Built to mirror the kind of research-automation work described in banking
research & analytics roles: pulling data from APIs, generating the write-ups
and marketing-style materials analysts would otherwise put together by hand.

## Architecture

```
pitchbook_generator/
├── config.py          # settings & API key handling (env vars only)
├── data_fetcher.py     # yfinance: company profile, financials, ratios, news
├── llm_writer.py        # OpenAI/Anthropic: overview, industry, SWOT, competitors
├── charts.py             # matplotlib: revenue/EBITDA, margin trend, ratio charts
├── pdf_builder.py         # reportlab: compiles everything into the final PDF
├── sample_data.py          # mock data for offline demo mode
├── main.py                  # CLI entrypoint / pipeline orchestration
└── output/                   # generated PDFs + chart PNGs land here
```

Each module only depends on plain dicts/lists, not on where the data came
from — so `data_fetcher.py` (live yfinance) and `sample_data.py` (mock data)
are interchangeable inputs to the rest of the pipeline.

## Setup

```bash
pip install -r requirements.txt
```

Set your LLM API key as an environment variable (never hardcode it in the
code):

```bash
# pick ONE provider
export PITCHBOOK_LLM_PROVIDER=openai
export OPENAI_API_KEY=sk-...

# or
export PITCHBOOK_LLM_PROVIDER=anthropic
export ANTHROPIC_API_KEY=sk-ant-...
```

## Usage

### Web app (Streamlit)

```bash
streamlit run app.py
```

Opens a browser UI where you pick **Demo** (instant, no key/network) or **Live
ticker**, enter a ticker, and generate a pitchbook that renders in-page and
downloads as a PDF. In Live mode you can paste your API key into the sidebar,
or set it via secrets / an environment variable (see Setup).

### CLI

```bash
# Try it instantly with bundled sample data — no API key or network needed
python main.py --demo

# Real run against a live ticker
python main.py --ticker AAPL
python main.py --ticker MSFT --provider anthropic
python main.py --ticker TSLA --output tesla_pitchbook.pdf
```

Output PDF and chart PNGs are written to `output/`.

## Deploying the web app (Streamlit Community Cloud)

1. Push this folder to a GitHub repo.
2. On [share.streamlit.io](https://share.streamlit.io), create a new app
   pointing at `app.py`.
3. In the app's **Settings → Secrets**, add one line (this is how the app gets
   your key in the cloud — no key ever lives in the code):

   ```toml
   OPENAI_API_KEY = "sk-..."
   ```

   (or `ANTHROPIC_API_KEY = "sk-ant-..."` and select the Anthropic provider).

> **Cost/abuse note:** a public URL means anyone who finds it can trigger LLM
> calls billed to your key. Set a spend limit on the key, and consider keeping
> the app link private or password-protected. **Demo mode makes no API calls**,
> so it's the safe default for a public link.

## Notes / known limitations

- **yfinance data completeness varies by ticker.** Some smaller or non-US
  tickers have incomplete `financials`/`info` fields; the code handles
  missing values gracefully (`N/A`) rather than crashing, but the pitchbook
  will look sparser for those companies.
- **EBITDA**: Yahoo Finance doesn't always expose EBITDA directly, so the
  code falls back to Operating Income + Depreciation & Amortization when
  needed.
- **Competitor analysis is LLM general-knowledge, not verified real-time
  market data** — it's clearly labeled as such in the output, and the prompt
  instructs the model not to invent specific figures.
- **News**: `yfinance`'s news schema has changed across versions; the parser
  handles both the old and new shapes, but if Yahoo changes it again you may
  need to adjust `get_recent_news()`.
- This was built and tested in an environment without live internet access,
  so `data_fetcher.py` and `llm_writer.py` are verified against the real
  yfinance/OpenAI/Anthropic API shapes but not run live end-to-end. The
  `--demo` mode (mock data matching those exact shapes) **was** run
  end-to-end and confirmed working — charts generate correctly and the PDF
  compiles to a clean multi-page document. Run `--demo` first to confirm
  your local setup before trying a live ticker.

## Possible extensions (if you want to keep building)

- Cache fetched data locally (avoid re-hitting the API for the same ticker)
- Add a simple Streamlit UI instead of the CLI
- Add a comparable-companies table (pull 2-3 peer tickers automatically)
- Swap in a real news API for richer, dated headlines with summaries
