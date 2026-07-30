"""
sample_data.py
Realistic mock data shaped exactly like what data_fetcher.py and llm_writer.py
return, so you can run and demo the full pipeline (charts + PDF) instantly —
without a network connection or an LLM API key. Useful for testing the layout
before you plug in real credentials.

Run: python main.py --demo
"""

SAMPLE_PROFILE = {
    "ticker": "AAPL",
    "name": "Apple Inc.",
    "sector": "Technology",
    "industry": "Consumer Electronics",
    "website": "https://www.apple.com",
    "employees": 164000,
    "description": (
        "Apple Inc. designs, manufactures, and markets smartphones, personal "
        "computers, tablets, wearables, and accessories, and sells a range of "
        "related services including the App Store, iCloud, and Apple Music."
    ),
    "market_cap": 3_400_000_000_000,
    "current_price": 225.4,
    "currency": "USD",
}

SAMPLE_FINANCIALS = {
    "years": [2025, 2024, 2023, 2022],
    "revenue": [401_000_000_000, 391_000_000_000, 383_000_000_000, 394_000_000_000],
    "ebitda": [134_000_000_000, 129_000_000_000, 125_000_000_000, 130_000_000_000],
    "net_income": [101_000_000_000, 97_000_000_000, 97_000_000_000, 100_000_000_000],
    "ratios": {
        "trailing_pe": 34.2,
        "forward_pe": 29.8,
        "price_to_book": 48.5,
        "return_on_equity": 1.60,
        "return_on_assets": 0.28,
        "debt_to_equity": 145.3,
        "current_ratio": 0.98,
        "gross_margin": 0.462,
        "operating_margin": 0.315,
        "profit_margin": 0.252,
    },
}

SAMPLE_NEWS = [
    {"title": "Company unveils next-generation product lineup", "publisher": "Reuters", "link": "#"},
    {"title": "Quarterly earnings beat analyst expectations", "publisher": "Bloomberg", "link": "#"},
    {"title": "Services segment continues double-digit growth", "publisher": "CNBC", "link": "#"},
    {"title": "Analysts raise price target following investor day", "publisher": "MarketWatch", "link": "#"},
]

SAMPLE_TEXTS = {
    "company_overview": (
        "Apple Inc. is a global technology company best known for its integrated "
        "hardware, software, and services ecosystem spanning smartphones, personal "
        "computers, tablets, and wearables. With roughly 164,000 employees and a "
        "market capitalization near $3.4 trillion, it ranks among the largest "
        "companies in the world by market value. Beyond hardware, the company has "
        "built a large and growing services business including its app marketplace, "
        "cloud storage, and subscription media offerings. Its brand strength and "
        "large installed user base underpin consistent demand across product cycles."
    ),
    "industry_overview": (
        "The consumer electronics industry is characterized by rapid product cycles, "
        "intense R&D investment, and high brand loyalty among a small number of "
        "dominant global players. Competitive pressure centers on innovation speed, "
        "supply chain efficiency, and the ability to cross-sell services into an "
        "existing hardware installed base. Growth is increasingly driven by "
        "services and ecosystem lock-in rather than hardware unit growth alone, "
        "while geopolitical supply chain risk remains an ongoing industry-wide concern."
    ),
    "swot": {
        "strengths": [
            "Extremely strong brand loyalty and premium pricing power.",
            "Diversified, high-margin services revenue reduces reliance on hardware cycles.",
            "Vertically integrated hardware-software ecosystem creates high switching costs.",
        ],
        "weaknesses": [
            "High revenue concentration in a single hardware product line.",
            "Premium pricing limits share gains in price-sensitive emerging markets.",
            "Heavy reliance on a concentrated overseas manufacturing supply chain.",
        ],
        "opportunities": [
            "Continued expansion of services and subscription revenue streams.",
            "Growth potential in wearables and emerging product categories.",
            "Expansion of AI-enabled features across the existing device ecosystem.",
        ],
        "threats": [
            "Intensifying competition from lower-cost global handset makers.",
            "Regulatory scrutiny over App Store practices and antitrust action.",
            "Geopolitical and trade policy risk affecting the global supply chain.",
        ],
    },
    "competitor_analysis": (
        "Key competitors include Samsung, which competes aggressively on hardware "
        "breadth and price across smartphone tiers, and Google, which competes "
        "primarily through its Android platform and services ecosystem rather than "
        "proprietary hardware. Microsoft also competes indirectly in the broader "
        "personal computing and services space. Apple differentiates primarily "
        "through ecosystem integration and premium brand positioning rather than "
        "competing on price. This is a general competitive landscape view based on "
        "industry knowledge, not verified real-time market share data."
    ),
}
