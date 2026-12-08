
from datetime import datetime
from io import BytesIO

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)

from app.services.growth_analytics_service import load_growth_data
from app.services.growth_recommendation_service import (
    build_growth_recommendations,
)


# -----------------------------
# Unicode PDF Fonts
# -----------------------------
pdfmetrics.registerFont(
    TTFont("GrowthMind", r"C:\Windows\Fonts\segoeui.ttf")
)

pdfmetrics.registerFont(
    TTFont("GrowthMind-Bold", r"C:\Windows\Fonts\segoeuib.ttf")
)

pdfmetrics.registerFontFamily(
    "GrowthMind",
    normal="GrowthMind",
    bold="GrowthMind-Bold",
    italic="GrowthMind",
    boldItalic="GrowthMind-Bold",
)


def safe_number(value, default=0):
    result = pd.to_numeric(value, errors="coerce")
    return default if pd.isna(result) else float(result)


def format_number(value):
    return f"{safe_number(value):,.2f}"


def format_currency(value):
    return f"\u20B9{safe_number(value):,.2f}"


def build_growth_report():
    """Generate a data-driven GrowthMind AI business report as PDF bytes."""

    data = load_growth_data()

    customers = data["customers"]
    transactions = data["transactions"]
    sessions = data["sessions"]
    campaigns = data["campaigns"]

    recommendations_data = build_growth_recommendations()
    recommendations = recommendations_data.get("recommendations", [])

    # -----------------------------
    # Business KPIs
    # -----------------------------
    total_customers = int(customers["customer_id"].nunique())
    total_orders = int(transactions["transaction_id"].nunique())
    total_revenue = safe_number(transactions["order_value"].sum())

    average_order_value = (
        total_revenue / total_orders if total_orders else 0
    )

    purchasing_customers = int(
        transactions["customer_id"].nunique()
    )

    customer_orders = transactions.groupby("customer_id")[
        "transaction_id"
    ].nunique()

    repeat_customers = int((customer_orders >= 2).sum())

    repeat_purchase_rate = (
        repeat_customers / purchasing_customers * 100
        if purchasing_customers else 0
    )

    # -----------------------------
    # Customer metrics
    # -----------------------------
    average_review_score = safe_number(
        customers["avg_review_score"].mean()
    )

    average_loyalty_score = safe_number(
        customers["loyalty_score"].mean()
    )

    # -----------------------------
    # Session metrics
    # -----------------------------
    total_sessions = int(sessions["session_id"].nunique())

    average_session_duration = safe_number(
        sessions["session_duration"].mean()
    )

    average_pages_viewed = safe_number(
        sessions["pages_viewed"].mean()
    )

    total_cart_additions = int(
        sessions["cart_additions"].sum()
    )

    bounce_rate = safe_number(
        sessions["bounce_flag"].mean() * 100
    )

    # -----------------------------
    # Campaign metrics
    # -----------------------------
    total_campaigns = int(campaigns["campaign_id"].nunique())

    total_campaign_budget = safe_number(
        campaigns["campaign_budget"].sum()
    )

    campaign_types = (
        campaigns["campaign_type"]
        .fillna("Unknown")
        .value_counts()
        .to_dict()
    )

    target_regions = int(
        campaigns["region_target"].nunique()
    )

    # -----------------------------
    # PDF setup
    # -----------------------------
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="GrowthMind AI Business Report",
        author="GrowthMind AI",
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=23,
        leading=29,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#312E81"),
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#3730A3"),
        spaceBefore=14,
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        name="ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#334155"),
    ))

    styles.add(ParagraphStyle(
        name="SmallNote",
        parent=styles["BodyText"],
        fontSize=8,
        leading=12,
        textColor=colors.HexColor("#64748B"),
    ))

    story = []

    story.append(Paragraph(
        "GrowthMind AI",
        styles["ReportTitle"],
    ))

    story.append(Paragraph(
        "Automated Business Performance Report",
        ParagraphStyle(
            name="Subtitle",
            parent=styles["Normal"],
            alignment=TA_CENTER,
            fontSize=12,
            textColor=colors.HexColor("#475569"),
        ),
    ))

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
        ParagraphStyle(
            name="DateText",
            parent=styles["Normal"],
            alignment=TA_CENTER,
            fontSize=8,
            textColor=colors.grey,
        ),
    ))

    story.append(Spacer(1, 18))

    # -----------------------------
    # Executive Summary
    # -----------------------------
    story.append(Paragraph(
        "1. Executive Summary",
        styles["SectionHeading"],
    ))

    summary = (
        f"The business recorded {total_orders:,} transactions "
        f"and generated {format_currency(total_revenue)} in "
        f"historical revenue across {total_customers:,} customers. "
        f"The average order value was "
        f"{format_currency(average_order_value)}. "
        f"The historical repeat purchase rate was "
        f"{repeat_purchase_rate:.2f}% among customers with at least "
        f"one recorded transaction."
    )

    story.append(Paragraph(summary, styles["ReportBody"]))
    story.append(Spacer(1, 8))

    # -----------------------------
    # KPI Table
    # -----------------------------
    story.append(Paragraph(
        "2. Revenue & Sales Performance",
        styles["SectionHeading"],
    ))

    kpi_rows = [
        ["Metric", "Value"],
        ["Total Customers", f"{total_customers:,}"],
        ["Total Transactions", f"{total_orders:,}"],
        ["Historical Revenue", format_currency(total_revenue)],
        ["Average Order Value", format_currency(average_order_value)],
        ["Purchasing Customers", f"{purchasing_customers:,}"],
    ]

    kpi_table = Table(
        kpi_rows,
        colWidths=[85 * mm, 80 * mm],
        repeatRows=1,
    )

    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#312E81")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, -1), "GrowthMind"),
        ("FONTNAME", (0, 0), (-1, 0), "GrowthMind-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F1F5F9"),
        ]),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(kpi_table)

    # -----------------------------
    # Customer Analytics
    # -----------------------------
    story.append(Paragraph(
        "3. Customer Analytics",
        styles["SectionHeading"],
    ))

    customer_rows = [
        ["Metric", "Value"],
        ["Purchasing Customers", f"{purchasing_customers:,}"],
        ["Repeat Customers", f"{repeat_customers:,}"],
        ["Historical Repeat Purchase Rate", f"{repeat_purchase_rate:.2f}%"],
        ["Average Review Score", f"{average_review_score:.2f}"],
        ["Average Loyalty Score", f"{average_loyalty_score:.2f}"],
    ]

    customer_table = Table(
        customer_rows,
        colWidths=[85 * mm, 80 * mm],
        repeatRows=1,
    )

    customer_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0E7490")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F1F5F9"),
        ]),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(customer_table)

    story.append(Paragraph(
        "Repeat purchase rate is a historical metric. It does not "
        "represent a forward-looking retention forecast.",
        styles["SmallNote"],
    ))

    # -----------------------------
    # Session Analytics
    # -----------------------------
    story.append(Paragraph(
        "4. Website & Session Engagement",
        styles["SectionHeading"],
    ))

    session_rows = [
        ["Metric", "Value"],
        ["Total Sessions", f"{total_sessions:,}"],
        ["Average Session Duration", f"{average_session_duration:.2f}"],
        ["Average Pages Viewed", f"{average_pages_viewed:.2f}"],
        ["Total Cart Additions", f"{total_cart_additions:,}"],
        ["Historical Bounce Rate", f"{bounce_rate:.2f}%"],
    ]

    session_table = Table(
        session_rows,
        colWidths=[85 * mm, 80 * mm],
        repeatRows=1,
    )

    session_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F1F5F9"),
        ]),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(session_table)

    # -----------------------------
    # Campaign Overview
    # -----------------------------
    story.append(Paragraph(
        "5. Marketing Campaign Overview",
        styles["SectionHeading"],
    ))

    campaign_rows = [
        ["Metric", "Value"],
        ["Total Campaigns", f"{total_campaigns:,}"],
        ["Total Recorded Campaign Budget", format_currency(total_campaign_budget)],
        ["Distinct Target Regions", f"{target_regions:,}"],
    ]

    campaign_table = Table(
        campaign_rows,
        colWidths=[85 * mm, 80 * mm],
        repeatRows=1,
    )

    campaign_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#B45309")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F1F5F9"),
        ]),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(campaign_table)

    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Campaign types:",
        styles["ReportBody"],
    ))

    for campaign_type, count in campaign_types.items():
        story.append(Paragraph(
            f"• {campaign_type}: {int(count)}",
            styles["SmallNote"],
        ))

    # -----------------------------
    # Business Recommendations
    # -----------------------------
    story.append(Paragraph(
        "6. Prioritized Business Recommendations",
        styles["SectionHeading"],
    ))

    if recommendations:
        for index, item in enumerate(recommendations, start=1):
            priority = str(item.get("priority", "Medium"))
            title = str(item.get("title", "Business Recommendation"))
            insight = str(item.get("insight", ""))
            action = str(item.get("recommended_action", ""))

            opportunity = item.get("estimated_opportunity")
            opportunity_text = (
                format_currency(opportunity)
                if opportunity is not None
                else "Not available"
            )

            recommendation_content = [
                Paragraph(
                    f"{index}. {title} ({priority} Priority)",
                    styles["Heading4"],
                ),
                Paragraph(
                    f"<b>Insight:</b> {insight}",
                    styles["ReportBody"],
                ),
                Paragraph(
                    f"<b>Recommended Action:</b> {action}",
                    styles["ReportBody"],
                ),
                Paragraph(
                    f"<b>Affected Customers:</b> "
                    f"{int(item.get('affected_customers', 0)):,}"
                    f" &nbsp; | &nbsp; "
                    f"<b>Illustrative Opportunity:</b> {opportunity_text}",
                    styles["SmallNote"],
                ),
                Spacer(1, 9),
            ]

            story.append(KeepTogether(recommendation_content))
    else:
        story.append(Paragraph(
            "No recommendations were available for this report.",
            styles["ReportBody"],
        ))

    # -----------------------------
    # Data Limitations
    # -----------------------------
    story.append(Paragraph(
        "7. Data Limitations & Important Notes",
        styles["SectionHeading"],
    ))

    limitations = [
        "Revenue represents recorded transaction order values; it is not profit.",
        "The dataset does not provide verified product costs or profit margins.",
        "The dataset does not contain written customer feedback text.",
        "Campaign budgets are available, but campaign-attributed conversions "
        "and revenue are not established. Campaign ROI is therefore not calculated.",
        "Repeat purchase rate describes historical purchasing behaviour, "
        "not future customer retention.",
        "Estimated recommendation opportunities are illustrative assumptions, "
        "not guaranteed outcomes or revenue forecasts.",
    ]

    for note in limitations:
        story.append(Paragraph(
            f"• {note}",
            styles["ReportBody"],
        ))
        story.append(Spacer(1, 4))

    story.append(Spacer(1, 14))

    story.append(Paragraph(
        "Generated automatically by GrowthMind AI from the available "
        "business dataset.",
        styles["SmallNote"],
    ))

    document.build(story)

    buffer.seek(0)
    return buffer.getvalue()
