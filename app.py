import json
import os

import anthropic
import streamlit as st
from dotenv import load_dotenv

# ── Load env ────────────────────────────────────────────────────────────────
load_dotenv()
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# ── Page config & global CSS ────────────────────────────────────────────────
st.set_page_config(
    page_title="Hot Yoga Studio — Business Analyzer",
    page_icon="🧘",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    /* ── Global ── */
    .stApp {
        background-color: #0e0e0c !important;
        color: #e8e4df;
        font-family: 'Cormorant Garamond', serif;
    }
    @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;400;500;600&display=swap');

    /* ── Header ── */
    .header-block {
        text-align: center;
        padding: 32px 0 28px;
    }
    .header-eyebrow {
        font-size: 10px;
        letter-spacing: 4px;
        text-transform: uppercase;
        color: #5a5854;
        margin-bottom: 8px;
    }
    .header-title {
        font-size: 34px;
        font-weight: 300;
        color: #c8a96e;
        letter-spacing: -0.5px;
        margin: 0;
    }
    .header-rule {
        width: 40px;
        height: 1px;
        background: #c8a96e;
        margin: 12px auto 0;
        opacity: 0.5;
    }

    /* ── Input panel (left sidebar column) ── */
    .input-panel {
        background: #16161a;
        border: 1px solid rgba(200,169,110,0.12);
        border-radius: 14px;
        padding: 24px;
    }
    .input-section-label {
        font-size: 10px;
        letter-spacing: 2.5px;
        text-transform: uppercase;
        color: #c8a96e;
        opacity: 0.8;
        margin-bottom: 16px;
    }
    .input-group-title {
        font-size: 11px;
        color: #8a8680;
        letter-spacing: 0.5px;
        margin-bottom: 8px;
        padding-top: 4px;
    }
    .input-divider {
        border: none;
        border-top: 1px solid rgba(200,169,110,0.12);
        margin: 14px 0;
    }

    /* ── Streamlit widget overrides ── */
    .stNumberInput label {
        font-size: 11px !important;
        text-transform: uppercase;
        letter-spacing: 1.8px;
        color: #5a5854 !important;
        font-family: 'Cormorant Garamond', serif !important;
        margin-bottom: 2px !important;
    }
    .stNumberInput input {
        background: #111113 !important;
        border: 1px solid rgba(200,169,110,0.12) !important;
        color: #e8e4df !important;
        border-radius: 8px !important;
        font-family: 'Cormorant Garamond', serif !important;
        font-size: 15px !important;
    }
    .stNumberInput input:focus {
        border-color: #c8a96e !important;
        box-shadow: none !important;
    }
    .stNumberInput .small-numbers { color: #c8a96e !important; }

    /* ── Analyze button ── */
    .stButton button {
        background: #c8a96e !important;
        color: #0e0e0c !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 12px 0 !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        letter-spacing: 1.5px !important;
        text-transform: uppercase !important;
        font-family: 'Cormorant Garamond', serif !important;
        width: 100% !important;
        cursor: pointer;
        transition: opacity 0.2s;
    }
    .stButton button:hover { opacity: 0.85 !important; }

    /* ── Metric cards ── */
    .metric-card {
        background: #16161a;
        border: 1px solid rgba(200,169,110,0.12);
        border-radius: 12px;
        padding: 20px 22px;
        position: relative;
        overflow: hidden;
        transition: border-color 0.25s;
        height: 100%;
    }
    .metric-card:hover { border-color: rgba(200,169,110,0.35); }
    .metric-card .glow {
        position: absolute; top: -20px; right: -20px;
        width: 80px; height: 80px; border-radius: 50%;
        filter: blur(12px);
    }
    .metric-card .card-label {
        font-size: 11px; text-transform: uppercase;
        letter-spacing: 1.8px; color: #5a5854;
        margin-bottom: 8px; position: relative; z-index: 1;
    }
    .metric-card .card-value {
        font-size: 26px; font-weight: 300;
        letter-spacing: -0.5px; position: relative; z-index: 1;
    }
    .metric-card .card-sub {
        font-size: 12px; color: #8a8680;
        margin-top: 4px; position: relative; z-index: 1;
    }
    .metric-card .card-icon {
        position: absolute; top: 16px; right: 18px;
        font-size: 22px; opacity: 0.4; z-index: 1;
    }

    /* ── Chart panel ── */
    .chart-panel {
        background: #16161a;
        border: 1px solid rgba(200,169,110,0.12);
        border-radius: 14px;
        padding: 20px 24px;
        margin-bottom: 16px;
    }
    .chart-panel-title {
        font-size: 11px; letter-spacing: 2px;
        text-transform: uppercase; color: #5a5854;
        margin-bottom: 14px;
    }

    /* ── Bar chart ── */
    .bar-row {
        display: flex; align-items: flex-end;
        gap: 6px; height: 90px; padding-top: 8px;
    }
    .bar-col {
        flex: 1; display: flex; flex-direction: column;
        align-items: center; gap: 4px;
    }
    .bar-val { font-size: 10px; color: #8a8680; }
    .bar-track { flex: 1; width: 100%; display: flex; align-items: flex-end; }
    .bar-fill { width: 100%; border-radius: 3px 3px 0 0; min-height: 4px; }
    .bar-label { font-size: 9px; color: #5a5854; text-transform: uppercase; letter-spacing: 1px; }

    /* ── Revenue breakdown bar ── */
    .rev-bar { display: flex; height: 28px; border-radius: 6px; overflow: hidden; gap: 2px; }
    .rev-seg { display: flex; align-items: center; justify-content: center; transition: width 0.4s; }
    .rev-seg span { font-size: 11px; color: #0e0e0c; font-weight: 600; }
    .rev-legend { display: flex; gap: 20px; margin-top: 10px; }
    .rev-legend-item { display: flex; align-items: center; gap: 6px; }
    .rev-legend-dot { width: 10px; height: 10px; border-radius: 3px; }
    .rev-legend-label { font-size: 12px; color: #8a8680; }

    /* ── Insight cards ── */
    .insight-card {
        display: flex; gap: 12px; align-items: flex-start;
        padding: 12px 14px; border-radius: 8px; margin-bottom: 8px;
    }
    .insight-icon { font-size: 16px; flex-shrink: 0; margin-top: 1px; }
    .insight-text { font-size: 13.5px; color: #e8e4df; line-height: 1.5; }
    .insight-warn { background: rgba(212,90,90,0.15); }
    .insight-good { background: rgba(106,173,122,0.15); }
    .insight-info { background: rgba(106,154,173,0.15); }

    /* ── Insights panel header ── */
    .insights-header { display: flex; align-items: center; gap: 10px; margin-bottom: 16px; }
    .insights-title { font-size: 11px; letter-spacing: 2px; text-transform: uppercase; color: #5a5854; }
    .claude-badge {
        display: flex; align-items: center; gap: 5px;
        background: rgba(200,169,110,0.15); border-radius: 20px; padding: 3px 9px;
    }
    .claude-badge-dot {
        width: 6px; height: 6px; border-radius: 50%;
        background: #c8a96e; box-shadow: 0 0 6px rgba(200,169,110,0.35);
    }
    .claude-badge-text { font-size: 9.5px; color: #c8a96e; letter-spacing: 1px; text-transform: uppercase; }

    /* ── Empty / loading state ── */
    .prompt-text {
        text-align: center; padding: 22px 0;
        font-size: 13px; color: #8a8680; line-height: 1.6;
    }
    .prompt-text strong { color: #c8a96e; }

    /* ── Hide Streamlit chrome ── */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    .stDeployButton { display: none; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ── Helper: compute all stats from raw inputs ──────────────────────────────
def compute_stats(
    seats, classes_per_week, member_count, member_price,
    drop_in_price, avg_occupancy, monthly_lease, other_costs, member_visits_per_week
):
    weeks_per_month = 4.33
    classes_per_month = classes_per_week * weeks_per_month
    total_slots = seats * classes_per_month
    filled_slots = total_slots * (avg_occupancy / 100)

    member_revenue = member_count * member_price
    member_slots_used = member_count * member_visits_per_week * weeks_per_month
    drop_in_slots = max(0, filled_slots - member_slots_used)
    drop_in_revenue = drop_in_slots * drop_in_price
    total_revenue = member_revenue + drop_in_revenue

    total_costs = monthly_lease + other_costs
    profit = total_revenue - total_costs
    profit_margin = (profit / total_revenue * 100) if total_revenue > 0 else 0

    rev_per_slot = total_revenue / filled_slots if filled_slots > 0 else 0
    break_even_slots = total_costs / rev_per_slot if rev_per_slot > 0 else float("inf")
    break_even_occ = (break_even_slots / total_slots * 100) if total_slots > 0 else float("inf")

    max_drop_in_slots = max(0, total_slots - member_slots_used)
    max_revenue = member_revenue + max_drop_in_slots * drop_in_price
    rev_capture = (total_revenue / max_revenue * 100) if (total_revenue > 0 and max_revenue > 0) else 0

    rev_per_class = total_revenue / classes_per_month if classes_per_month > 0 else 0
    cost_per_class = total_costs / classes_per_month if classes_per_month > 0 else 0
    lease_pct = (monthly_lease / total_revenue * 100) if total_revenue > 0 else float("inf")

    # Weekly bar data (even split across 7 days)
    classes_per_day = classes_per_week / 7
    seats_per_day = round(classes_per_day * seats * (avg_occupancy / 100))
    day_data = {d: seats_per_day for d in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]}

    return {
        "total_revenue": total_revenue,
        "member_revenue": member_revenue,
        "drop_in_revenue": drop_in_revenue,
        "total_costs": total_costs,
        "profit": profit,
        "profit_margin": profit_margin,
        "break_even_occ": break_even_occ,
        "rev_capture": rev_capture,
        "rev_per_class": rev_per_class,
        "cost_per_class": cost_per_class,
        "lease_pct": lease_pct,
        "max_revenue": max_revenue,
        "total_slots": total_slots,
        "filled_slots": filled_slots,
        "member_slots_used": member_slots_used,
        "drop_in_slots": drop_in_slots,
        "day_data": day_data,
    }


# ── Helper: render a metric card via raw HTML ──────────────────────────────
def render_metric_card(title, value, sub, color, glow_color, icon):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="glow" style="background:{glow_color};"></div>
            <div class="card-label">{title}</div>
            <div class="card-value" style="color:{color};">{value}</div>
            <div class="card-sub">{sub}</div>
            <div class="card-icon">{icon}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── Helper: format dollar amounts ───────────────────────────────────────────
def fmt(n):
    if n >= 0:
        return f"${int(round(n)):,}"
    return f"-${int(round(abs(n))):,}"


# ── Helper: pick colors based on condition ──────────────────────────────────
GREEN      = "#6aad7a"
GREEN_DIM  = "rgba(106,173,122,0.15)"
RED        = "#d45a5a"
RED_DIM    = "rgba(212,90,90,0.15)"
BLUE       = "#6a9aad"
BLUE_DIM   = "rgba(106,154,173,0.15)"
ACCENT     = "#c8a96e"
ACCENT_DIM = "rgba(200,169,110,0.15)"


# ── Helper: call Claude for insights ───────────────────────────────────────
def call_claude(inputs, stats):
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    prompt = f"""You are a business advisor for small fitness studios. The owner is not technical and may not have deep business experience. Be direct, use plain language, and always tie your insights back to profitability and actionable next steps.

Here is the current financial and operational data for a high-end hot yoga studio (single room):

STUDIO METRICS:
- Seats per class: {inputs['seats']}
- Classes per week: {inputs['classes_per_week']}
- Average occupancy: {inputs['avg_occupancy']}%
- Active members: {inputs['member_count']}
- Monthly membership price: ${inputs['member_price']}
- Avg member visits per week: {inputs['member_visits_per_week']}
- Drop-in price: ${inputs['drop_in_price']}
- Monthly lease cost: ${inputs['monthly_lease']}
- Other monthly costs: ${inputs['other_costs']}

COMPUTED FINANCIALS:
- Total monthly revenue: {fmt(stats['total_revenue'])}
  (Members: {fmt(stats['member_revenue'])} | Drop-ins: {fmt(stats['drop_in_revenue'])})
- Total monthly costs: {fmt(stats['total_costs'])}
- Monthly profit: {fmt(stats['profit'])}
- Profit margin: {stats['profit_margin']:.1f}%
- Break-even occupancy needed: {stats['break_even_occ']:.1f}%
- Revenue capture (% of max possible): {stats['rev_capture']:.1f}%
- Lease as % of revenue: {stats['lease_pct']:.1f}%
- Revenue per class: {fmt(stats['rev_per_class'])}
- Cost per class: {fmt(stats['cost_per_class'])}
- Member slots used per month: {int(round(stats['member_slots_used'])):,}
- Drop-in slots filled per month: {int(round(stats['drop_in_slots'])):,}
- Total capacity slots per month: {int(round(stats['total_slots'])):,}

Analyze this studio's numbers. Identify the 3–5 most important insights — things that directly impact profitability or represent risk or opportunity. For each insight, be specific about what the number means in plain English and what the owner should actually DO about it.

Respond ONLY with a valid JSON array. Each object must have exactly these keys:
- "severity": one of "warn", "good", or "info"
- "icon": a single relevant emoji
- "text": your insight in 1–2 plain-English sentences

Example format:
[
  {{"severity": "warn", "icon": "⚠️", "text": "Your lease eats up 52% of every dollar you bring in. That's too high — the healthy range is 30–40%. Look into renegotiating or see if you can add a second revenue stream like private sessions."}},
  {{"severity": "good", "icon": "✓", "text": "Your profit margin is healthy at 22%. You have a real cushion here."}}
]

Return ONLY the JSON array. No preamble, no markdown, no explanation."""

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()
    # Strip markdown fences if present
    cleaned = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(cleaned)


# ═══════════════════════════════════════════════════════════════════════════════
#  RENDER
# ═══════════════════════════════════════════════════════════════════════════════

# ── Header ──────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="header-block">
        <div class="header-eyebrow">Business Analyzer</div>
        <h1 class="header-title">Hot Yoga Studio</h1>
        <div class="header-rule"></div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Two-column layout: inputs (left) | metrics + insights (right) ──────────
left, right = st.columns([1, 2.2], gap="medium")

# ── LEFT: Input panel ───────────────────────────────────────────────────────
with left:
    st.markdown('<div class="input-panel">', unsafe_allow_html=True)
    st.markdown('<div class="input-section-label">Studio Parameters</div>', unsafe_allow_html=True)

    # Capacity & Schedule
    st.markdown('<div class="input-group-title">Capacity & Schedule</div>', unsafe_allow_html=True)
    seats = st.number_input("Seats per class", min_value=1, value=30, step=1)
    classes_per_week = st.number_input("Classes per week", min_value=1, value=14, step=1)
    avg_occupancy = st.number_input("Avg occupancy (%)", min_value=0, max_value=100, value=72, step=1)

    st.markdown('<hr class="input-divider">', unsafe_allow_html=True)

    # Memberships
    st.markdown('<div class="input-group-title">Memberships</div>', unsafe_allow_html=True)
    member_count = st.number_input("Active members", min_value=0, value=120, step=1)
    member_price = st.number_input("Monthly member price ($)", min_value=0.0, value=150.0, step=5.0)
    member_visits = st.number_input("Avg visits / week per member", min_value=0.0, value=2.5, step=0.5)

    st.markdown('<hr class="input-divider">', unsafe_allow_html=True)

    # Drop-ins
    st.markdown('<div class="input-group-title">Drop-ins</div>', unsafe_allow_html=True)
    drop_in_price = st.number_input("Drop-in price ($)", min_value=0.0, value=35.0, step=5.0)

    st.markdown('<hr class="input-divider">', unsafe_allow_html=True)

    # Costs
    st.markdown('<div class="input-group-title">Costs</div>', unsafe_allow_html=True)
    monthly_lease = st.number_input("Monthly lease ($)", min_value=0.0, value=8500.0, step=100.0)
    other_costs = st.number_input("Other monthly costs ($)", min_value=0.0, value=4200.0, step=100.0)

    st.markdown('<hr class="input-divider">', unsafe_allow_html=True)

    # Analyze button
    analyze_clicked = st.button("⟳  Analyze Studio", use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)  # close input-panel

# ── Compute stats from current widget values ───────────────────────────────
inputs = {
    "seats": seats,
    "classes_per_week": classes_per_week,
    "avg_occupancy": avg_occupancy,
    "member_count": member_count,
    "member_price": member_price,
    "member_visits_per_week": member_visits,
    "drop_in_price": drop_in_price,
    "monthly_lease": monthly_lease,
    "other_costs": other_costs,
}
stats = compute_stats(**inputs)

# ── RIGHT: Metrics + Insights ───────────────────────────────────────────────
with right:
    # ── Row 1: Top KPIs ───────────────────────────────────────────────────
    c1, c2, c3 = st.columns(3, gap="small")
    with c1:
        render_metric_card(
            "Monthly Revenue", fmt(stats["total_revenue"]),
            f"{fmt(stats['member_revenue'])} members + {fmt(stats['drop_in_revenue'])} drop-in",
            ACCENT, ACCENT_DIM, "💰",
        )
    with c2:
        p_color = GREEN if stats["profit"] >= 0 else RED
        p_glow  = GREEN_DIM if stats["profit"] >= 0 else RED_DIM
        render_metric_card(
            "Monthly Profit", fmt(stats["profit"]),
            f"{stats['profit_margin']:.1f}% margin",
            p_color, p_glow, "📈" if stats["profit"] >= 0 else "📉",
        )
    with c3:
        be_color = GREEN if avg_occupancy >= stats["break_even_occ"] else RED
        be_glow  = GREEN_DIM if avg_occupancy >= stats["break_even_occ"] else RED_DIM
        render_metric_card(
            "Break-Even Occupancy", f"{stats['break_even_occ']:.0f}%",
            f"Current: {avg_occupancy}%",
            be_color, be_glow, "⚖️",
        )

    # ── Row 2: Secondary KPIs ─────────────────────────────────────────────
    c4, c5, c6 = st.columns(3, gap="small")
    with c4:
        render_metric_card(
            "Revenue Capture", f"{stats['rev_capture']:.0f}%",
            f"of {fmt(stats['max_revenue'])} max",
            BLUE, BLUE_DIM, "🎯",
        )
    with c5:
        rc_color = GREEN if stats["rev_per_class"] > stats["cost_per_class"] else RED
        rc_glow  = GREEN_DIM if stats["rev_per_class"] > stats["cost_per_class"] else RED_DIM
        render_metric_card(
            "Revenue / Class", fmt(stats["rev_per_class"]),
            f"Cost: {fmt(stats['cost_per_class'])}",
            rc_color, rc_glow, "🧘",
        )
    with c6:
        lp_color = GREEN if stats["lease_pct"] <= 40 else RED
        lp_glow  = GREEN_DIM if stats["lease_pct"] <= 40 else RED_DIM
        render_metric_card(
            "Lease % of Revenue", f"{stats['lease_pct']:.0f}%",
            "Healthy range" if stats["lease_pct"] <= 40 else "Above target",
            lp_color, lp_glow, "🏢",
        )

    # ── Weekly Seat Fill Bar Chart ────────────────────────────────────────
    max_bar = max(stats["day_data"].values()) if stats["day_data"] else 1
    bars_html = ""
    for day, val in stats["day_data"].items():
        pct = (val / max_bar * 100) if max_bar > 0 else 4
        pct = max(pct, 4)
        # Color: green if >80%, accent if >50%, else blue
        ratio = val / max_bar if max_bar > 0 else 0
        bar_color = GREEN if ratio > 0.8 else (ACCENT if ratio > 0.5 else BLUE)
        bars_html += f"""
        <div class="bar-col">
            <div class="bar-val">{val}</div>
            <div class="bar-track">
                <div class="bar-fill" style="height:{pct}%; background:{bar_color};"></div>
            </div>
            <div class="bar-label">{day}</div>
        </div>
        """

    weekly_seats = round(stats["filled_slots"] / 4.33)
    st.markdown(
        f"""
        <div class="chart-panel">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
                <div class="chart-panel-title" style="margin-bottom:0;">Est. Weekly Seat Fill (even split)</div>
                <div style="font-size:11px; color:#8a8680;">{weekly_seats} seats/week</div>
            </div>
            <div class="bar-row">{bars_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Revenue Breakdown Bar ─────────────────────────────────────────────
    mem_pct = (stats["member_revenue"] / stats["total_revenue"] * 100) if stats["total_revenue"] > 0 else 0
    dip_pct = (stats["drop_in_revenue"] / stats["total_revenue"] * 100) if stats["total_revenue"] > 0 else 0

    seg_mem = f'<div class="rev-seg" style="width:{mem_pct}%; background:{ACCENT};"><span>{mem_pct:.0f}%</span></div>' if mem_pct > 2 else ""
    seg_dip = f'<div class="rev-seg" style="width:{dip_pct}%; background:{BLUE};"><span>{dip_pct:.0f}%</span></div>' if dip_pct > 2 else ""

    st.markdown(
        f"""
        <div class="chart-panel">
            <div class="chart-panel-title">Revenue Breakdown</div>
            <div class="rev-bar">{seg_mem}{seg_dip}</div>
            <div class="rev-legend">
                <div class="rev-legend-item">
                    <div class="rev-legend-dot" style="background:{ACCENT};"></div>
                    <div class="rev-legend-label">Members: {fmt(stats['member_revenue'])}</div>
                </div>
                <div class="rev-legend-item">
                    <div class="rev-legend-dot" style="background:{BLUE};"></div>
                    <div class="rev-legend-label">Drop-ins: {fmt(stats['drop_in_revenue'])}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── AI Insights Panel ─────────────────────────────────────────────────
    st.markdown(
        """
        <div class="chart-panel" style="margin-bottom:0;">
            <div class="insights-header">
                <div class="insights-title">AI Insights</div>
                <div class="claude-badge">
                    <div class="claude-badge-dot"></div>
                    <div class="claude-badge-text">Claude</div>
                </div>
            </div>
        """,
        unsafe_allow_html=True,
    )

    # Persist insights across reruns via session state
    if "insights" not in st.session_state:
        st.session_state["insights"] = None  # None = never fetched

    if analyze_clicked:
        if not ANTHROPIC_API_KEY:
            st.session_state["insights"] = [
                {"severity": "warn", "icon": "⚠️", "text": "No API key found. Create a .env file with your ANTHROPIC_API_KEY to enable AI insights."}
            ]
        else:
            with st.spinner("Analyzing your studio…"):
                try:
                    st.session_state["insights"] = call_claude(inputs, stats)
                except Exception as e:
                    st.session_state["insights"] = [
                        {"severity": "warn", "icon": "⚠️", "text": f"Something went wrong while analyzing: {e}. Please try again."}
                    ]

    # Render insight cards
    if st.session_state["insights"] is None:
        # Never fetched — show prompt
        st.markdown(
            '<div class="prompt-text">Hit <strong>Analyze Studio</strong> on the left to get AI-powered insights on your numbers.</div>',
            unsafe_allow_html=True,
        )
    else:
        severity_class = {"warn": "insight-warn", "good": "insight-good", "info": "insight-info"}
        for ins in st.session_state["insights"]:
            cls = severity_class.get(ins.get("severity", "info"), "insight-info")
            st.markdown(
                f"""
                <div class="insight-card {cls}">
                    <div class="insight-icon">{ins.get('icon', '💡')}</div>
                    <div class="insight-text">{ins.get('text', '')}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("</div>", unsafe_allow_html=True)  # close insights chart-panel
