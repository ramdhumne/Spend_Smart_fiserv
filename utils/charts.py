"""
Charts Module for Spend Smart
Generates Plotly figures for the dashboard.
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# --- Color palette matching UI doc ---
COLORS = {
    "primary": "#2563EB",
    "success": "#22C55E",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "bg": "#F8FAFC",
    "card": "#FFFFFF",
    "text": "#1E293B",
    "muted": "#64748B",
}

CATEGORY_COLORS = [
    "#2563EB", "#22C55E", "#F59E0B", "#EF4444",
    "#8B5CF6", "#EC4899", "#06B6D4", "#F97316",
    "#14B8A6", "#6366F1",
]


def pie_chart(cat_df):
    """Category-wise spending pie chart."""
    fig = px.pie(
        cat_df,
        values="Total Spend",
        names="Category",
        color_discrete_sequence=CATEGORY_COLORS,
        hole=0.45,
    )
    fig.update_traces(
        textposition="outside",
        textinfo="label+percent",
        textfont_size=13,
        marker=dict(line=dict(color="#FFFFFF", width=2)),
    )
    fig.update_layout(
        showlegend=False,
        margin=dict(t=20, b=20, l=20, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=380,
        font=dict(family="Inter, sans-serif"),
    )
    return fig


def bar_chart(cat_df):
    """Category comparison bar chart."""
    fig = px.bar(
        cat_df.sort_values("Total Spend", ascending=True),
        x="Total Spend",
        y="Category",
        orientation="h",
        color="Total Spend",
        color_continuous_scale=["#BFDBFE", "#2563EB"],
        text="Total Spend",
    )
    fig.update_traces(
        texttemplate="₹%{text:,.0f}",
        textposition="outside",
        textfont_size=12,
    )
    fig.update_layout(
        showlegend=False,
        coloraxis_showscale=False,
        xaxis_title="",
        yaxis_title="",
        margin=dict(t=20, b=30, l=10, r=80),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=380,
        font=dict(family="Inter, sans-serif"),
        xaxis=dict(showgrid=True, gridcolor="#E2E8F0"),
        yaxis=dict(showgrid=False),
    )
    return fig


def trend_line_chart(daily_df):
    """Daily spending trend line chart."""
    daily_df = daily_df.copy()
    daily_df["Date"] = pd.to_datetime(daily_df["Date"])
    avg = daily_df["Amount"].mean()

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=daily_df["Date"],
        y=daily_df["Amount"],
        mode="lines+markers",
        name="Daily Spend",
        line=dict(color=COLORS["primary"], width=2.5),
        marker=dict(size=6, color=COLORS["primary"]),
        fill="tozeroy",
        fillcolor="rgba(37,99,235,0.08)",
        hovertemplate="<b>%{x|%b %d}</b><br>₹%{y:,.0f}<extra></extra>",
    ))

    fig.add_hline(
        y=avg,
        line_dash="dash",
        line_color=COLORS["danger"],
        line_width=1.5,
        annotation_text=f"Avg: ₹{avg:,.0f}",
        annotation_position="top right",
        annotation_font_color=COLORS["danger"],
    )

    fig.update_layout(
        xaxis_title="",
        yaxis_title="Amount (₹)",
        margin=dict(t=20, b=30, l=10, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=340,
        font=dict(family="Inter, sans-serif"),
        xaxis=dict(showgrid=False, tickformat="%b %d"),
        yaxis=dict(showgrid=True, gridcolor="#E2E8F0"),
        hovermode="x unified",
    )
    return fig


def savings_comparison_chart(sim_result):
    """Before/After savings bar chart from simulator."""
    detail = sim_result["detail"]
    categories = list(detail.keys())
    current = [detail[c]["current"] for c in categories]
    new_vals = [detail[c]["new_spend"] for c in categories]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Current",
        x=categories,
        y=current,
        marker_color="#CBD5E1",
        text=[f"₹{v:,.0f}" for v in current],
        textposition="outside",
        textfont_size=11,
    ))
    fig.add_trace(go.Bar(
        name="After Savings",
        x=categories,
        y=new_vals,
        marker_color=COLORS["success"],
        text=[f"₹{v:,.0f}" for v in new_vals],
        textposition="outside",
        textfont_size=11,
    ))

    fig.update_layout(
        barmode="group",
        xaxis_title="",
        yaxis_title="Amount (₹)",
        margin=dict(t=30, b=30, l=10, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=380,
        font=dict(family="Inter, sans-serif"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        yaxis=dict(showgrid=True, gridcolor="#E2E8F0"),
    )
    return fig


def weekday_vs_weekend_chart(df):
    """Weekday vs Weekend spending comparison."""
    df_copy = df.copy()
    df_copy["Day Type"] = df_copy["Date"].dt.dayofweek.apply(
        lambda x: "Weekend" if x >= 5 else "Weekday"
    )
    grouped = df_copy.groupby(["Day Type", "Category"])["Amount"].sum().reset_index()

    fig = px.bar(
        grouped,
        x="Category",
        y="Amount",
        color="Day Type",
        barmode="group",
        color_discrete_map={"Weekday": COLORS["primary"], "Weekend": COLORS["warning"]},
        text="Amount",
    )
    fig.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside", textfont_size=10)
    fig.update_layout(
        xaxis_title="",
        yaxis_title="Amount (₹)",
        margin=dict(t=30, b=30, l=10, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=380,
        font=dict(family="Inter, sans-serif"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        yaxis=dict(showgrid=True, gridcolor="#E2E8F0"),
    )
    return fig
