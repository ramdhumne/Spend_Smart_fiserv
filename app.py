"""
Spend Smart – Personalized Saving Suggestion Engine
Main Streamlit Application
"""

import streamlit as st
import pandas as pd
import os

from utils.validator import validate_csv
from utils.analyzer import compute_summary, category_breakdown, merchant_breakdown, daily_spending, detect_patterns
from utils.recommender import generate_recommendations, compute_total_savings, simulate_savings
from utils.charts import (
    pie_chart, bar_chart, trend_line_chart,
    savings_comparison_chart, weekday_vs_weekend_chart,
)
from utils.pdf_export import generate_pdf

# ──────────────────────────────────────────────
# Page Config
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Spend Smart",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# Custom CSS
# ──────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* Global */
    .stApp { font-family: 'Inter', sans-serif; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1E293B 0%, #0F172A 100%);
    }
    [data-testid="stSidebar"] * { color: #E2E8F0 !important; }
    [data-testid="stSidebar"] .stRadio label:hover { color: #60A5FA !important; }

    /* KPI Cards */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 20px 24px;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    .kpi-icon { font-size: 28px; margin-bottom: 4px; }
    .kpi-value {
        font-size: 26px; font-weight: 700;
        color: #1E293B; margin: 4px 0;
    }
    .kpi-label {
        font-size: 12px; font-weight: 500;
        color: #64748B; text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Insight cards */
    .insight-card {
        background: #FFFFFF;
        border-left: 4px solid #2563EB;
        border-radius: 8px;
        padding: 18px 20px;
        margin-bottom: 14px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    .insight-card.high { border-left-color: #EF4444; }
    .insight-card.medium { border-left-color: #F59E0B; }
    .insight-card.low { border-left-color: #22C55E; }
    .insight-title {
        font-size: 16px; font-weight: 600;
        color: #1E293B; margin-bottom: 6px;
    }
    .insight-desc { font-size: 13px; color: #475569; line-height: 1.5; }
    .insight-action {
        font-size: 12px; color: #64748B;
        font-style: italic; margin-top: 6px;
    }
    .insight-saving {
        font-size: 15px; font-weight: 700;
        color: #22C55E; margin-top: 8px;
    }

    /* Validation badges */
    .badge-ok {
        display: inline-block; background: #DCFCE7;
        color: #166534; padding: 3px 10px;
        border-radius: 20px; font-size: 12px;
        font-weight: 600; margin: 2px 4px;
    }
    .badge-warn {
        display: inline-block; background: #FEF3C7;
        color: #92400E; padding: 3px 10px;
        border-radius: 20px; font-size: 12px;
        font-weight: 600; margin: 2px 4px;
    }

    /* Hero section */
    .hero {
        text-align: center;
        padding: 60px 20px 40px;
    }
    .hero h1 {
        font-size: 42px; font-weight: 700;
        color: #1E293B;
    }
    .hero h1 span { color: #2563EB; }
    .hero p {
        font-size: 18px; color: #64748B;
        max-width: 500px; margin: 10px auto 0;
    }

    /* Feature pills */
    .features {
        display: flex; gap: 12px;
        justify-content: center; flex-wrap: wrap;
        margin-top: 24px;
    }
    .feature-pill {
        background: #EFF6FF; color: #2563EB;
        padding: 8px 18px; border-radius: 24px;
        font-size: 13px; font-weight: 500;
    }

    /* Savings big number */
    .savings-big {
        text-align: center; padding: 24px;
        background: linear-gradient(135deg, #DCFCE7, #F0FDF4);
        border-radius: 12px; margin: 12px 0;
    }
    .savings-big .amount {
        font-size: 36px; font-weight: 700; color: #166534;
    }
    .savings-big .label {
        font-size: 14px; color: #15803D;
    }

    /* Pattern tag */
    .pattern-tag {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 6px;
        font-size: 12px; font-weight: 600;
        margin: 2px;
    }
    .pattern-tag.overspending { background: #FEE2E2; color: #991B1B; }
    .pattern-tag.weekend_spike { background: #FEF3C7; color: #92400E; }
    .pattern-tag.frequent_merchant { background: #E0E7FF; color: #3730A3; }
    .pattern-tag.outlier { background: #FCE7F3; color: #9D174D; }
    .pattern-tag.subscriptions { background: #F3E8FF; color: #6B21A8; }

    /* Divider */
    .section-divider {
        border: none; border-top: 1px solid #E2E8F0;
        margin: 28px 0 20px;
    }

    /* Hide streamlit branding */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Session State Init
# ──────────────────────────────────────────────
if "df" not in st.session_state:
    st.session_state.df = None
if "report" not in st.session_state:
    st.session_state.report = None
if "page" not in st.session_state:
    st.session_state.page = "landing"


# ──────────────────────────────────────────────
# Sidebar Navigation
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💰 Spend Smart")
    st.markdown("---")

    if st.session_state.df is not None:
        page = st.radio(
            "Navigation",
            ["📊 Dashboard", "📈 Analytics", "💡 Recommendations",
             "🎯 Savings Simulator", "📄 Export Report"],
            label_visibility="collapsed",
        )
        st.session_state.page = {
            "📊 Dashboard": "dashboard",
            "📈 Analytics": "analytics",
            "💡 Recommendations": "recommendations",
            "🎯 Savings Simulator": "simulator",
            "📄 Export Report": "export",
        }[page]

        st.markdown("---")
        if st.button("🔄 Upload New File", use_container_width=True):
            st.session_state.df = None
            st.session_state.report = None
            st.session_state.page = "landing"
            st.rerun()

        # Quick stats in sidebar
        summary = compute_summary(st.session_state.df)
        st.markdown("### Quick Stats")
        st.metric("Total Spend", f"₹{summary['total_spend']:,.0f}")
        st.metric("Transactions", summary["num_transactions"])
        st.metric("Top Category", summary["top_category"])
    else:
        st.markdown("Upload a CSV file to get started.")
        st.markdown("")
        st.markdown("**CSV Format:**")
        st.code("Date,Merchant,Amount,Category\n2026-01-12,Zomato,380,Food\n2026-01-14,Uber,240,Travel", language="csv")

        # Sample file download
        sample_path = os.path.join(os.path.dirname(__file__), "sample_data.csv")
        if os.path.exists(sample_path):
            with open(sample_path, "r") as f:
                st.download_button(
                    "📥 Download Sample CSV",
                    f.read(),
                    file_name="sample_transactions.csv",
                    mime="text/csv",
                    use_container_width=True,
                )


# ──────────────────────────────────────────────
# Helper: KPI Card
# ──────────────────────────────────────────────
def kpi_card(icon, value, label):
    return f"""
    <div class="kpi-card">
        <div class="kpi-icon">{icon}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-label">{label}</div>
    </div>
    """


# ══════════════════════════════════════════════
# PAGE: Landing
# ══════════════════════════════════════════════
if st.session_state.page == "landing":
    st.markdown("""
    <div class="hero">
        <h1>💰 <span>Spend</span> Smart</h1>
        <p>Analyze your spending. Save smarter. Get personalized insights to save 10–20% every month.</p>
        <div class="features">
            <span class="feature-pill">✓ Expense Analysis</span>
            <span class="feature-pill">✓ Spending Insights</span>
            <span class="feature-pill">✓ Smart Recommendations</span>
            <span class="feature-pill">✓ Savings Estimation</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        uploaded = st.file_uploader(
            "Upload your transaction CSV",
            type=["csv"],
            help="CSV must contain: Date, Merchant, Amount, Category columns",
        )

        if uploaded:
            with st.spinner("Validating your data..."):
                df, report = validate_csv(uploaded)
                st.session_state.report = report

            if report["status"] == "success" or report["status"] == "warning":
                st.session_state.df = df
                # Validation summary
                st.markdown("---")
                st.markdown(f"**📁 File:** `{report['filename']}`")

                vc1, vc2, vc3 = st.columns(3)
                with vc1:
                    st.markdown(f'<span class="badge-ok">✓ {report["rows_valid"]} Valid Rows</span>',
                                unsafe_allow_html=True)
                with vc2:
                    st.markdown(f'<span class="badge-ok">✓ {len(df["Category"].unique())} Categories</span>',
                                unsafe_allow_html=True)
                with vc3:
                    if report["rows_dropped"] > 0:
                        st.markdown(f'<span class="badge-warn">⚠ {report["rows_dropped"]} Rows Dropped</span>',
                                    unsafe_allow_html=True)
                    else:
                        st.markdown('<span class="badge-ok">✓ No Issues</span>',
                                    unsafe_allow_html=True)

                for w in report["warnings"]:
                    st.warning(w, icon="⚠️")

                st.markdown("")
                if st.button("🚀 Continue to Dashboard", type="primary", use_container_width=True):
                    st.session_state.page = "dashboard"
                    st.rerun()
            else:
                for err in report["errors"]:
                    st.error(err, icon="❌")


# ══════════════════════════════════════════════
# PAGE: Dashboard
# ══════════════════════════════════════════════
elif st.session_state.page == "dashboard":
    df = st.session_state.df
    summary = compute_summary(df)
    cat_df = category_breakdown(df)
    daily_df = daily_spending(df)
    patterns = detect_patterns(df)
    recs = generate_recommendations(df, patterns, summary)
    total_savings = sum(r["potential_saving"] for r in recs)

    # --- KPI Cards ---
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(kpi_card("💳", f"₹{summary['total_spend']:,.0f}", "Total Spend"), unsafe_allow_html=True)
    with k2:
        st.markdown(kpi_card("💰", f"₹{total_savings:,.0f}", "Potential Savings"), unsafe_allow_html=True)
    with k3:
        st.markdown(kpi_card("📂", summary["top_category"], "Top Category"), unsafe_allow_html=True)
    with k4:
        st.markdown(kpi_card("📋", str(summary["num_transactions"]), "Transactions"), unsafe_allow_html=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # --- Charts Row ---
    ch1, ch2 = st.columns(2)
    with ch1:
        st.markdown("##### 📊 Spending by Category")
        st.plotly_chart(pie_chart(cat_df), use_container_width=True)
    with ch2:
        st.markdown("##### 📋 Category Breakdown")
        display_df = cat_df.copy()
        display_df["Total Spend"] = display_df["Total Spend"].apply(lambda x: f"₹{x:,.0f}")
        display_df["Percentage"] = display_df["Percentage"].apply(lambda x: f"{x}%")
        st.dataframe(display_df, hide_index=True, use_container_width=True, height=350)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # --- Trend Chart ---
    st.markdown("##### 📈 Daily Spending Trend")
    st.plotly_chart(trend_line_chart(daily_df), use_container_width=True)

    # --- Detected Patterns ---
    if patterns:
        st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
        st.markdown("##### 🔍 Detected Patterns")
        for p in patterns:
            tag_class = p["type"]
            st.markdown(
                f'<span class="pattern-tag {tag_class}">{p["type"].replace("_", " ").title()}</span> '
                f'{p["description"]}',
                unsafe_allow_html=True,
            )


# ══════════════════════════════════════════════
# PAGE: Analytics
# ══════════════════════════════════════════════
elif st.session_state.page == "analytics":
    df = st.session_state.df
    cat_df = category_breakdown(df)
    merch_df = merchant_breakdown(df)
    daily_df = daily_spending(df)

    st.markdown("## 📈 Detailed Analytics")
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # Bar chart
    st.markdown("##### Category Comparison")
    st.plotly_chart(bar_chart(cat_df), use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # Weekday vs Weekend
    st.markdown("##### Weekday vs Weekend Spending")
    st.plotly_chart(weekday_vs_weekend_chart(df), use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # Top Merchants
    st.markdown("##### 🏪 Top Merchants")
    top_merch = merch_df.head(10).copy()
    top_merch["Total Spend"] = top_merch["Total Spend"].apply(lambda x: f"₹{x:,.0f}")
    st.dataframe(top_merch, hide_index=True, use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # Day-of-week heatmap style
    st.markdown("##### 📅 Spending by Day of Week")
    df_copy = df.copy()
    df_copy["DayOfWeek"] = df_copy["Date"].dt.day_name()
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow_spend = df_copy.groupby("DayOfWeek")["Amount"].sum().reindex(day_order).reset_index()
    dow_spend.columns = ["Day", "Total Spend"]

    import plotly.express as px
    fig = px.bar(
        dow_spend, x="Day", y="Total Spend",
        color="Total Spend",
        color_continuous_scale=["#BFDBFE", "#2563EB"],
        text="Total Spend",
    )
    fig.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside")
    fig.update_layout(
        showlegend=False, coloraxis_showscale=False,
        xaxis_title="", yaxis_title="Amount (₹)",
        margin=dict(t=20, b=30, l=10, r=20),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=340, font=dict(family="Inter, sans-serif"),
        yaxis=dict(showgrid=True, gridcolor="#E2E8F0"),
    )
    st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════
# PAGE: Recommendations
# ══════════════════════════════════════════════
elif st.session_state.page == "recommendations":
    df = st.session_state.df
    summary = compute_summary(df)
    patterns = detect_patterns(df)
    recs = generate_recommendations(df, patterns, summary)

    st.markdown("## 💡 Personalized Recommendations")
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    if not recs:
        st.success("Your spending looks healthy! No major recommendations at this time. 🎉")
    else:
        total_savings = sum(r["potential_saving"] for r in recs)

        # Big savings number
        st.markdown(f"""
        <div class="savings-big">
            <div class="label">TOTAL POTENTIAL SAVINGS</div>
            <div class="amount">₹{total_savings:,.0f}/month</div>
            <div class="label">₹{total_savings * 12:,.0f}/year</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("")

        # Recommendation cards
        for rec in recs:
            severity = rec.get("severity", "medium")
            st.markdown(f"""
            <div class="insight-card {severity}">
                <div class="insight-title">{rec['icon']}  {rec['title']}</div>
                <div class="insight-desc">{rec['description']}</div>
                <div class="insight-action">💡 {rec['action']}</div>
                <div class="insight-saving">↓ Save ₹{rec['potential_saving']:,.0f}/month</div>
            </div>
            """, unsafe_allow_html=True)


# ══════════════════════════════════════════════
# PAGE: Savings Simulator
# ══════════════════════════════════════════════
elif st.session_state.page == "simulator":
    df = st.session_state.df
    cat_spend = df.groupby("Category")["Amount"].sum().to_dict()

    st.markdown("## 🎯 Savings Simulator")
    st.markdown("Adjust the sliders to simulate spending reductions and see your potential savings.")
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    sl_col, res_col = st.columns([1, 1.2])

    with sl_col:
        st.markdown("##### Adjust Reduction %")
        sliders = {}
        for cat in ["Food", "Travel", "Shopping", "Entertainment", "Subscriptions"]:
            if cat in cat_spend:
                sliders[cat] = st.slider(
                    f"{cat}  (₹{cat_spend[cat]:,.0f})",
                    min_value=0, max_value=50, value=10, step=5,
                    key=f"slider_{cat}",
                )
            else:
                sliders[cat] = 0

    sim = simulate_savings(
        df,
        food_pct=sliders.get("Food", 0),
        travel_pct=sliders.get("Travel", 0),
        shopping_pct=sliders.get("Shopping", 0),
        entertainment_pct=sliders.get("Entertainment", 0),
        subscriptions_pct=sliders.get("Subscriptions", 0),
    )
    # Store for PDF export
    st.session_state.sim_result = sim

    with res_col:
        st.markdown("##### Simulation Results")

        r1, r2 = st.columns(2)
        with r1:
            st.markdown(kpi_card("💳", f"₹{sim['current_total']:,.0f}", "Current Spend"), unsafe_allow_html=True)
        with r2:
            st.markdown(kpi_card("✅", f"₹{sim['new_total']:,.0f}", "Projected Spend"), unsafe_allow_html=True)

        st.markdown(f"""
        <div class="savings-big">
            <div class="label">PROJECTED MONTHLY SAVINGS</div>
            <div class="amount">₹{sim['total_savings']:,.0f}</div>
            <div class="label">Annual: ₹{sim['annual_savings']:,.0f}  •  {sim['savings_pct']}% reduction</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("##### 📊 Before vs After Comparison")
    st.plotly_chart(savings_comparison_chart(sim), use_container_width=True)


# ══════════════════════════════════════════════
# PAGE: Export Report
# ══════════════════════════════════════════════
elif st.session_state.page == "export":
    df = st.session_state.df
    summary = compute_summary(df)
    cat_df = category_breakdown(df)
    patterns = detect_patterns(df)
    recs = generate_recommendations(df, patterns, summary)
    sim = st.session_state.get("sim_result", None)

    st.markdown("## 📄 Export Report")
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    e1, e2 = st.columns(2)

    with e1:
        st.markdown("##### 📑 PDF Summary Report")
        st.markdown("Contains spending overview, category breakdown, recommendations, and savings estimates.")
        pdf_bytes = generate_pdf(summary, cat_df, recs, sim)
        st.download_button(
            "📥 Download PDF Report",
            data=pdf_bytes,
            file_name="spend_smart_report.pdf",
            mime="application/pdf",
            use_container_width=True,
            type="primary",
        )

    with e2:
        st.markdown("##### 📊 CSV Summary")
        st.markdown("Category-wise spending breakdown as CSV for your own analysis.")
        csv_data = cat_df.to_csv(index=False)
        st.download_button(
            "📥 Download CSV Summary",
            data=csv_data,
            file_name="spend_smart_summary.csv",
            mime="text/csv",
            use_container_width=True,
        )

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("##### Preview")
    st.markdown(f"""
    | Metric | Value |
    |--------|-------|
    | Total Spend | ₹{summary['total_spend']:,.0f} |
    | Transactions | {summary['num_transactions']} |
    | Top Category | {summary['top_category']} |
    | Recommendations | {len(recs)} |
    | Potential Savings | ₹{sum(r['potential_saving'] for r in recs):,.0f}/month |
    """)
