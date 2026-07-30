"""
pdf_builder.py
Compiles the fetched data, LLM-written sections, and chart images into a
single formatted PDF pitchbook using reportlab.
"""

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
    PageBreak, HRFlowable,
)

NAVY = colors.HexColor("#1f3a5f")
GOLD = colors.HexColor("#c9972a")
GREY = colors.HexColor("#6e6e6e")


def _build_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="PitchTitle", fontSize=26, leading=30, textColor=NAVY,
        spaceAfter=6, fontName="Helvetica-Bold",
    ))
    styles.add(ParagraphStyle(
        name="PitchSubtitle", fontSize=13, leading=16, textColor=GREY,
        spaceAfter=20, fontName="Helvetica",
    ))
    styles.add(ParagraphStyle(
        name="SectionHeading", fontSize=15, leading=18, textColor=NAVY,
        spaceBefore=14, spaceAfter=8, fontName="Helvetica-Bold",
    ))
    styles.add(ParagraphStyle(
        name="Body", fontSize=10, leading=14.5, spaceAfter=8,
        fontName="Helvetica",
    ))
    styles.add(ParagraphStyle(
        name="SwotHeading", fontSize=11, leading=13, textColor=colors.white,
        fontName="Helvetica-Bold", alignment=1,
    ))
    styles.add(ParagraphStyle(
        name="SwotBody", fontSize=9, leading=12.5, fontName="Helvetica",
    ))
    styles.add(ParagraphStyle(
        name="NewsItem", fontSize=9.5, leading=13, spaceAfter=5,
        fontName="Helvetica",
    ))
    styles.add(ParagraphStyle(
        name="Footer", fontSize=8, textColor=GREY, fontName="Helvetica-Oblique",
    ))
    return styles


def _fmt_money(v):
    if v is None:
        return "N/A"
    if abs(v) >= 1e9:
        return f"${v/1e9:.2f}B"
    if abs(v) >= 1e6:
        return f"${v/1e6:.1f}M"
    return f"${v:,.0f}"


def _fmt_pct(v):
    return "N/A" if v is None else f"{v*100:.1f}%"


def _fmt_ratio(v):
    return "N/A" if v is None else f"{v:.2f}"


