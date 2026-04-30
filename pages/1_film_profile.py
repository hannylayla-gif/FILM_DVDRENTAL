import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from db import run_query

st.set_page_config(
    page_title="Film Profile & Characteristics",
    page_icon="🎬",
    layout="wide"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Barlow:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Barlow', sans-serif !important;
        background-color: #f7f9fc;
    }

    .main .block-container {
        padding-top: 0.6rem !important;
        padding-bottom: 0.6rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        max-width: 100% !important;
    }

    .dash-title-bar {
        background: linear-gradient(105deg, #172033 0%, #1e3a5f 60%, #0f4c81 100%);
        color: white;
        padding: 14px 22px;
        border-radius: 12px;
        margin-bottom: 10px;
        box-shadow: 0 6px 18px rgba(23,32,51,0.15);
    }

    .dash-title {
        font-family: 'Barlow Condensed', sans-serif;
        font-size: clamp(20px, 2.5vw, 28px);
        font-weight: 700;
        line-height: 1.1;
        margin-bottom: 4px;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }

    .dash-subtitle {
        font-size: 13px;
        color: #dbe4f0;
        line-height: 1.4;
    }

    .kpi-card {
        background: linear-gradient(160deg, #1e3a5f 0%, #24466f 100%);
        border-radius: 12px;
        padding: 12px 8px;
        text-align: center;
        color: white;
        box-shadow: 0 3px 10px rgba(30,58,95,0.14);
        min-height: 72px;
    }

    .kpi-value {
        font-family: 'Barlow Condensed', sans-serif;
        font-size: 24px;
        font-weight: 700;
        line-height: 1.05;
        margin-bottom: 4px;
    }

    .kpi-label {
        font-size: 10px;
        color: #d7e4f2;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        line-height: 1.2;
    }

    .sec-div {
        font-family: 'Barlow Condensed', sans-serif;
        font-size: 15px;
        font-weight: 700;
        color: #1e3a5f;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        margin: 10px 0 4px 0;
        border-left: 3px solid #f97316;
        padding-left: 8px;
    }

    .section-caption {
        font-size: 12px;
        color: #6b7280;
        margin-bottom: 8px;
        padding-left: 12px;
    }

    .chart-panel {
        background: #ffffff;
        border-radius: 12px;
        padding: 10px 12px 4px 12px;
        margin-bottom: 8px;
        box-shadow: 0 3px 10px rgba(15,23,42,0.06);
        border: 1px solid #f0f4f8;
    }

    .panel-title {
        font-family: 'Barlow Condensed', sans-serif;
        font-size: 15px;
        font-weight: 700;
        color: #1e3a5f;
        margin-bottom: 1px;
    }

    .panel-subtitle {
        font-size: 11px;
        color: #6b7280;
        margin-bottom: 1px;
        line-height: 1.3;
    }

    .recommend-box {
        background: #ffffff;
        border-radius: 12px;
        padding: 14px 16px 10px 16px;
        box-shadow: 0 3px 10px rgba(15,23,42,0.05);
        margin-bottom: 8px;
        border: 1px solid #f0f4f8;
    }

    .recommend-title {
        font-family: 'Barlow Condensed', sans-serif;
        font-size: 17px;
        font-weight: 700;
        color: #1e3a5f;
        margin-bottom: 8px;
    }

    .rec-item {
        display: flex;
        gap: 10px;
        align-items: flex-start;
        margin-bottom: 8px;
        padding: 10px 12px;
        background: #f8fafc;
        border-radius: 8px;
        border-left: 3px solid #f97316;
    }

    .rec-num {
        font-family: 'Barlow Condensed', sans-serif;
        font-size: 20px;
        font-weight: 700;
        color: #f97316;
        line-height: 1;
        min-width: 20px;
    }

    .rec-text {
        font-size: 12px;
        color: #374151;
        line-height: 1.5;
    }

    .stPlotlyChart > div { border-radius: 8px; }
    div[data-testid="stVerticalBlock"] > div { gap: 0.2rem; }
</style>
""", unsafe_allow_html=True)

# SQL
SQL_KPI = """
SELECT
    COUNT(*) AS total_films,
    ROUND(AVG(length)::numeric, 1) AS avg_duration,
    ROUND(AVG(rental_rate)::numeric, 2) AS avg_price
FROM film;
"""

SQL_RATING_DISTRIBUTION = """
SELECT rating, COUNT(*) AS jumlah_film,
    ROUND(AVG(length)::numeric, 1) AS avg_durasi,
    ROUND(AVG(rental_rate)::numeric, 2) AS avg_harga
FROM film GROUP BY rating ORDER BY jumlah_film DESC;
"""

SQL_RATING_POPULARITY = """
SELECT f.rating,
    COUNT(r.rental_id) AS total_sewa,
    COUNT(DISTINCT f.film_id) AS jumlah_film,
    ROUND(COUNT(r.rental_id)::numeric / NULLIF(COUNT(DISTINCT f.film_id), 0), 1) AS sewa_per_film
FROM film f
JOIN inventory i ON f.film_id = i.film_id
JOIN rental r ON i.inventory_id = r.inventory_id
GROUP BY f.rating ORDER BY total_sewa DESC;
"""

SQL_PRICE_SUMMARY = """
SELECT f.rental_rate,
    COUNT(DISTINCT f.film_id) AS jumlah_film,
    COUNT(r.rental_id) AS total_sewa,
    ROUND(COUNT(r.rental_id)::numeric / NULLIF(COUNT(DISTINCT f.film_id), 0), 1) AS sewa_per_film
FROM film f
JOIN inventory i ON f.film_id = i.film_id
JOIN rental r ON i.inventory_id = r.inventory_id
GROUP BY f.rental_rate ORDER BY f.rental_rate;
"""

SQL_DURATION_POPULARITY = """
SELECT
    CASE
        WHEN f.length < 60  THEN '< 60 min'
        WHEN f.length < 90  THEN '60-89 min'
        WHEN f.length < 120 THEN '90-119 min'
        WHEN f.length < 150 THEN '120-149 min'
        ELSE '150+ min'
    END AS durasi_group,
    COUNT(DISTINCT f.film_id) AS jumlah_film,
    COUNT(r.rental_id) AS total_sewa,
    ROUND(COUNT(r.rental_id)::numeric / NULLIF(COUNT(DISTINCT f.film_id), 0), 1) AS sewa_per_film,
    CASE
        WHEN f.length < 60  THEN 1
        WHEN f.length < 90  THEN 2
        WHEN f.length < 120 THEN 3
        WHEN f.length < 150 THEN 4
        ELSE 5
    END AS sort_order
FROM film f
JOIN inventory i ON f.film_id = i.film_id
JOIN rental r ON i.inventory_id = r.inventory_id
GROUP BY durasi_group, sort_order ORDER BY sort_order;
"""

RATING_COLORS = {"G": "#2563EB", "PG": "#059669", "PG-13": "#f97316", "R": "#dc2626", "NC-17": "#7c3aed"}
DURATION_ORDER = ["< 60 min", "60-89 min", "90-119 min", "120-149 min", "150+ min"]
BASE_LAYOUT = dict(paper_bgcolor="white", plot_bgcolor="white",
    font=dict(color="#1f2937", family="Barlow, sans-serif", size=11))
H = 260  # compact chart height

try:
    df_kpi           = run_query(SQL_KPI)
    df_rating_dist   = run_query(SQL_RATING_DISTRIBUTION)
    df_rating_pop    = run_query(SQL_RATING_POPULARITY)
    df_price_summary = run_query(SQL_PRICE_SUMMARY)
    df_duration_pop  = run_query(SQL_DURATION_POPULARITY)
except Exception as e:
    st.error(f"Database connection failed: {e}")
    st.stop()

total_films   = int(df_kpi.iloc[0]["total_films"])   if not df_kpi.empty else 0
avg_duration  = df_kpi.iloc[0]["avg_duration"]       if not df_kpi.empty else 0
avg_price     = df_kpi.iloc[0]["avg_price"]          if not df_kpi.empty else 0
total_rentals = int(df_rating_pop["total_sewa"].sum()) if not df_rating_pop.empty else 0
avg_per_film  = round(float(df_rating_pop["sewa_per_film"].mean()), 1) if not df_rating_pop.empty else 0

# Header
st.markdown("""
    <div class='dash-title-bar'>
        <div class='dash-title'>Film Profile &amp; Characteristics Dashboard</div>
        <div class='dash-subtitle'>Analyzing whether film duration, rating, and rental price influence popularity using DVDRental data.</div>
    </div>
""", unsafe_allow_html=True)

# KPI
k1, k2, k3, k4, k5 = st.columns(5)
for col, val, lbl in [
    (k1, f"{total_films:,}", "Total Films"),
    (k2, f"{avg_duration}", "Avg Duration (min)"),
    (k3, f"${avg_price}", "Avg Rental Price"),
    (k4, f"{total_rentals:,}", "Total Rentals"),
    (k5, f"{avg_per_film}x", "Avg Rentals / Film"),
]:
    with col:
        st.markdown(f"<div class='kpi-card'><div class='kpi-value'>{val}</div><div class='kpi-label'>{lbl}</div></div>",
            unsafe_allow_html=True)

# Charts — 2x2
st.markdown("<div class='sec-div'>Film Characteristics vs Popularity</div>", unsafe_allow_html=True)

col1, col2 = st.columns(2)
col3, col4 = st.columns(2)

# Chart 1 — Donut
with col1:
    st.markdown("<div class='chart-panel'><div class='panel-title'>1 — Catalog by Rating</div><div class='panel-subtitle'>How is the catalog split by content rating?</div></div>", unsafe_allow_html=True)
    fig1 = px.pie(df_rating_dist, names="rating", values="jumlah_film", hole=0.55,
        color="rating", color_discrete_map=RATING_COLORS,
        custom_data=["avg_durasi", "avg_harga"])
    fig1.update_traces(textposition="outside", textinfo="percent+label", textfont=dict(size=11),
        marker=dict(line=dict(color="#ffffff", width=2)),
        hovertemplate="<b>%{label}</b><br>Films: %{value}<br>Share: %{percent}<br>Avg Duration: %{customdata[0]} min<br>Avg Price: $%{customdata[1]}<extra></extra>")
    fig1.update_layout(**BASE_LAYOUT, height=H, margin=dict(t=20, b=20, l=20, r=20),
        showlegend=True, legend=dict(orientation="v", x=1.02, y=0.5, xanchor="left", font=dict(size=10)))
    st.plotly_chart(fig1, use_container_width=True)

# Chart 2 — Bar + Diamond
with col2:
    st.markdown("<div class='chart-panel'><div class='panel-title'>2 — Rentals by Rating</div><div class='panel-subtitle'>Total rentals (bar) vs rentals per film (diamond)</div></div>", unsafe_allow_html=True)
    df_rp = df_rating_pop.sort_values("total_sewa", ascending=False)
    fig2 = go.Figure()
    fig2.add_trace(go.Bar(x=df_rp["rating"], y=df_rp["total_sewa"], name="Total Rentals",
        marker_color=[RATING_COLORS.get(r, "#2563EB") for r in df_rp["rating"]],
        text=df_rp["total_sewa"].map(lambda x: f"{x:,}"), textposition="inside",
        insidetextanchor="end", textfont=dict(color="white", size=11),
        hovertemplate="<b>%{x}</b><br>Total Rentals: %{y:,}<extra></extra>", yaxis="y1"))
    fig2.add_trace(go.Scatter(x=df_rp["rating"], y=df_rp["sewa_per_film"], name="Rentals/Film",
        mode="markers+text", marker=dict(symbol="diamond", size=12, color="#f97316", line=dict(color="white", width=1.5)),
        text=df_rp["sewa_per_film"].map(lambda x: f"{x:.1f}x"), textposition="top center",
        textfont=dict(size=10, color="#172033"),
        hovertemplate="<b>%{x}</b><br>Rentals/Film: %{y:.1f}x<extra></extra>", yaxis="y2"))
    spf_min = float(df_rp["sewa_per_film"].min())
    spf_max = float(df_rp["sewa_per_film"].max())
    spf_range = spf_max - spf_min if spf_max > spf_min else 1.0
    fig2.update_layout(**BASE_LAYOUT, height=H, margin=dict(t=30, b=40, l=20, r=20),
        showlegend=True, legend=dict(orientation="h", y=1.08, x=0.5, xanchor="center", font=dict(size=10)),
        xaxis=dict(title="Rating", showgrid=False),
        yaxis=dict(title="Total Rentals", showgrid=True, gridcolor="#e8eef5"),
        yaxis2=dict(title="Rentals/Film", overlaying="y", side="right", showgrid=False,
            ticksuffix="x", range=[spf_min - spf_range * 1.5, spf_max + spf_range * 3.0]))
    st.plotly_chart(fig2, use_container_width=True)

# Chart 3 — Duration
with col3:
    st.markdown("<div class='chart-panel'><div class='panel-title'>3 — Length vs Demand</div><div class='panel-subtitle'>Which runtime gets rented the most per title?</div></div>", unsafe_allow_html=True)
    df_dp = df_duration_pop.copy()
    df_dp["durasi_group"] = pd.Categorical(df_dp["durasi_group"], categories=DURATION_ORDER, ordered=True)
    df_dp = df_dp.sort_values("sewa_per_film", ascending=True)
    max_idx = df_dp["sewa_per_film"].idxmax()
    bar_colors_dur = ["#f97316" if i == max_idx else "#3b82f6" for i in df_dp.index]
    y_min_dur = float(df_dp["sewa_per_film"].min())
    y_max_dur = float(df_dp["sewa_per_film"].max())
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(y=df_dp["durasi_group"], x=df_dp["sewa_per_film"], orientation="h",
        marker_color=bar_colors_dur,
        text=df_dp["sewa_per_film"].map(lambda x: f"{x:.1f}x"), textposition="inside",
        insidetextanchor="end", textfont=dict(color="white", size=11),
        hovertemplate="<b>%{y}</b><br>Rentals per Film: %{x:.1f}x<extra></extra>"))
    fig3.update_layout(**BASE_LAYOUT, height=H, margin=dict(t=20, b=35, l=90, r=60),
        showlegend=False,
        yaxis=dict(title="", categoryorder="total ascending", showgrid=False),
        xaxis=dict(title="Avg Rentals per Film", showgrid=True, gridcolor="#e8eef5",
            range=[max(0, y_min_dur - 1.0), y_max_dur + 2.0], ticksuffix="x"))
    st.plotly_chart(fig3, use_container_width=True)

# Chart 4 — Bubble
with col4:
    st.markdown("<div class='chart-panel'><div class='panel-title'>4 — Price vs Demand</div><div class='panel-subtitle'>Does rental price affect how often films get rented?</div></div>", unsafe_allow_html=True)
    fig4 = go.Figure()
    bubble_colors = ["#2563EB", "#f97316", "#059669"]
    max_films = float(df_price_summary["jumlah_film"].max())
    sizeref = 2.0 * max_films / (60 ** 2)
    for i, (_, row) in enumerate(df_price_summary.iterrows()):
        color = bubble_colors[i % len(bubble_colors)]
        fig4.add_trace(go.Scatter(
            x=[float(row["rental_rate"])], y=[float(row["sewa_per_film"])],
            mode="markers+text", name=f"${float(row['rental_rate']):.2f}",
            text=[f"${float(row['rental_rate']):.2f}"], textposition="middle center",
            textfont=dict(color="white", size=12, family="Barlow, sans-serif"),
            marker=dict(size=[float(row["jumlah_film"])], sizemode="area", sizeref=sizeref,
                sizemin=18, color=color, opacity=0.85, line=dict(color="white", width=2)),
            hovertemplate=(f"<b>${float(row['rental_rate']):.2f}</b><br>Films: {int(row['jumlah_film'])}<br>"
                f"Total Rentals: {int(row['total_sewa']):,}<br>Avg Rentals/Film: {float(row['sewa_per_film']):.1f}x<extra></extra>")))
    y_min = float(df_price_summary["sewa_per_film"].min())
    y_max = float(df_price_summary["sewa_per_film"].max())
    y_pad = (y_max - y_min) * 0.5 if y_max > y_min else 1.0
    fig4.update_layout(**BASE_LAYOUT, height=H, margin=dict(t=20, b=40, l=20, r=20),
        showlegend=False,
        xaxis=dict(title="Rental Price ($)", showgrid=True, gridcolor="#e8eef5",
            tickprefix="$", tickvals=[0.99, 2.99, 4.99], range=[0, 6]),
        yaxis=dict(title="Avg Rentals per Film", showgrid=True, gridcolor="#e8eef5",
            range=[max(0, y_min - y_pad), y_max + y_pad]))
    st.plotly_chart(fig4, use_container_width=True)

# Recommendation
st.markdown("<div class='sec-div'>Business Recommendation</div>", unsafe_allow_html=True)

top2_ratings = df_rating_pop.sort_values("sewa_per_film", ascending=False).head(2) if not df_rating_pop.empty else pd.DataFrame()
top2_str     = " and ".join([f"<b>{r}</b>" for r in top2_ratings["rating"].tolist()]) if not top2_ratings.empty else "top-performing ratings"
best_dur     = df_duration_pop.sort_values("sewa_per_film", ascending=False).iloc[0] if not df_duration_pop.empty else None
best_dur_str = f"<b>{best_dur['durasi_group']}</b>" if best_dur is not None else "the best-performing duration group"

st.markdown(f"""
<div class='recommend-box'>
    <div class='recommend-title'>What the company should do</div>
    <div class='rec-item'><div class='rec-num'>1</div>
        <div class='rec-text'><b>Prioritize inventory expansion for {top2_str} films</b> — these rating segments show the strongest rentals-per-film performance. Adding more titles or inventory copies here is likely to yield the highest return.</div></div>
    <div class='rec-item'><div class='rec-num'>2</div>
        <div class='rec-text'><b>Focus new acquisitions on {best_dur_str} films</b> — this duration group shows the highest demand per title, meaning customers actively prefer this length.</div></div>
    <div class='rec-item'><div class='rec-num'>3</div>
        <div class='rec-text'><b>Do not use price changes as a demand lever</b> — films at $0.99 and $4.99 have nearly identical rental rates. Price has minimal influence. Invest in title diversity and promotional visibility instead.</div></div>
</div>
""", unsafe_allow_html=True)

st.caption("Data: PostgreSQL DVDRental | Visualization: Plotly | Framework: Streamlit")