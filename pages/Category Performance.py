import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
from thefuzz import process
import re

# ─────────────────────────────────────────────
# 1. PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Category Performance Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

USD_TO_IDR = 16000

# ─────────────────────────────────────────────
# 2. GLOBAL STYLES — Dark Luxury Theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Playfair+Display:wght@700;900&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0a0d14;
    color: #e2e8f0;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem 4rem; max-width: 1400px; }

/* ── Custom Header ── */
.dash-header {
    padding: 2.5rem 0 1.5rem;
    border-bottom: 1px solid rgba(99,179,237,0.15);
    margin-bottom: 2rem;
}
.dash-title {
    font-family: 'Playfair Display', serif;
    font-size: 2.6rem;
    font-weight: 900;
    background: linear-gradient(135deg, #63b3ed 0%, #a78bfa 50%, #f472b6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.5px;
    line-height: 1.1;
    margin: 0 0 0.4rem;
}
.dash-sub {
    color: #64748b;
    font-size: 0.82rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    font-weight: 500;
}

/* ── KPI Cards ── */
.kpi-card {
    background: linear-gradient(135deg, rgba(15,23,42,0.9) 0%, rgba(30,41,59,0.7) 100%);
    border: 1px solid rgba(99,179,237,0.15);
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    transition: border-color 0.2s;
}
.kpi-card:hover { border-color: rgba(99,179,237,0.4); }
.kpi-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #64748b;
    margin-bottom: 0.5rem;
}
.kpi-value {
    font-family: 'Playfair Display', serif;
    font-size: 1.6rem;
    font-weight: 700;
    color: #f1f5f9;
    line-height: 1.2;
}
.kpi-sub {
    font-size: 0.75rem;
    color: #38bdf8;
    margin-top: 0.3rem;
    font-weight: 500;
}

/* ── Section Labels ── */
.strategy-label {
    font-size: 0.85rem !important;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #38bdf8;
    padding: 0.4rem 0.8rem; 
    background: rgba(56,189,248,0.1); 
    border-left: 4px solid #38bdf8; 
    border-radius: 0 4px 4px 0;
    display: inline-block;
    margin-bottom: 1rem;
    margin-top: 0.5rem;
}

/* ── AI Box ── */
.ai-box {
    background: linear-gradient(135deg, rgba(99,179,237,0.07) 0%, rgba(167,139,250,0.05) 100%);
    border: 1px solid rgba(99,179,237,0.25);
    border-radius: 16px;
    padding: 1.8rem 2rem;
    margin-top: 0.8rem;
}
.ai-box h3 {
    font-family: 'Playfair Display', serif;
    font-size: 1.1rem;
    color: #93c5fd;
    margin-bottom: 1rem;
    font-weight: 700;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(15,23,42,0.8);
    border-radius: 12px;
    padding: 4px;
    gap: 4px;
    border: 1px solid rgba(99,179,237,0.1);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 9px;
    padding: 0.55rem 1.4rem;
    font-weight: 600;
    font-size: 0.82rem;
    color: #64748b;
    letter-spacing: 0.03em;
    background: transparent;
}
.stTabs [aria-selected="true"] {
    background: rgba(99,179,237,0.15) !important;
    color: #93c5fd !important;
}

/* ── Dataframe ── */
.stDataFrame {
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(99,179,237,0.1);
}

/* ── Text Input ── */
.stTextInput > div > div > input {
    background-color: rgba(15,23,42,0.9) !important;
    border: 1px solid rgba(99,179,237,0.2) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    padding: 0.7rem 1rem !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.9rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: #63b3ed !important;
    box-shadow: 0 0 0 2px rgba(99,179,237,0.15) !important;
}

/* ── Sliders ── */
.stSlider [data-baseweb="slider"] { padding: 0.5rem 0; }

