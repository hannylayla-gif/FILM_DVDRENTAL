import streamlit as st
import pandas as pd
import os

st.set_page_config(
    page_title="Rental Behavior by Film",
    layout="wide"
)

# =========================
# STYLE
# =========================
st.markdown("""
<style>
    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 2rem;
        padding-left: 2.2rem;
        padding-right: 2.2rem;
    }

    section[data-testid="stSidebar"] {
        background-color: #f8fafc;
        padding-top: 1.4rem;
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.2rem;
        padding-left: 1.2rem;
        padding-right: 1.2rem;
    }

    .sidebar-title {
        font-size: 28px;
        font-weight: 700;
        color: #1f2937;
        margin-bottom: 6px;
        line-height: 1.2;
    }

    .sidebar-subtitle {
        color: #6b7280;
        font-size: 14px;
        margin-bottom: 22px;
        line-height: 1.5;
    }

    .page-wrap {
        margin-top: 0.35rem;
    }

    .page-title {
        font-size: 34px;
        font-weight: 700;
        color: #1f2937;
        margin-bottom: 6px;
        line-height: 1.2;
    }

    .page-subtitle {
        font-size: 16px;
        color: #6b7280;
        margin-bottom: 18px;
        line-height: 1.5;
    }

    .mini-card {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 14px 14px;
        text-align: center;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
        min-height: 96px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }

    .mini-label {
        font-size: 13px;
        color: #6b7280;
        margin-bottom: 6px;
    }

    .mini-value {
        font-size: 17px;
        font-weight: 600;
        color: #111827;
        line-height: 1.3;
        word-wrap: break-word;
    }

    hr {
        margin-top: 1.2rem !important;
        margin-bottom: 1.2rem !important;
    }
</style>
""", unsafe_allow_html=True)