def build_pitchbook(
    profile: dict,
    financials: dict,
    texts: dict,
    chart_paths: dict,
    news: list,
    output_path: str,
):
    """
    texts expects keys: company_overview, industry_overview, swot (dict),
    competitor_analysis
    chart_paths expects keys: revenue_ebitda, margin_trend, ratios
    """
    styles = _build_styles()
    doc = SimpleDocTemplate(
        output_path, pagesize=letter,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        topMargin=0.75 * inch, bottomMargin=0.75 * inch,
        title=f"{profile['name']} — Pitchbook",
    )
    story = []

    # ---------- Title Page ----------
    story.append(Spacer(1, 1.6 * inch))
    story.append(Paragraph(profile["name"], styles["PitchTitle"]))
    story.append(Paragraph(
        f"{profile['ticker']} &nbsp;|&nbsp; {profile['sector']} &nbsp;|&nbsp; {profile['industry']}",
        styles["PitchSubtitle"],
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=GOLD, spaceAfter=14))
    story.append(Paragraph(
        f"Market Cap: {_fmt_money(profile.get('market_cap'))} &nbsp;&nbsp;|&nbsp;&nbsp; "
        f"Employees: {profile.get('employees', 'N/A')}",
        styles["Body"],
    ))
    story.append(Spacer(1, 2.2 * inch))
    story.append(Paragraph(
        "Automatically generated research pitchbook. Financial data sourced "
        "from public market data; written sections are AI-assisted and should "
        "be reviewed before external use.",
        styles["Footer"],
    ))
    story.append(PageBreak())

    # ---------- Company Overview ----------
    story.append(Paragraph("Company Overview", styles["SectionHeading"]))
    story.append(Paragraph(texts.get("company_overview", "N/A"), styles["Body"]))

    # ---------- Industry Overview ----------
    story.append(Paragraph("Industry Overview", styles["SectionHeading"]))
    story.append(Paragraph(texts.get("industry_overview", "N/A"), styles["Body"]))

    # ---------- Financial Snapshot Table ----------
    story.append(Paragraph("Financial Snapshot", styles["SectionHeading"]))
    ratios = financials.get("ratios", {})
    table_data = [
        ["Metric", "Value"],
        ["Trailing P/E", _fmt_ratio(ratios.get("trailing_pe"))],
        ["Forward P/E", _fmt_ratio(ratios.get("forward_pe"))],
        ["Price / Book", _fmt_ratio(ratios.get("price_to_book"))],
        ["Return on Equity", _fmt_pct(ratios.get("return_on_equity"))],
        ["Return on Assets", _fmt_pct(ratios.get("return_on_assets"))],
        ["Debt / Equity", _fmt_ratio(ratios.get("debt_to_equity"))],
        ["Current Ratio", _fmt_ratio(ratios.get("current_ratio"))],
        ["Gross Margin", _fmt_pct(ratios.get("gross_margin"))],
        ["Operating Margin", _fmt_pct(ratios.get("operating_margin"))],
        ["Profit Margin", _fmt_pct(ratios.get("profit_margin"))],
    ]
    tbl = Table(table_data, colWidths=[2.6 * inch, 2.6 * inch])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(tbl)
    story.append(PageBreak())

    # ---------- Charts ----------
    story.append(Paragraph("Revenue & EBITDA Trend", styles["SectionHeading"]))
    if chart_paths.get("revenue_ebitda") and os.path.exists(chart_paths["revenue_ebitda"]):
        story.append(Image(chart_paths["revenue_ebitda"], width=6 * inch, height=3.2 * inch))

    story.append(Paragraph("Margin Trend", styles["SectionHeading"]))
    if chart_paths.get("margin_trend") and os.path.exists(chart_paths["margin_trend"]):
        story.append(Image(chart_paths["margin_trend"], width=6 * inch, height=2.8 * inch))

    story.append(Paragraph("Key Profitability Ratios", styles["SectionHeading"]))
    if chart_paths.get("ratios") and os.path.exists(chart_paths["ratios"]):
        story.append(Image(chart_paths["ratios"], width=6 * inch, height=2.8 * inch))
    story.append(PageBreak())

    # ---------- SWOT ----------
    story.append(Paragraph("SWOT Analysis", styles["SectionHeading"]))
    swot = texts.get("swot", {})

    def bullets(items):
        return Paragraph(
            "<br/>".join(f"&bull; {i}" for i in items) or "N/A",
            styles["SwotBody"],
        )

    swot_table = Table(
        [
            [Paragraph("STRENGTHS", styles["SwotHeading"]), Paragraph("WEAKNESSES", styles["SwotHeading"])],
            [bullets(swot.get("strengths", [])), bullets(swot.get("weaknesses", []))],
            [Paragraph("OPPORTUNITIES", styles["SwotHeading"]), Paragraph("THREATS", styles["SwotHeading"])],
            [bullets(swot.get("opportunities", [])), bullets(swot.get("threats", []))],
        ],
        colWidths=[2.6 * inch, 2.6 * inch],
    )
    swot_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), NAVY),
        ("BACKGROUND", (1, 0), (1, 0), GOLD),
        ("BACKGROUND", (0, 2), (0, 2), GOLD),
        ("BACKGROUND", (1, 2), (1, 2), NAVY),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(swot_table)

    # ---------- Competitor Analysis ----------
    story.append(Paragraph("Competitor Analysis", styles["SectionHeading"]))
    story.append(Paragraph(texts.get("competitor_analysis", "N/A"), styles["Body"]))

    # ---------- Recent News ----------
    story.append(Paragraph("Recent News", styles["SectionHeading"]))
    if news:
        for item in news:
            story.append(Paragraph(
                f"<b>{item['title']}</b> — {item['publisher']}", styles["NewsItem"],
            ))
    else:
        story.append(Paragraph("No recent news available.", styles["Body"]))

    doc.build(story)
    return output_path