/* ── Metric override ── */
[data-testid="metric-container"] {
    background: rgba(15,23,42,0.7);
    border: 1px solid rgba(99,179,237,0.12);
    border-radius: 12px;
    padding: 1rem 1.2rem;
}
[data-testid="metric-container"] label {
    color: #64748b !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}
[data-testid="stMetricValue"] {
    color: #f1f5f9 !important;
    font-family: 'Playfair Display', serif !important;
    font-size: 1.5rem !important;
}

/* ── Chart background fix ── */
.stPlotlyChart { border-radius: 12px; overflow: hidden; }

/* ── Divider ── */
hr { border-color: rgba(99,179,237,0.08) !important; margin: 1.5rem 0; }

/* ── Report section header ── */
.rep-section {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #a78bfa;
    margin: 1.8rem 0 0.8rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid rgba(167,139,250,0.15);
}

/* ── Strategy assumption badge ── */
.assumption-badge {
    display: inline-block;
    background: rgba(56,189,248,0.1);
    border: 1px solid rgba(56,189,248,0.25);
    border-radius: 6px;
    padding: 0.15rem 0.55rem;
    font-size: 0.75rem;
    font-weight: 600;
    color: #38bdf8;
    margin-right: 0.4rem;
    margin-bottom: 0.3rem;
}
.sim-note {
    background: rgba(167,139,250,0.07);
    border: 1px solid rgba(167,139,250,0.2);
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-top: 1rem;
    font-size: 0.84rem;
    color: #c4b5fd;
    line-height: 1.7;
}
.sim-note strong { color: #e2e8f0; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# 3. DATA LOADING
# ─────────────────────────────────────────────
engine = create_engine('postgresql://postgres:stephanis9112@localhost:5432/dvdrental')

@st.cache_data
def fetch_data():
    df_genre = pd.read_sql("""
        SELECT c.name AS category,
               COUNT(r.rental_id)       AS total_rentals,
               SUM(p.amount)            AS total_revenue,
               COUNT(DISTINCT f.film_id) AS total_films
        FROM category c
        JOIN film_category fc ON c.category_id = fc.category_id
        JOIN film f           ON fc.film_id = f.film_id
        JOIN inventory i      ON f.film_id = i.film_id
        JOIN rental r         ON i.inventory_id = r.inventory_id
        JOIN payment p        ON r.rental_id = p.rental_id
        GROUP BY c.name
    """, engine)

    df_monthly = pd.read_sql("""
        SELECT TO_CHAR(payment_date, 'Month') AS month_name,
               EXTRACT(MONTH FROM payment_date) AS month_num,
               SUM(amount) AS monthly_revenue
        FROM payment
        GROUP BY month_name, month_num
        ORDER BY month_num
    """, engine)

    df_genre['revenue_idr']       = df_genre['total_revenue'] * USD_TO_IDR
    df_genre['turnover_rate']     = df_genre['total_rentals'] / df_genre['total_films']
    df_genre['yield_per_film_idr'] = df_genre['revenue_idr'] / df_genre['total_films']
    df_monthly['revenue_idr']     = df_monthly['monthly_revenue'] * USD_TO_IDR

    m_rent = df_genre['total_rentals'].mean()
    m_rev  = df_genre['total_revenue'].mean()
    df_genre['cluster'] = df_genre.apply(
        lambda r: 'Stars'         if r['total_rentals'] >= m_rent and r['total_revenue'] >= m_rev
        else ('Cash Cows'         if r['total_rentals'] <  m_rent and r['total_revenue'] <  m_rev
        else 'Question Marks'), axis=1)

    return df_genre, df_monthly

try:
    df, df_month = fetch_data()
except Exception as e:
    st.error(f"❌ Koneksi Database Gagal: {e}")
    st.stop()

# Helpers
def f_rp(n): return f"Rp{n:,.0f}".replace(",", ".")

PLOTLY_DARK = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(10,13,20,0)",
    plot_bgcolor="rgba(10,13,20,0)",
    font=dict(family="DM Sans", color="#94a3b8"),
)

# ─────────────────────────────────────────────
# 4. HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="dash-header">
  <div class="dash-title">Category Performance</div>
  <div class="dash-sub">🎬 DVDRental ·  Live Rate $1 = Rp16.000</div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# 5. KPI CARDS (custom HTML for polish)
# ─────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
total_rentals_global = df['total_rentals'].sum()

kpis = [
    ("Market Leader",       df.loc[df['total_rentals'].idxmax(), 'category'],     "👑 Most Rented Genre"),
    ("Total Revenue",       f_rp(df['revenue_idr'].sum()),                         f"${df['total_revenue'].sum():,.0f} USD"),
    ("Avg Yield / Film",    f_rp(df['yield_per_film_idr'].mean()),                 "Per judul film"),
    ("Total Transactions", f"{total_rentals_global:,}",                             "Total volume penyewaan"),
]
for col, (label, val, sub) in zip([c1, c2, c3, c4], kpis):
    col.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-label">{label}</div>
      <div class="kpi-value">{val}</div>
      <div class="kpi-sub">{sub}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# 6. AI ADVISOR
# ─────────────────────────────────────────────
st.markdown('<div class="section-label">🤖 AI Advisor</div>', unsafe_allow_html=True)
user_query = st.text_input(
    "", placeholder="Coba tanya: 'genre paling untung?'  ·  'bulan paling untung?'  ·  'keuntungan saat ini?'"
)

if user_query:
    q = user_query.lower()
    current_rev = df['revenue_idr'].sum()

    def check_nlp(user_input, keywords):
        for word in user_input.split():
            best_match, score = process.extractOne(word, keywords)
            if score > 80: return True
        return False

    def get_season(month_name):
        m = str(month_name).lower().strip()
        if m in ['december','january','february']: return "Winter ❄️"
        if m in ['march','april','may']:            return "Spring 🌸"
        if m in ['june','july','august']:           return "Summer ☀️"
        if m in ['september','october','november']: return "Fall 🍂"
        return "Unknown"

    df_month['season'] = df_month['month_name'].apply(get_season)
    season_stats = df_month.groupby('season')['revenue_idr'].sum()
    best_season  = season_stats.idxmax()
    worst_season = season_stats.idxmin()

    st.markdown('<div class="ai-box">', unsafe_allow_html=True)
    st.markdown("<h3>🧠 AI Strategic Insight</h3>", unsafe_allow_html=True)

    # Populer vs Profitable
    if check_nlp(q, ["populer","laris","sering","banyak","sewa","banding"]):
        most_rented     = df.loc[df['total_rentals'].idxmax()]
        most_profitable = df.loc[df['revenue_idr'].idxmax()]
        ca, cb = st.columns(2)
        with ca:
            st.metric("🔥 Paling Sering Disewa", most_rented['category'],
                      f"{most_rented['total_rentals']} sewa")
        with cb:
            st.metric("💰 Revenue Tertinggi", most_profitable['category'],
                      f_rp(most_profitable['revenue_idr']))
        st.divider()
        if most_rented['category'] == most_profitable['category']:
            st.success(f"✅ **{most_rented['category']}** adalah juara mutlak — paling populer sekaligus paling menguntungkan.")
        else:
            st.warning(f"⚠️ **{most_rented['category']}** lebih sering disewa, namun **{most_profitable['category']}** lebih menguntungkan secara finansial.")
            st.info("💡 Kemungkinan disebabkan oleh tarif sewa lebih tinggi atau denda keterlambatan di genre tersebut.")

    # Bulanan / Seasonal
    if check_nlp(q, ["bulan","kapan","waktu","season","musim"]):
        best_m  = df_month.loc[df_month['revenue_idr'].idxmax()]
        worst_m = df_month.loc[df_month['revenue_idr'].idxmin()]
        if any(w in q for w in ["untung","puncak","terbaik"]):
            st.metric("📈 Bulan Paling Untung", best_m['month_name'].strip(), f_rp(best_m['revenue_idr']))
            st.metric("🏆 Season Teruntung", best_season, f_rp(season_stats.max()))
        elif any(w in q for w in ["rugi","lemah","sepi"]):
            st.metric("📉 Bulan Paling Sepi", worst_m['month_name'].strip(), f_rp(worst_m['revenue_idr']))
            st.metric("❄️ Season Terlemah", worst_season, f_rp(season_stats.min()))
        else:
            ca, cb = st.columns(2)
            ca.metric("📈 Puncak", best_m['month_name'].strip(),  f_rp(best_m['revenue_idr']))
            cb.metric("📉 Terendah", worst_m['month_name'].strip(), f_rp(worst_m['revenue_idr']))

    # Genre lemah
    elif check_nlp(q, ["genre","kategori"]) and any(w in q for w in ["rugi","lemah","buruk","jelek","terendah"]):
        worst = df.loc[df['revenue_idr'].idxmin()]
        st.metric("⚠️ Genre Paling Lemah", worst['category'], f_rp(worst['revenue_idr']))
        st.warning(f"Saran: Kurangi stok atau buat promo 'Bundle' untuk genre **{worst['category']}**.")

    # Keuntungan saat ini
    if check_nlp(q, ["sekarang","saat ini","total","omzet","pendapatan"]) or "keuntungan" in q:
        total_now = df['revenue_idr'].sum()
        target    = 1_000_000_000
        pct       = total_now / target
        st.metric("💰 Total Omzet", f_rp(total_now))
        st.progress(min(pct, 1.0), text=f"Target tercapai: {pct*100:.1f}% dari {f_rp(target)}")
        if total_now > 800_000_000:
            st.success("🚀 Performa sangat kuat! Hampir mencapai target.")
        else:
            st.warning("📈 Performa stabil. Tingkatkan promosi untuk mencapai target.")

    # Prediksi
    elif check_nlp(q, ["prediksi","proyeksi","depan","target"]):
        st.metric("🔮 Proyeksi Bulan Depan", f_rp(current_rev * 1.07), "+7% estimasi")

    # Genre untung
    elif check_nlp(q, ["juara","tertinggi","untung","profit","cuan"]) and "genre" in q:
        top = df.loc[df['revenue_idr'].idxmax()]
        st.metric("🏆 Genre Ter-Cuan", top['category'], f_rp(top['revenue_idr']))

    # Konversi
    elif any(w in q for w in ["konversi","$","rp"]):
        nums = re.findall(r'\d+(?:\.\d+)?', q.replace(',',''))
        if nums:
            val = float(nums[0])
            if "rp" in q: st.write(f"🇮🇩 {f_rp(val)} ≈ **${val/USD_TO_IDR:,.2f}**")
            else:          st.write(f"💵 ${val:,.2f} ≈ **{f_rp(val*USD_TO_IDR)}**")

    else:
        st.info("💡 Coba tanya: *'Bulan apa yang paling rugi?'* · *'Genre apa yang paling lemah?'* · *'Keuntungan saat ini?'*")

    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# 7. TABS
# ─────────────────────────────────────────────
tab_ana, tab_diag, tab_rep, tab_sim = st.tabs([
    "  📈  Data Analytics  ",
    "  📊  Visual Diagrams  ",
    "  📜  Report  ",
    "  🔮  Growth Simulator  ",
])

# ── TAB 1: Analytics ─────────────────────────
with tab_ana:
    st.markdown('<div class="section-label">Comprehensive Category Matrix</div>', unsafe_allow_html=True)

    df_clean = df[['category','total_rentals','revenue_idr','yield_per_film_idr','cluster']].copy()
    df_clean['avg_per_rental']   = df_clean['revenue_idr'] / df_clean['total_rentals']
    df_clean['Rank Terlaris']    = df_clean['total_rentals'].rank(ascending=False, method='min').astype(int)
    df_clean['Rank Profitable']  = df_clean['revenue_idr'].rank(ascending=False, method='min').astype(int)

    def fmt(n): return f"Rp{n:,.0f}".replace(",",".")
    df_disp = df_clean.copy()
    df_disp['revenue_idr']        = df_disp['revenue_idr'].apply(fmt)
    df_disp['avg_per_rental']     = df_disp['avg_per_rental'].apply(fmt)
    df_disp['yield_per_film_idr'] = df_disp['yield_per_film_idr'].apply(fmt)

    df_disp = df_clean[[
        'Rank Terlaris','Rank Profitable','category','total_rentals',
        'revenue_idr','avg_per_rental','yield_per_film_idr','cluster'
    ]].copy()
    df_disp.columns = ['🏆 Terlaris','💰 Profitable','Genre','Total Sewa',
                        'Total Omzet','Rata-rata/Sewa','Yield/Film','Status']
    st.dataframe(
            df_disp.sort_values('💰 Profitable'), 
            use_container_width=True, 
            hide_index=True,
            column_config={
                "Total Omzet": st.column_config.NumberColumn(format="Rp %,.0f"),
                "Rata-rata/Sewa": st.column_config.NumberColumn(format="Rp %,.0f"),
                "Yield/Film": st.column_config.NumberColumn(format="Rp %,.0f")
            }
        )
# ── TAB 2: Diagrams ──────────────────────────
with tab_diag:
    r1a, = st.columns(1)

    with r1a:
        st.markdown('<div class="section-label">BCG Portfolio Matrix</div>', unsafe_allow_html=True)
        fig_bcg = px.scatter(
            df, x='total_rentals', y='revenue_idr', text='category',
            size='yield_per_film_idr', color='cluster',
            color_discrete_map={"Stars":"#f59e0b","Cash Cows":"#10b981","Question Marks":"#6366f1"},
            height=500,
        )
        fig_bcg.update_traces(textposition='top center', textfont_size=9)
        fig_bcg.update_layout(**PLOTLY_DARK, showlegend=True, margin=dict(l=10,r=10,t=10,b=10))
        st.plotly_chart(fig_bcg, use_container_width=True)    

    st.divider()

    r2a, r2b = st.columns(2)

    with r2a:
        st.markdown('<div class="section-label">Pareto Analysis</div>', unsafe_allow_html=True)
        df_p      = df.sort_values('revenue_idr', ascending=False).copy()
        df_p['cum'] = df_p['revenue_idr'].cumsum() / df_p['revenue_idr'].sum() * 100
        fig_p = go.Figure()
        fig_p.add_trace(go.Bar(x=df_p['category'], y=df_p['revenue_idr'],
                               marker_color='#3b82f6', name="Revenue"))
        fig_p.add_trace(go.Scatter(x=df_p['category'], y=df_p['cum'],
                                   yaxis="y2", name="Kumulatif %",
                                   line=dict(color="#f59e0b", width=2)))
        fig_p.update_layout(
            **PLOTLY_DARK,
            yaxis2=dict(overlaying="y", side="right", range=[0,110], showgrid=False),
            margin=dict(l=10,r=40,t=10,b=50), height=380, showlegend=True,
        )
        st.plotly_chart(fig_p, use_container_width=True)

    with r2b:
        st.markdown('<div class="section-label">Monthly Revenue Trend</div>', unsafe_allow_html=True)
        fig_t = px.line(
            df_month, x='month_name', y='revenue_idr', markers=True, height=380,
        )
        fig_t.update_traces(line_color='#10b981', line_width=2.5,
                             marker=dict(size=7, color='#10b981'))
        fig_t.update_layout(**PLOTLY_DARK, margin=dict(l=10,r=10,t=10,b=50))
        st.plotly_chart(fig_t, use_container_width=True)

# ── TAB 3: Report ───────────────────
with tab_rep:
    # ── Pre-compute semua angka yang dipakai di report & konsisten dengan simulator ──
    base_rev          = df['revenue_idr'].sum()
    best_potential    = df.loc[df['yield_per_film_idr'].idxmax(), 'category']
    worst_genre       = df.loc[df['revenue_idr'].idxmin(), 'category']
    top_rental_genre  = df.loc[df['total_rentals'].idxmax(), 'category']
    top_yield_genre   = df.loc[df['yield_per_film_idr'].idxmax(), 'category']
    top_yield_val     = df['yield_per_film_idr'].max()

    # Asumsi strategi — SAMA dengan default slider di Growth Simulator
    PRICE_LIFT   = 0.07   # +7% price increase
    STOCK_LIFT   = 0.10   # +10% stock expansion  → kontribusi 40% ke revenue
    CHURN_RISK   = 0.05   # -5%  churn / loss risk

    rev_from_price  = base_rev * PRICE_LIFT
    rev_from_stock  = base_rev * STOCK_LIFT * 0.4
    rev_lost_churn  = (base_rev + rev_from_price + rev_from_stock) * CHURN_RISK
    projected_rev   = (base_rev * (1 + PRICE_LIFT + STOCK_LIFT * 0.4)) * (1 - CHURN_RISK)
    net_gain        = projected_rev - base_rev
    realloc_amount  = base_rev * 0.20   # 20% dari base revenue

    # Genre paling lemah (bottom 3 untuk bundling)
    bottom3 = df.sort_values('revenue_idr').head(3)['category'].tolist()
    stars   = df[df['cluster']=='Stars']['category'].tolist()
    cows    = df[df['cluster']=='Cash Cows']['category'].tolist()

    st.markdown("""
    <style>
    .rep-title {
        font-family:'Playfair Display',serif;
        font-size:1.8rem; font-weight:900;
        text-align:center; color:#e2e8f0;
        letter-spacing:-0.5px; margin-bottom:0.3rem;
    }
    .rep-byline { text-align:center; color:#64748b; font-size:0.8rem;
                  letter-spacing:0.08em; text-transform:uppercase; margin-bottom:1.5rem; }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="rep-title">REPORT</div>', unsafe_allow_html=True)
    st.markdown('<div class="rep-byline">Category Performance Analysis · DVDRental Database</div>', unsafe_allow_html=True)
    st.divider()

    # 1. Pendahuluan
    st.markdown('<div class="rep-section">1 · Pendahuluan & Metodologi</div>', unsafe_allow_html=True)
    st.write("""
    Laporan ini menyajikan analisis performa 16 kategori film pada database **dvdrental**.
    Data diolah menggunakan integrasi PostgreSQL dan Python untuk mengukur efisiensi operasional
    dan finansial. Analisis difokuskan pada identifikasi genre yang memberikan kontribusi nilai
    tertinggi bagi perusahaan.
    """)

    # 2. Definisi Metrik
    st.markdown('<div class="rep-section">2 · Definisi Metrik Utama</div>', unsafe_allow_html=True)
    m1, m2 = st.columns(2)
    with m1:
        st.write("**Total Rental** — Indikator popularitas genre.")
        st.write("**Total Revenue** — Indikator profitabilitas genre.")
    
    # 3. Ranking
    st.markdown('<div class="rep-section">3 · Ranking Performa Genre</div>', unsafe_allow_html=True)
    r1, r2 = st.columns(2)
    with r1:
        st.write("**🏆 Top 5 — Popularitas (Rental)**")
        for i, row in enumerate(df.sort_values('total_rentals', ascending=False).head(5).itertuples(), 1):
            st.write(f"{i}. {row.category} — {row.total_rentals:,} sewa")
    with r2:
        st.write("**💰 Top 5 — Profitabilitas (Revenue)**")
        for i, row in enumerate(df.sort_values('revenue_idr', ascending=False).head(5).itertuples(), 1):
            st.write(f"{i}. {row.category} — {f_rp(row.revenue_idr)}")

    # 4. Deep Insight
    st.markdown('<div class="rep-section">4 · Deep Insight: Popularity vs Profitability</div>', unsafe_allow_html=True)
    st.write(f"""
    Data menunjukkan adanya perbedaan antara genre yang **"ramai"** dan genre yang **"untung"**.

    Genre **{top_rental_genre}** memimpin volume sewa, namun genre **{top_yield_genre}** memiliki efisiensi
    profit tertinggi per film ({f_rp(top_yield_val)}).

    Pelanggan pada genre populer cenderung mencari variasi, sehingga membutuhkan stok besar.
    Genre efisien umumnya memiliki komunitas setia yang tidak keberatan membayar lebih tinggi.
    """)

    # 5. BCG Klasifikasi
    st.markdown('<div class="rep-section">5 · Klasifikasi Portofolio (BCG)</div>', unsafe_allow_html=True)
    
    b1, b2 = st.columns(2)
    with b1:
        st.success(f"**⭐ STARS — High Volume & Profit**\n\n{', '.join(stars)}")
    with b2:
        st.warning(f"**💰 CASH COWS — Stable, Low Growth**\n\n{', '.join(cows)}")

    # 6. Strategic Action Plan — angka selaras dengan Growth Simulator
    st.markdown('<div class="rep-section">6 · Strategic Action Plan</div>', unsafe_allow_html=True)

    st.markdown("""
    """, unsafe_allow_html=True)

    # Strategi 1
    st.markdown('<div class="strategy-label">🚀 STRATEGI 1 — PRICE OPTIMIZATION (+7%)</div>', unsafe_allow_html=True)
    s1a, s1b = st.columns([2.2, 1]) 
    with s1a:
        st.markdown(f"""
        <div class="strategy-desc">
            Melakukan penyesuaian harga moderat sebesar <b>7%</b> pada genre <b>{best_potential}</b> dan seluruh kategori STARS. 
            Kenaikan ini dijaga tetap di bawah ambang batas 10% untuk menjaga <b>customer loyalty</b> sambil tetap mengoptimalkan 
            margin pada genre dengan Yield/Film tertinggi ({f_rp(top_yield_val)}).
            <br><br>
            <i>Basis:</i> Penyesuaian harga di level inflasi (single digit) lebih mudah diterima pelanggan 
            dan meminimalisir risiko perpindahan ke kompetitor.
        </div>
        """, unsafe_allow_html=True)

    with s1b:
        # Gunakan variabel rev_from_price yang nilainya otomatis berubah mengikuti slider
        st.metric("💰 Tambahan Revenue (est.)", f_rp(rev_from_price), 
                delta=f"+7% dari {f_rp(base_rev)}", delta_color="normal")
    st.divider()

    # Strategi 2
    st.markdown('<div class="strategy-label">📦 STRATEGI 2 — TARGETED STOCK EXPANSION (+10%)</div>', unsafe_allow_html=True)
    s2a, s2b = st.columns([2.2, 1])
    with s2a:
        st.write(f"""
        Tambah stok inventaris sebesar **10%** secara selektif pada genre STARS
        ({', '.join(stars[:2]) if stars else '—'}).
        Model menggunakan **faktor konversi 40%**, mengingat tidak seluruh unit baru akan langsung tersewa secara bersamaan. 
        Langkah ini diproyeksikan menyumbang kenaikan pendapatan sebesar

        Untuk genre **{worst_genre}** dan {', '.join(bottom3[1:]) if len(bottom3) > 1 else '—'},
        kurangi stok 10–15% dan alihkan anggaran pembelian ke genre STARS.
        Nilai realokasi yang dibebaskan: **{f_rp(realloc_amount)}** (setara 20% total revenue saat ini).
        """)
    with s2b:
        st.metric("📦 Tambahan Revenue dari Stok (est.)", f_rp(rev_from_stock),
                  f"40% konversi dari ekspansi 10%")

    st.divider()

    # Strategi 3
    st.markdown('<div class="strategy-label">🛡️ Strategi 3 — Churn Mitigation (Target < 5%)</div>', unsafe_allow_html=True)

    s3a, s3b = st.columns([2.2, 1])
    with s3a:
        st.markdown(f"""
        <div class="strategy-desc">
            Setiap penyesuaian harga memiliki risiko kehilangan pelanggan (<b>churn</b>). 
            Dengan kenaikan moderat 7%, model memperhitungkan risiko konservatif sebesar <b>5%</b> 
            dari proyeksi revenue gabungan.
            <br><br>
            <b>Mitigasi Operasional:</b>
            <ul>
                <li><b>Loyalty Program:</b> Reward khusus untuk pelanggan <i>high-frequency</i>.</li>
                <li><b>Bundle Pairing:</b> Gabungkan 1 film STARS + 1 Cash Cow untuk menjaga kepuasan harga.</li>
                <li><b>Service Excellence:</b> Menjaga agar kenaikan harga tetap terasa sepadan dengan nilai pelayanan yang diterima pelanggan.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with s3b:
        # f_rp adalah fungsi format rupiah Anda
        st.metric("⚠️ Estimasi Risiko Revenue", f"-{f_rp(rev_lost_churn)}", 
                "Antisipasi fluktuasi pelanggan", delta_color="inverse")

    st.divider()

    # Ringkasan Proyeksi
    st.markdown('<div class="rep-section">7 · Ringkasan Proyeksi Finansial</div>', unsafe_allow_html=True)

    p1, p2, p3 = st.columns(3)
    p1.metric("📌 Revenue Saat Ini",   f_rp(base_rev))
    p2.metric("🚀 Revenue Proyeksi",   f_rp(projected_rev), f_rp(net_gain))
    p3.metric("📈 Net Growth",
              f"{(net_gain / base_rev * 100):+.1f}%",
              "Price +7% · Stock +10% · Churn -5%")

    st.info(f"""
**Cara membaca angka ini:** Revenue proyeksi **{f_rp(projected_rev)}** dihitung dari:

1. Base revenue {f_rp(base_rev)}
2. **+{f_rp(rev_from_price)}** dari price optimization (+7%)
3. **+{f_rp(rev_from_stock)}** dari stock expansion (+10% × faktor konversi 40%)
4. **−{f_rp(rev_lost_churn)}** dikurangi risiko churn (5%)

    """)

# ── TAB 4: Growth Simulator ───────────────────
with tab_sim:
    st.markdown('<div class="section-label">🔮 Growth & Risk Simulator</div>', unsafe_allow_html=True)

    ctrl, result = st.columns([1, 2], gap="large")

    with ctrl:
        st.markdown("**Parameter Simulasi**")
        st.caption("Default parameter selaras dengan asumsi strategis di tab 📜 Report.")
        s_price = st.slider("📈 Price Increase (%)",  0, 100, 7)
        s_inv   = st.slider("📦 Stock Expansion (%)", 0, 100, 10)
        s_churn = st.slider("⚠️ Loss Risk / Churn (%)", 0, 50, 5)

    with result:
        base      = df['revenue_idr'].sum()
        rev_price = base * (s_price / 100)
        rev_stock = base * (s_inv / 100) * 0.4
        projected = (base * (1 + s_price/100 + s_inv/100 * 0.4)) * (1 - s_churn/100)
        net_change = projected - base
        rev_churn_loss = (base + rev_price + rev_stock) * (s_churn / 100)

        if net_change < 0:
            delta_val = f"-Rp{abs(net_change):,.0f}".replace(",",".")
        else:
            delta_val = f"Rp{net_change:,.0f}".replace(",",".")

        ca, cb = st.columns(2)
        ca.metric("📌 Current Revenue",   f_rp(base))
        cb.metric("🚀 Projected Revenue", f_rp(projected), delta_val)

        fig_sim = go.Figure(go.Bar(
            x=["Current", "Projected"],
            y=[base, projected],
            marker_color=["#3b82f6", "#10b981" if projected > base else "#ef4444"],
            text=[f_rp(base), f_rp(projected)],
            textposition='outside',
            textfont=dict(size=11, color="#e2e8f0"),
        ))
        fig_sim.update_layout(
            **PLOTLY_DARK,
            height=320,
            showlegend=False,
            margin=dict(l=10, r=10, t=30, b=10),
            yaxis=dict(showticklabels=False, showgrid=False),
        )
        st.plotly_chart(fig_sim, use_container_width=True)

        # ── Breakdown narasi proyeksi ──
        st.markdown(f"""
        <div class="sim-note">
        <strong>📊 Breakdown Kalkulasi</strong><br><br>
        🔵 &nbsp;Base revenue &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;: <strong>{f_rp(base)}</strong><br>
        🟢 &nbsp;+ Price lift ({s_price}%) &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;: <strong>+{f_rp(rev_price)}</strong><br>
        🟢 &nbsp;+ Stock expansion ({s_inv}% × 40%): <strong>+{f_rp(rev_stock)}</strong><br>
        🔴 &nbsp;− Churn / loss risk ({s_churn}%) &nbsp;&nbsp;: <strong>−{f_rp(rev_churn_loss)}</strong><br>
        ────────────────────────────<br>
        🚀 &nbsp;<strong>Projected revenue &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;: {f_rp(projected)}</strong>
        &nbsp;({(net_change/base*100):+.1f}%)
        </div>
        """, unsafe_allow_html=True)

        # Konteks kualitatif
        if s_price == 0 and s_inv == 0:
            st.warning("⚠️ Tanpa intervensi apapun, revenue tetap datar. Gunakan slider untuk mensimulasikan skenario.")
        elif projected > base * 1.1:
            st.success(f"🚀 Skenario ini menghasilkan pertumbuhan **{(net_change/base*100):.1f}%** — selaras dengan target ekspansi di Action Plan.")
        elif projected < base:
            st.error(f"🔴 Churn terlalu tinggi menggerus gain dari price & stock. Turunkan churn risk atau naikkan price lift.")
        else:
            st.info(f"📈 Pertumbuhan moderat **{(net_change/base*100):.1f}%**. Sesuaikan slider untuk mengeksplorasi skenario optimistis vs pesimistis.")