# =========================
# LOAD DATA
# =========================
DATA_PATH = os.path.join("data", "person3_results.csv")

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)

    numeric_cols = ["stock_count", "rental_count", "rentals_per_copy"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    def classify_prediction(row):
        stock = row["stock_count"]
        rpc = row["rentals_per_copy"]

        if stock >= 4 and rpc < 2:
            return "Likely Underperform"
        elif stock >= 3 and rpc < 3:
            return "Need Review"
        else:
            return "Normal"

    df["prediction"] = df.apply(classify_prediction, axis=1)

    def action_label(row):
        if row["prediction"] == "Likely Underperform":
            return "Reduce stock or promote"
        elif row["prediction"] == "Need Review":
            return "Monitor rental movement"
        else:
            return "No action needed"

    df["suggestion"] = df.apply(action_label, axis=1)

    return df

df = load_data()

# =========================
# SIDEBAR
# =========================
st.sidebar.markdown('<div class="sidebar-title">Filter</div>', unsafe_allow_html=True)
st.sidebar.markdown(
    '<div class="sidebar-subtitle">Use the filters below to adjust the result.</div>',
    unsafe_allow_html=True
)

prediction_filter = st.sidebar.multiselect(
    "Prediction Category",
    options=["Normal", "Need Review", "Likely Underperform"],
    default=["Normal", "Need Review", "Likely Underperform"],
    placeholder="Choose category"
)

min_stock = int(df["stock_count"].min())
max_stock = int(df["stock_count"].max())

stock_range = st.sidebar.slider(
    "Stock Count Range",
    min_value=min_stock,
    max_value=max_stock,
    value=(min_stock, max_stock)
)

search_title = st.sidebar.text_input(
    "Search Film Title",
    placeholder="Type film title here..."
)

filtered_df = df[
    (df["prediction"].isin(prediction_filter)) &
    (df["stock_count"] >= stock_range[0]) &
    (df["stock_count"] <= stock_range[1])
].copy()

if search_title:
    filtered_df = filtered_df[
        filtered_df["title"].str.contains(search_title, case=False, na=False)
    ]

# =========================
# HEADER
# =========================
st.markdown('<div class="page-wrap">', unsafe_allow_html=True)
st.markdown('<div class="page-title">Rental Behavior by Film</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="page-subtitle">Analysis of film rental activity, stock usage, and underperforming film identification</div>',
    unsafe_allow_html=True
)
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("---")

# =========================
# KPI
# =========================
if not filtered_df.empty:
    total_films = len(filtered_df)
    most_favorite = filtered_df.loc[filtered_df["rental_count"].idxmax(), "title"]
    least_rented = filtered_df.loc[filtered_df["rental_count"].idxmin(), "title"]
    avg_rentals = filtered_df["rental_count"].mean()
    underperform_count = (filtered_df["prediction"] == "Likely Underperform").sum()
else:
    total_films = 0
    most_favorite = "-"
    least_rented = "-"
    avg_rentals = 0
    underperform_count = 0

c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    st.markdown(f"""
    <div class="mini-card">
        <div class="mini-label">Total Films</div>
        <div class="mini-value">{total_films}</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="mini-card">
        <div class="mini-label">Most Favorite Film</div>
        <div class="mini-value">{most_favorite}</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="mini-card">
        <div class="mini-label">Least Rented Film</div>
        <div class="mini-value">{least_rented}</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="mini-card">
        <div class="mini-label">Average Rentals</div>
        <div class="mini-value">{avg_rentals:.2f}</div>
    </div>
    """, unsafe_allow_html=True)

with c5:
    st.markdown(f"""
    <div class="mini-card">
        <div class="mini-label">Predicted Underperform</div>
        <div class="mini-value">{int(underperform_count)}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# =========================
# TABS
# =========================
tab1, tab2, tab3, tab4 = st.tabs([
    "Overview",
    "Top and Bottom Films",
    "Prediction",
    "Stock Efficiency"
])

with tab1:
    left, right = st.columns([1.5, 1])

    with left:
        st.subheader("Stock Count vs Rental Count")
        chart_df = filtered_df[["stock_count", "rental_count"]].copy()
        st.scatter_chart(chart_df, x="stock_count", y="rental_count")

    with right:
        st.subheader("Prediction Summary")
        summary = filtered_df["prediction"].value_counts().reset_index()
        summary.columns = ["Category", "Number of Films"]
        st.dataframe(summary, use_container_width=True, hide_index=True)

    st.write(
        "This view shows whether films with higher stock also have strong rental activity. "
        "Films with high stock but weak rental performance may need attention."
    )

with tab2:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Top 10 Most Favorite Films")
        top10 = filtered_df.sort_values("rental_count", ascending=False).head(10)
        st.bar_chart(top10.set_index("title")["rental_count"])
        st.dataframe(
            top10[["title", "stock_count", "rental_count", "rentals_per_copy"]],
            use_container_width=True,
            hide_index=True
        )

    with col2:
        st.subheader("Top 10 Least Rented Films")
        bottom10 = filtered_df.sort_values("rental_count", ascending=True).head(10)
        st.bar_chart(bottom10.set_index("title")["rental_count"])
        st.dataframe(
            bottom10[["title", "stock_count", "rental_count", "rentals_per_copy"]],
            use_container_width=True,
            hide_index=True
        )

with tab3:
    st.subheader("Prediction Result")

    st.write(
        "Prediction is based on stock count and rentals per copy. "
        "Films with higher stock but low rental efficiency are flagged for review."
    )

    prediction_result = filtered_df[
        filtered_df["prediction"].isin(["Likely Underperform", "Need Review"])
    ].sort_values(["rentals_per_copy", "rental_count"], ascending=[True, True])

    if prediction_result.empty:
        st.success("No films fall into the prediction category under the current filter.")
    else:
        st.dataframe(
            prediction_result[[
                "title",
                "stock_count",
                "rental_count",
                "rentals_per_copy",
                "prediction",
                "suggestion"
            ]],
            use_container_width=True,
            hide_index=True
        )

    st.markdown("**Prediction Rule**")
    st.write("- Likely Underperform: stock count >= 4 and rentals per copy < 2")
    st.write("- Need Review: stock count >= 3 and rentals per copy < 3")
    st.write("- Normal: all other films")

with tab4:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Highest Rentals per Copy")
        best_df = filtered_df.sort_values("rentals_per_copy", ascending=False).head(10)
        st.dataframe(
            best_df[["title", "stock_count", "rental_count", "rentals_per_copy"]],
            use_container_width=True,
            hide_index=True
        )

    with col2:
        st.subheader("Lowest Rentals per Copy")
        worst_df = filtered_df.sort_values("rentals_per_copy", ascending=True).head(10)
        st.dataframe(
            worst_df[["title", "stock_count", "rental_count", "rentals_per_copy"]],
            use_container_width=True,
            hide_index=True
        )

    st.write(
        "Rentals per copy helps measure stock efficiency. "
        "A lower value means each copy is rented less often."
    )