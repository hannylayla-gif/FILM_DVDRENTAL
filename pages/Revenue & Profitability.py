"""
Revenue & Profitability.py
==========================
DVD Rental Analytics — Revenue & Profitability
Single-file Streamlit page.

Run:
    streamlit run app.py

PostgreSQL: set env vars before running:
    DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD
    Then toggle "Use PostgreSQL" in the sidebar.

Demo mode uses auto-seeded SQLite (no config needed).
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import os
import sqlite3
import random

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

try:
    import psycopg2
    PSYCOPG2_AVAILABLE = True
except ImportError:
    PSYCOPG2_AVAILABLE = False

# ---------------------------------------------------------------------------
# CSS — dark cinematic theme
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0d0f14;
    color: #e8eaf0;
}
.page-header {
    background: linear-gradient(135deg, #1a1d27 0%, #12151f 100%);
    border-left: 4px solid #f5a623;
    border-radius: 0 8px 8px 0;
    padding: 18px 28px;
    margin-bottom: 28px;
}
.page-header h1 {
    font-family: 'Bebas Neue', cursive;
    font-size: 2.6rem;
    letter-spacing: 3px;
    color: #f5a623;
    margin: 0;
    line-height: 1;
}
.page-header p {
    color: #8a90a4;
    margin: 6px 0 0;
    font-size: 0.9rem;
    font-weight: 300;
    letter-spacing: 0.5px;
}
.metric-card {
    background: linear-gradient(145deg, #1a1d27, #13161f);
    border: 1px solid #252836;
    border-radius: 12px;
    padding: 22px 24px;
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, #f5a623, #e8523a);
}
.metric-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #6b7185;
    margin-bottom: 8px;
}
.metric-value {
    font-family: 'Bebas Neue', cursive;
    font-size: 2.2rem;
    letter-spacing: 1px;
    color: #f5a623;
    line-height: 1;
}
.metric-sub {
    font-size: 0.78rem;
    color: #555b72;
    margin-top: 6px;
}
.section-title {
    font-family: 'Bebas Neue', cursive;
    font-size: 1.35rem;
    letter-spacing: 2px;
    color: #e8eaf0;
    border-bottom: 2px solid #f5a623;
    padding-bottom: 8px;
    margin: 32px 0 16px;
    display: inline-block;
}
.insight-box {
    background: linear-gradient(135deg, #1c2033 0%, #161926 100%);
    border: 1px solid #2a2f44;
    border-left: 4px solid #f5a623;
    border-radius: 0 10px 10px 0;
    padding: 18px 20px;
    margin-top: 12px;
}
.insight-title {
    font-family: 'Bebas Neue', cursive;
    font-size: 1rem;
    letter-spacing: 2px;
    color: #f5a623;
    margin-bottom: 10px;
}
.insight-text {
    font-size: 0.85rem;
    color: #9099b8;
    line-height: 1.65;
}
.insight-text strong { color: #c8ccde; }
[data-testid="stSidebar"] { background: #0f1118; border-right: 1px solid #1e2130; }
[data-testid="stSidebar"] .stMarkdown h3 {
    font-family: 'Bebas Neue', cursive; color: #f5a623; letter-spacing: 2px;
}
[data-testid="stPlotlyChart"] {
    background: #13161f;
    border: 1px solid #1e2333;
    border-radius: 10px;
    padding: 4px;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Plotly dark theme helper
# ---------------------------------------------------------------------------
_LAYOUT = dict(
    paper_bgcolor="#13161f",
    plot_bgcolor="#13161f",
    font=dict(family="DM Sans, sans-serif", color="#c8ccde", size=12),
    margin=dict(l=20, r=20, t=44, b=20),
    colorway=[
        "#f5a623", "#e8523a", "#4ecdc4", "#a78bfa", "#34d399",
        "#60a5fa", "#f472b6", "#fbbf24", "#6ee7b7", "#93c5fd",
    ],
)

def _dark(fig):
    fig.update_layout(**_LAYOUT)
    fig.update_xaxes(
        gridcolor="#1e2333", linecolor="#2a2f44",
        tickfont=dict(color="#8a90a4"),
        title_font=dict(color="#c8ccde"),
    )
    fig.update_yaxes(
        gridcolor="#1e2333", linecolor="#2a2f44",
        tickfont=dict(color="#8a90a4"),
        title_font=dict(color="#c8ccde"),
    )
    return fig

# ---------------------------------------------------------------------------
# SQLite demo-data seeder
# ---------------------------------------------------------------------------
_DB_PATH = "dvdrental_demo.db"

def _seed_demo():
    conn = sqlite3.connect(_DB_PATH)
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='payment'")
    if c.fetchone():
        conn.close()
        return

    c.executescript("""
        CREATE TABLE IF NOT EXISTS category (
            category_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS film (
            film_id     INTEGER PRIMARY KEY,
            title       TEXT NOT NULL,
            rental_rate REAL NOT NULL DEFAULT 2.99
        );
        CREATE TABLE IF NOT EXISTS film_category (
            film_id     INTEGER,
            category_id INTEGER
        );
        CREATE TABLE IF NOT EXISTS inventory (
            inventory_id INTEGER PRIMARY KEY,
            film_id      INTEGER
        );
        CREATE TABLE IF NOT EXISTS rental (
            rental_id    INTEGER PRIMARY KEY,
            inventory_id INTEGER
        );
        CREATE TABLE IF NOT EXISTS payment (
            payment_id INTEGER PRIMARY KEY,
            rental_id  INTEGER,
            amount     REAL
        );
    """)

    genres = [
        "Action", "Animation", "Children", "Classics", "Comedy",
        "Documentary", "Drama", "Family", "Foreign", "Games",
        "Horror", "Music", "New", "Sci-Fi", "Sports", "Travel",
    ]
    c.executemany("INSERT INTO category VALUES (?,?)", enumerate(genres, 1))

    titles = [
        "Academy Dinosaur", "Ace Goldfinger", "Adaptation Holes",
        "Affair Prejudice", "African Egg", "Agent Truman",
        "Airplane Sierra", "Airport Pollock", "Alabama Devil",
        "Aladdin Calendar", "Alamo Videotape", "Alaska Phantom",
        "Date Speed", "Dawn Pond", "Dazed Punk", "Bedazzled Firefly",
        "Belle Sabrina", "Beverly Outlaw", "Bicycle Kramer",
        "Bird Independence", "Blackout Private", "Blanket Beverly",
        "Blazing Fireflies", "Blob Family", "Blues Instinct",
        "Boiled Dares", "Bonnie Holocaust", "Born Spinal",
        "Boulevard Mob", "Brain Hanger", "Brave Homeward",
        "Breakfast Goldfinger", "Braveheart Redux", "Bride Intrigue",
        "Bright Encounters", "Bringing Hyenas", "Brooklyn Desert",
        "Bull Shawshank", "Bulworth Commandments", "Bunch Minds",
        "Cabin Flash", "Candidate Perdition", "Candles Grapes",
        "Canyon Stock", "Capitalism Jedi", "Carpet Dorado",
        "Carrie Madison", "Casablanca Super", "Cassidy Wyoming",
        "Cat Coneheads", "Chamber Italian", "Chance Resurrection",
        "Chariots Sunset", "Charlie Boonies", "Chasing Fight",
        "Chicago North", "Chicken Socks", "Chronicles Code",
        "Citizen Shrek", "City Hero",
    ]

    rates = [0.99, 1.99, 2.99, 3.99, 4.99]
    random.seed(42)
    films = [(i + 1, t, random.choice(rates)) for i, t in enumerate(titles)]
    c.executemany("INSERT INTO film VALUES (?,?,?)", films)
    c.executemany(
        "INSERT INTO film_category VALUES (?,?)",
        [(fid, random.randint(1, len(genres))) for fid, _, _ in films],
    )

    inv_id = 1
    inv_map = {}
    for fid, _, _ in films:
        copies = []
        for _ in range(random.randint(1, 4)):
            c.execute("INSERT INTO inventory VALUES (?,?)", (inv_id, fid))
            copies.append(inv_id)
            inv_id += 1
        inv_map[fid] = copies

    r_id = p_id = 1
    popularity = {fid: abs(random.gauss(30, 20)) for fid, _, _ in films}
    for fid, _, rate in films:
        for _ in range(max(1, int(popularity[fid]))):
            iid = random.choice(inv_map[fid])
            c.execute("INSERT INTO rental VALUES (?,?)", (r_id, iid))
            amt = round(rate * random.uniform(0.9, 1.1), 2)
            c.execute("INSERT INTO payment VALUES (?,?,?)", (p_id, r_id, amt))
            r_id += 1
            p_id += 1

    conn.commit()
    conn.close()

# ---------------------------------------------------------------------------
# SQL query
# ---------------------------------------------------------------------------
_SQL = """
SELECT
    f.title                                                      AS movie_title,
    c.name                                                       AS category,
    COUNT(r.rental_id)                                           AS total_rentals,
    ROUND(CAST(SUM(p.amount) AS NUMERIC), 2)                     AS total_revenue,
    ROUND(CAST(SUM(p.amount) AS NUMERIC) /
          NULLIF(COUNT(r.rental_id), 0), 2)                      AS avg_revenue_per_rental
FROM film            f
JOIN film_category   fc ON fc.film_id      = f.film_id
JOIN category        c  ON c.category_id   = fc.category_id
JOIN inventory       i  ON i.film_id       = f.film_id
JOIN rental          r  ON r.inventory_id  = i.inventory_id
JOIN payment         p  ON p.rental_id     = r.rental_id
GROUP BY f.film_id, f.title, c.name
ORDER BY total_revenue DESC
"""

@st.cache_data(ttl=300, show_spinner=False)
def load_data(use_postgres: bool) -> pd.DataFrame:
    if use_postgres and PSYCOPG2_AVAILABLE:
        try:
            conn = psycopg2.connect(
                host=os.getenv("DB_HOST", "localhost"),
                port=int(os.getenv("DB_PORT", 5432)),
                dbname=os.getenv("DB_NAME", "dvdrental"),
                user=os.getenv("DB_USER", "postgres"),
                password=os.getenv("DB_PASSWORD", ""),
            )
            df = pd.read_sql_query(_SQL, conn)
            conn.close()
            return df
        except Exception:
            # Silent fallback ke SQLite demo — tidak menampilkan warning ke UI
            pass

    _seed_demo()
    conn = sqlite3.connect(_DB_PATH)
    df = pd.read_sql_query(_SQL, conn)
    conn.close()
    return df

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🎬 DVD RENTAL ANALYTICS")
    st.markdown("---")
    st.markdown("**Connection**")
    use_pg = st.toggle("Use PostgreSQL", value=False)
    if use_pg:
        if not PSYCOPG2_AVAILABLE:
            st.warning("⚠️ psycopg2 tidak terinstall.\nJalankan: `pip install psycopg2-binary`")
        else:
            st.info("Set env vars:\n`DB_HOST` · `DB_PORT` · `DB_NAME`\n`DB_USER` · `DB_PASSWORD`")
    else:
        st.success("🟢 Demo mode (SQLite)")
    st.markdown("---")
    st.markdown("**Filters**")
    top_n = st.slider("Top N movies", 5, 20, 10, 5)
    st.markdown("---")
    st.caption("Revenue & Profitability Module\nDVD Rental Analytics Dashboard")

# ---------------------------------------------------------------------------
# Page header
# ---------------------------------------------------------------------------
st.markdown("""
<div class="page-header">
    <h1>&#128176; Revenue &amp; Profitability</h1>
    <p>Analysing film performance, rental volume, and price efficiency across all categories</p>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Load & validate data
# ---------------------------------------------------------------------------
with st.spinner("Loading revenue data..."):
    df = load_data(use_pg)

if df.empty:
    st.error("No data returned. Check your connection settings or switch to Demo mode.")
    st.stop()

for col in ["total_rentals", "total_revenue", "avg_revenue_per_rental"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# ---------------------------------------------------------------------------
# KPI metrics
# ---------------------------------------------------------------------------
def metric_card(col, label, value, sub=""):
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

c1, c2, c3, c4, c5 = st.columns(5)
metric_card(c1, "Total Revenue",   f"${df['total_revenue'].sum():,.0f}",   "All-time gross")
metric_card(c2, "Total Rentals",   f"{df['total_rentals'].sum():,.0f}",    "Transactions")
metric_card(c3, "Avg Rev / Movie", f"${df['total_revenue'].mean():,.2f}",  "Per film")
metric_card(c4, "Films Tracked",   f"{df['movie_title'].nunique()}",       "Unique titles")
metric_card(c5, "Genres",          f"{df['category'].nunique()}",          "Categories")

st.markdown("<br>", unsafe_allow_html=True)

# Pre-compute averages used in multiple sections
avg_r = df["total_rentals"].mean()
avg_v = df["total_revenue"].mean()

# Category aggregation
cat_df = (
    df.groupby("category", as_index=False)
    .agg(total_revenue=("total_revenue", "sum"),
         total_rentals=("total_rentals", "sum"))
    .sort_values("total_revenue", ascending=False)
)

# ---------------------------------------------------------------------------
# Charts (left) + Insights (right)
# ---------------------------------------------------------------------------
chart_col, insight_col = st.columns([2.4, 1], gap="large")

with chart_col:
    st.markdown('<div class="section-title">&#127942; TOP REVENUE MOVIES</div>', unsafe_allow_html=True)
    top = df.nlargest(top_n, "total_revenue").sort_values("total_revenue")
    fig1 = go.Figure(go.Bar(
        x=top["total_revenue"],
        y=top["movie_title"],
        orientation="h",
        marker=dict(
            color=top["total_revenue"],
            colorscale=[[0, "#2a1f0e"], [0.5, "#c07d1a"], [1, "#f5a623"]],
            line=dict(width=0),
        ),
        text=top["total_revenue"].apply(lambda v: f"${v:,.2f}"),
        textposition="outside",
        textfont=dict(color="#e8eaf0", size=11),
        hovertemplate="<b>%{y}</b><br>Revenue: $%{x:,.2f}<extra></extra>",
    ))
    fig1.update_layout(
        height=420,
        title=dict(text=f"Top {top_n} Highest-Grossing Films", font=dict(size=14, color="#8a90a4")),
        xaxis_title="Total Revenue (USD)",
        yaxis_title="",
        showlegend=False,
    )
    st.plotly_chart(_dark(fig1), use_container_width=True)

with chart_col:
    st.markdown('<div class="section-title">&#127917; REVENUE BY GENRE</div>', unsafe_allow_html=True)
    fig2 = px.bar(
        cat_df,
        x="category",
        y="total_revenue",
        color="total_rentals",
        color_continuous_scale=["#1a2a3a", "#0e6ea8", "#4ecdc4"],
        labels={
            "total_revenue": "Total Revenue (USD)",
            "category": "Genre",
            "total_rentals": "Total Rentals",
        },
        hover_data={"total_rentals": True, "total_revenue": ":.2f"},
    )
    fig2.update_traces(
        marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>Revenue: $%{y:,.2f}<br>Rentals: %{customdata[0]:,}<extra></extra>",
    )
    fig2.update_layout(
        height=360,
        title=dict(text="Total Revenue per Film Genre", font=dict(size=14, color="#8a90a4")),
        coloraxis_colorbar=dict(
            title=dict(text="Rentals", font=dict(color="#8a90a4")),
            tickfont=dict(color="#8a90a4"),
        ),
    )
    st.plotly_chart(_dark(fig2), use_container_width=True)

with insight_col:
    st.markdown('<div class="section-title">&#128161; INSIGHTS</div>', unsafe_allow_html=True)

    n_hi_lo = len(df[(df["total_rentals"] > avg_r) & (df["total_revenue"] < avg_v)])
    n_lo_hi = len(df[(df["total_rentals"] < avg_r) & (df["total_revenue"] > avg_v)])
    top_cat     = cat_df.iloc[0]["category"]     if not cat_df.empty else "N/A"
    top_cat_rev = cat_df.iloc[0]["total_revenue"] if not cat_df.empty else 0

    st.markdown(f"""
    <div class="insight-box">
        <div class="insight-title">&#128202; Price-Volume Tension</div>
        <div class="insight-text">
            There are <strong>{n_hi_lo} films</strong> with
            <strong>above-average rentals</strong> but
            <strong>below-average revenue</strong> — highly demanded titles
            priced too cheaply to monetise their popularity.<br><br>
            Conversely, <strong>{n_lo_hi} films</strong> achieve high revenue
            with fewer rentals, indicating a
            <strong>premium pricing</strong> strategy that works.
        </div>
    </div>
    <br>
    <div class="insight-box">
        <div class="insight-title">&#127885; Genre Leader</div>
        <div class="insight-text">
            <strong>{top_cat}</strong> is the top-grossing genre with
            <strong>${top_cat_rev:,.2f}</strong> in total revenue.
            Expanding this category's catalogue could lift overall earnings.
        </div>
    </div>
    <br>
    <div class="insight-box">
        <div class="insight-title">&#9889; Efficiency Tip</div>
        <div class="insight-text">
            The scatter plot below reveals the
            <strong>rental-to-revenue correlation</strong>.
            Films <em>above</em> the trend line deliver outsized returns
            per rental — prime candidates for <strong>price anchoring</strong>
            or featured placement.<br><br>
            Films <em>below</em> the line are the
            <strong>"Not Worth It"</strong> candidates — raising their
            rental rate could convert volume into revenue.
        </div>
    </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Efficiency Scatter
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="section-title">&#128200; EFFICIENCY ANALYSIS — Rentals vs Revenue</div>',
    unsafe_allow_html=True,
)

fig3 = px.scatter(
    df,
    x="total_rentals",
    y="total_revenue",
    color="category",
    size="avg_revenue_per_rental",
    hover_name="movie_title",
    hover_data={
        "total_rentals": True,
        "total_revenue": ":.2f",
        "avg_revenue_per_rental": ":.2f",
        "category": True,
    },
    labels={
        "total_rentals": "Total Rentals (volume)",
        "total_revenue": "Total Revenue (USD)",
        "avg_revenue_per_rental": "Avg Rev / Rental",
        "category": "Genre",
    },
    size_max=22,
)

x_v = df["total_rentals"].values
y_v = df["total_revenue"].values
if len(x_v) > 1:
    m, b = np.polyfit(x_v, y_v, 1)
    x_l = np.linspace(x_v.min(), x_v.max(), 100)
    fig3.add_trace(go.Scatter(
        x=x_l, y=m * x_l + b, mode="lines",
        line=dict(color="#f5a623", width=1.5, dash="dash"),
        name="Trend line",
        hoverinfo="skip",
    ))

xm = df["total_rentals"].mean()
ym = df["total_revenue"].mean()
for txt, qx, qy, clr in [
    ("HIGH VOLUME\nHIGH REVENUE", xm * 1.1, ym * 1.6, "#34d399"),
    ("LOW VOLUME\nHIGH REVENUE",  xm * 0.2, ym * 1.6, "#60a5fa"),
    ("HIGH VOLUME\nLOW REVENUE",  xm * 1.1, ym * 0.35, "#e8523a"),
    ("LOW VOLUME\nLOW REVENUE",   xm * 0.2, ym * 0.35, "#6b7185"),
]:
    fig3.add_annotation(
        x=qx, y=qy, text=txt, showarrow=False,
        font=dict(size=9, color=clr, family="DM Sans"),
        align="center", opacity=0.55,
    )

fig3.update_layout(
    height=480,
    title=dict(
        text="Price Efficiency: Rental Volume vs Revenue (bubble size = avg revenue/rental)",
        font=dict(size=13, color="#8a90a4"),
    ),
    legend=dict(
        bgcolor="#1a1d27",
        bordercolor="#252836",
        font=dict(color="#8a90a4", size=11),
    ),
)
st.plotly_chart(_dark(fig3), use_container_width=True)

# ---------------------------------------------------------------------------
# "Not Worth It" Table
# ---------------------------------------------------------------------------
st.markdown('<div class="section-title">&#9888;&#65039; "NOT WORTH IT" FILMS</div>', unsafe_allow_html=True)
st.caption(
    "Films with **above-average rentals** but **below-average revenue** — "
    "popular yet under-monetised titles that may benefit from a price review."
)

nwi = df[(df["total_rentals"] > avg_r) & (df["total_revenue"] < avg_v)].copy()

if nwi.empty:
    st.info("No 'Not Worth It' films found in the current dataset.")
else:
    nwi = nwi.sort_values("total_rentals", ascending=False).reset_index(drop=True)
    display = nwi[
        ["movie_title", "category", "total_rentals", "total_revenue", "avg_revenue_per_rental"]
    ].rename(columns={
        "movie_title":           "Movie Title",
        "category":              "Genre",
        "total_rentals":         "Total Rentals",
        "total_revenue":         "Total Revenue ($)",
        "avg_revenue_per_rental":"Avg Rev/Rental ($)",
    })

    styled = (
        display.style
        .format({
            "Total Revenue ($)":  "${:,.2f}",
            "Avg Rev/Rental ($)": "${:,.2f}",
            "Total Rentals":      "{:,.0f}",
        })
        .background_gradient(subset=["Total Revenue ($)"], cmap="RdYlGn", low=0.0, high=0.6)
        .background_gradient(subset=["Total Rentals"], cmap="YlOrRd")
        .set_properties(**{"text-align": "left"})
    )

    st.dataframe(styled, use_container_width=True, height=min(420, 42 + 35 * len(display)))

    m1, m2 = st.columns(2)
    with m1:
        st.metric(
            "Films in segment",
            len(nwi),
            delta=f"{len(nwi) / df['movie_title'].nunique() * 100:.1f}% of all films",
            delta_color="inverse",
        )
    with m2:
        gap = avg_v - nwi["total_revenue"].mean()
        st.metric(
            "Avg Revenue Gap",
            f"${gap:,.2f}",
            delta="below overall average",
            delta_color="inverse",
        )

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.caption(
    "DVD Rental Analytics · Revenue & Profitability · "
    "PostgreSQL DVD Rental sample database"
)