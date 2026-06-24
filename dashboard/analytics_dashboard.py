from database.db import get_connection
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Palette matching the app's dark purple theme
_PALETTE   = ["#8b5cf6", "#6366f1", "#a78bfa", "#4f46e5", "#c4b5fd", "#7c3aed"]
_BG        = "rgba(15,12,41,0)"      # fully transparent — inherits page bg
_PAPER_BG  = "rgba(26,26,46,0.6)"   # subtle dark card bg
_FONT_CLR  = "#e2e8f0"
_GRID_CLR  = "rgba(167,139,250,0.12)"
_AXIS_CLR  = "rgba(167,139,250,0.35)"

_LAYOUT = dict(
    plot_bgcolor=_BG,
    paper_bgcolor=_PAPER_BG,
    font=dict(family="Inter, sans-serif", color=_FONT_CLR, size=13),
    title_font=dict(size=15, color="#a78bfa", family="Inter, sans-serif"),
    margin=dict(l=20, r=20, t=50, b=20),
    legend=dict(
        bgcolor="rgba(15,12,41,0.5)",
        bordercolor="rgba(167,139,250,0.3)",
        borderwidth=1,
        font=dict(color=_FONT_CLR, size=12),
    ),
)

_AXIS_STYLE = dict(
    gridcolor=_GRID_CLR,
    linecolor=_AXIS_CLR,
    tickcolor=_AXIS_CLR,
    tickfont=dict(color="#94a3b8", size=11),
    title_font=dict(color="#a78bfa", size=12),
    zerolinecolor=_GRID_CLR,
)


def get_feedback_data() -> pd.DataFrame:
    """Fetch all feedback rows from the database."""
    conn = None
    try:
        conn = get_connection()
        df = pd.read_sql("SELECT * FROM feedback", conn)
        return df
    except Exception as e:
        st.error(f"Could not load analytics data: {e}")
        return pd.DataFrame()
    finally:
        if conn and conn.is_connected():
            conn.close()


def show_charts(df: pd.DataFrame) -> None:
    """Render themed Plotly charts matching the dark purple UI."""
    if df.empty:
        return

    col1, col2 = st.columns(2)

    # ── Pie chart ──
    with col1:
        feedback_chart = px.pie(
            df,
            names="feedback",
            title="Feedback Distribution",
            color_discrete_sequence=_PALETTE,
            hole=0.45,
        )
        feedback_chart.update_traces(
            textfont=dict(color=_FONT_CLR, size=12),
            marker=dict(line=dict(color="rgba(15,12,41,0.8)", width=2)),
            pull=[0.04] * len(df["feedback"].unique()),
        )
        feedback_chart.update_layout(
            **_LAYOUT,
            showlegend=True,
        )
        st.plotly_chart(feedback_chart, use_container_width=True)

    # ── Histogram ──
    with col2:
        confidence_chart = px.histogram(
            df,
            x="confidence",
            title="Confidence Score Distribution",
            nbins=15,
            color_discrete_sequence=["#8b5cf6"],
        )
        confidence_chart.update_traces(
            marker=dict(
                color="#8b5cf6",
                line=dict(color="rgba(167,139,250,0.5)", width=1),
                opacity=0.85,
            )
        )
        confidence_chart.update_layout(
            **_LAYOUT,
            bargap=0.08,
            xaxis=dict(title="Confidence %", **_AXIS_STYLE),
            yaxis=dict(title="Count", **_AXIS_STYLE),
        )
        st.plotly_chart(confidence_chart, use_container_width=True)

    # ── Trend line ──
    if "created_at" in df.columns:
        df["created_at"] = pd.to_datetime(df["created_at"])
        df_sorted = df.sort_values("created_at")

        trend_chart = go.Figure()
        trend_chart.add_trace(go.Scatter(
            x=df_sorted["created_at"],
            y=df_sorted["confidence"],
            mode="lines+markers",
            name="Confidence",
            line=dict(color="#8b5cf6", width=2.5),
            marker=dict(color="#a78bfa", size=7,
                        line=dict(color="#6366f1", width=1.5)),
            fill="tozeroy",
            fillcolor="rgba(99,102,241,0.12)",
        ))
        trend_chart.update_layout(
            **_LAYOUT,
            title="Confidence Over Time",
            xaxis=dict(title="Date", **_AXIS_STYLE),
            yaxis=dict(title="Confidence %", **_AXIS_STYLE),
        )
        st.plotly_chart(trend_chart, use_container_width=True)

    # ── Bar chart: query types ──
    if "feedback" in df.columns:
        counts = df["feedback"].value_counts().reset_index()
        counts.columns = ["Feedback", "Count"]

        bar_chart = px.bar(
            counts,
            x="Feedback",
            y="Count",
            title="Feedback Count Breakdown",
            color="Feedback",
            color_discrete_sequence=_PALETTE,
        )
        bar_chart.update_traces(
            marker=dict(line=dict(color="rgba(167,139,250,0.4)", width=1)),
            opacity=0.9,
        )
        bar_chart.update_layout(
            **_LAYOUT,
            showlegend=False,
            xaxis=dict(title="", **_AXIS_STYLE),
            yaxis=dict(title="Count", **_AXIS_STYLE),
        )
        st.plotly_chart(bar_chart, use_container_width=True)
