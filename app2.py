

import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

st.set_page_config(
    page_title="E-Commerce Sales Funnel Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
    <style>
    .main-title {
        font-size: 2.4rem;
        font-weight: 800;
        margin-bottom: 0;
    }
    .sub-title {
        font-size: 1.05rem;
        opacity: 0.75;
        margin-top: 0.2rem;
        margin-bottom: 1.5rem;
    }
    div[data-testid="stMetric"] {
        background-color: rgba(127, 127, 127, 0.08);
        border: 1px solid rgba(127, 127, 127, 0.25);
        border-radius: 12px;
        padding: 15px 10px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 8px 18px;
    }
    section[data-testid="stSidebar"] {
        border-right: 1px solid rgba(127, 127, 127, 0.2);
    }
    </style>
""", unsafe_allow_html=True)


st.markdown('<p class="main-title">🛒 E-Commerce Sales Funnel Analysis Dashboard</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="sub-title">An interactive dashboard exploring customer behaviour, the sales funnel, '
    'cohort retention, and revenue performance across an e-commerce platform.</p>',
    unsafe_allow_html=True
)

with st.expander("📖 Project Description", expanded=False):
    st.markdown("""
    This dashboard analyzes customer session data from an e-commerce platform to understand:

    - **Data Cleaning** — duplicate removal, missing value checks, date parsing, and validation
      of numerical, categorical, and boolean columns.
    - **Exploratory Data Analysis (EDA)** — distributions of device type, user type, marketing
      channel, product category, revenue, ratings, and payment method, plus a correlation heatmap.
    - **Funnel Analysis** — how users move from Visit → Product View → Added to Cart → Purchase,
      and where the biggest drop-offs occur.
    - **Cohort Analysis** — monthly customer retention based on first visit month.
    - **Revenue Analysis** — revenue breakdown by product category and marketing channel.
    - **User Behaviour Heatmap** — relationship between device type and purchase behaviour.
    - **Business Insights** — key takeaways to guide funnel optimization and retention strategy.
    """)

st.divider()

@st.cache_data
def load_data(path="Ecommerce.csv"):
    """Load and clean the dataset using the same steps as the notebook."""
    Data = pd.read_csv(path)

    # Remove duplicate records
    Data = Data.drop_duplicates()

    # Convert visit_date to datetime (handle bad formats safely)
    Data["visit_date"] = pd.to_datetime(Data["visit_date"], format="%d-%m-%Y", errors="coerce")

    # Safety net: drop rows where critical fields are entirely missing
    critical_cols = [c for c in ["session_id", "customer_id"] if c in Data.columns]
    if critical_cols:
        Data = Data.dropna(subset=critical_cols)

    return Data

try:
    Data = load_data("Ecommerce.csv")
except FileNotFoundError:
    st.error(
        "⚠️ Could not find **Ecommerce.csv**. Place it in the same folder as `app.py` "
        "(same directory you run `streamlit run app.py` from) and reload the page."
    )
    st.stop()

if Data.empty:
    st.warning("The dataset loaded but contains no usable rows after cleaning.")
    st.stop()


st.sidebar.header("🔎 Filters")
st.sidebar.caption("Filter the dashboard by device, category, and marketing channel.")

def safe_options(col):
    """Return sorted unique non-null values for a column, or an empty list if missing."""
    if col in Data.columns:
        return sorted(Data[col].dropna().unique().tolist())
    return []

device_options = safe_options("device_type")
category_options = safe_options("product_category")
channel_options = safe_options("marketing_channel")

selected_devices = st.sidebar.multiselect("Device Type", device_options, default=[])
selected_categories = st.sidebar.multiselect("Product Category", category_options, default=[])
selected_channels = st.sidebar.multiselect("Marketing Channel", channel_options, default=[])

df = Data.copy()
if selected_devices:
    df = df[df["device_type"].isin(selected_devices)]
if selected_categories:
    df = df[df["product_category"].isin(selected_categories)]
if selected_channels:
    df = df[df["marketing_channel"].isin(selected_channels)]

st.sidebar.divider()
st.sidebar.caption(f"Showing **{len(df):,}** of **{len(Data):,}** total records")

if df.empty:
    st.warning("No records match the selected filters. Adjust filters in the sidebar.")
    st.stop()

total_customers = df["customer_id"].nunique() if "customer_id" in df.columns else np.nan
total_revenue = df["revenue"].sum() if "revenue" in df.columns else np.nan
total_purchases = int(df["purchased"].sum()) if "purchased" in df.columns else np.nan
total_products = df["product_category"].nunique() if "product_category" in df.columns else np.nan

k1, k2, k3, k4 = st.columns(4)
k1.metric("👥 Total Customers", f"{total_customers:,.0f}" if pd.notna(total_customers) else "N/A")
k2.metric("💰 Total Revenue", f"${total_revenue:,.0f}" if pd.notna(total_revenue) else "N/A")
k3.metric("🛒 Total Purchases", f"{total_purchases:,}" if pd.notna(total_purchases) else "N/A")
k4.metric("📦 Total Products (Categories)", f"{total_products:,}" if pd.notna(total_products) else "N/A")

st.divider()

tab_eda, tab_funnel, tab_cohort, tab_revenue, tab_behaviour, tab_insights = st.tabs([
    "📊 Exploratory Data Analysis",
    "📉 Funnel Analysis",
    "👥 Cohort Analysis",
    "💰 Revenue Analysis",
    "🔥 User Behaviour Heatmap",
    "💡 Business Insights"
])

with tab_eda:
    st.header("📊 Exploratory Data Analysis")
    st.caption("Distributions of key categorical and numerical variables in the dataset.")

    with st.container():
        c1, c2 = st.columns(2)

        with c1:
            if "device_type" in df.columns:
                fig = px.histogram(df, x="device_type", color="device_type",
                                    title="Distribution of Device Types")
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)

            if "marketing_channel" in df.columns:
                fig = px.histogram(df, x="marketing_channel", color="marketing_channel",
                                    title="Marketing Channel Distribution")
                fig.update_layout(showlegend=False, xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)

            if "revenue" in df.columns:
                fig = px.histogram(df, x="revenue", nbins=30, marginal="box",
                                    title="Revenue Distribution")
                st.plotly_chart(fig, use_container_width=True)

            if "payment_method" in df.columns:
                fig = px.histogram(df, x="payment_method", color="payment_method",
                                    title="Payment Method Distribution")
                fig.update_layout(showlegend=False, xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)

        with c2:
            if "user_type" in df.columns:
                fig = px.histogram(df, x="user_type", color="user_type",
                                    title="User Type Distribution")
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)

            if "product_category" in df.columns:
                fig = px.histogram(df, x="product_category", color="product_category",
                                    title="Product Category Distribution")
                fig.update_layout(showlegend=False, xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)

            if "rating" in df.columns:
                fig = px.histogram(df, x="rating", title="Customer Ratings")
                st.plotly_chart(fig, use_container_width=True)

            if "unit_price" in df.columns:
                fig = px.histogram(df, x="unit_price", nbins=30, marginal="box",
                                    title="Unit Price Distribution")
                st.plotly_chart(fig, use_container_width=True)

    # Correlation Heatmap
    st.subheader("Correlation Heatmap")
    numeric_df = df.select_dtypes(include="number")
    if not numeric_df.empty and numeric_df.shape[1] > 1:
        corr = numeric_df.corr()
        fig = px.imshow(
            corr, text_auto=".2f", color_continuous_scale="RdBu_r",
            title="Correlation Heatmap", aspect="auto"
        )
        fig.update_layout(height=650)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough numeric columns to compute a correlation heatmap.")

with tab_funnel:
    st.header("📉 Funnel Analysis")
    st.caption("How users move through Visit → Product View → Added to Cart → Purchase.")

    required_funnel_cols = {"session_id", "pages_viewed", "added_to_cart", "purchased"}
    if required_funnel_cols.issubset(df.columns):
        # --- Reused funnel calculation logic from the notebook ---
        visits = df["session_id"].nunique()
        product_views = df[df["pages_viewed"] > 0]["session_id"].nunique()
        added_to_cart = df[df["added_to_cart"] == 1]["session_id"].nunique()
        purchases = df[df["purchased"] == 1]["session_id"].nunique()

        funnel = pd.DataFrame({
            "Stage": ["Visits", "Product Views", "Added to Cart", "Purchased"],
            "Users": [visits, product_views, added_to_cart, purchases]
        })
        funnel["Drop-off (%)"] = (
            (funnel["Users"].shift(1) - funnel["Users"]) / funnel["Users"].shift(1) * 100
        )

        fc1, fc2 = st.columns([2, 1])
        with fc1:
            fig = px.funnel(funnel, x="Users", y="Stage", title="E-Commerce Sales Funnel")
            st.plotly_chart(fig, use_container_width=True)
        with fc2:
            st.subheader("Funnel Metrics")
            st.metric("Visits", f"{visits:,}")
            st.metric("Product Views", f"{product_views:,}")
            st.metric("Added to Cart", f"{added_to_cart:,}")
            st.metric("Purchased", f"{purchases:,}")

        st.subheader("Funnel Breakdown Table")
        st.dataframe(
            funnel.style.format({"Drop-off (%)": "{:.1f}%"}).background_gradient(
                subset=["Users"], cmap="Blues"
            ),
            use_container_width=True
        )

        valid_dropoffs = funnel.iloc[1:].dropna(subset=["Drop-off (%)"])
        if not valid_dropoffs.empty:
            worst_stage = valid_dropoffs.sort_values("Drop-off (%)", ascending=False).iloc[0]
            st.warning(
                f"📌 **Observation:** The largest drop-off occurs at the "
                f"**{worst_stage['Stage']}** stage ({worst_stage['Drop-off (%)']:.1f}%). "
                "Businesses should focus on improving this stage to increase overall conversion rates."
            )
    else:
        st.info("Required columns for funnel analysis are missing from the dataset.")

with tab_cohort:
    st.header("👥 Cohort Analysis")
    st.caption("Monthly customer retention based on the month of each customer's first visit.")

    required_cohort_cols = {"visit_date", "customer_id"}
    if required_cohort_cols.issubset(df.columns):
        cdf = df.dropna(subset=["visit_date"]).copy()

        if cdf.empty:
            st.info("No valid visit dates available to build cohorts.")
        else:
            # --- Reused cohort calculation logic from the notebook ---
            cdf["VisitMonth"] = cdf["visit_date"].dt.to_period("M")
            cdf["CohortMonth"] = cdf.groupby("customer_id")["VisitMonth"].transform("min")
            cdf["CohortIndex"] = (
                (cdf["VisitMonth"].dt.year - cdf["CohortMonth"].dt.year) * 12
                + (cdf["VisitMonth"].dt.month - cdf["CohortMonth"].dt.month)
                + 1
            )

            cohort = cdf.groupby(["CohortMonth", "CohortIndex"])["customer_id"] \
                        .nunique() \
                        .reset_index()

            cohort_table = cohort.pivot(
                index="CohortMonth", columns="CohortIndex", values="customer_id"
            )

            # Guard against division by zero / empty first column
            first_col = cohort_table.iloc[:, 0].replace(0, np.nan)
            retention = cohort_table.divide(first_col, axis=0) * 100
            retention.index = retention.index.astype(str)

            fig = px.imshow(
                retention, text_auto=".1f", color_continuous_scale="Blues",
                title="Customer Cohort Retention (%)", aspect="auto",
                labels=dict(x="Months Since First Visit", y="Cohort Month", color="Retention %")
            )
            fig.update_layout(height=600)
            st.plotly_chart(fig, use_container_width=True)

            st.info(
                "📌 **Observation:** The cohort analysis visualizes customer retention over time. "
                "Higher retention percentages indicate customers continue returning after their "
                "first visit, while lower percentages suggest declining repeat engagement."
            )
    else:
        st.info("Required columns for cohort analysis are missing from the dataset.")

with tab_revenue:
    st.header("💰 Revenue Analysis")

    rc1, rc2 = st.columns(2)

    with rc1:
        st.subheader("Revenue by Product Category")
        if {"product_category", "revenue"}.issubset(df.columns):
            revenue_by_category = (
                df.groupby("product_category")["revenue"]
                .sum()
                .sort_values(ascending=False)
                .reset_index()
            )
            fig = px.bar(
                revenue_by_category, x="product_category", y="revenue",
                color="product_category", title="Revenue by Product Category"
            )
            fig.update_layout(showlegend=False, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("`product_category` or `revenue` column not found.")

    with rc2:
        st.subheader("Revenue by Marketing Channel")
        if {"marketing_channel", "revenue"}.issubset(df.columns):
            revenue_by_channel = (
                df.groupby("marketing_channel")["revenue"]
                .sum()
                .sort_values(ascending=False)
                .reset_index()
            )
            fig = px.bar(
                revenue_by_channel, x="marketing_channel", y="revenue",
                color="marketing_channel", title="Revenue by Marketing Channel"
            )
            fig.update_layout(showlegend=False, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("`marketing_channel` column not available for this breakdown.")

    st.markdown(
        "📌 **Observation:** This visualization shows the total revenue generated by each "
        "product category and marketing channel, helping identify the strongest revenue drivers."
    )


with tab_behaviour:
    st.header("🔥 User Behaviour Heatmap")
    st.caption("Relationship between device type and customer purchase behaviour.")

    if {"device_type", "purchased"}.issubset(df.columns):
        heatmap_data = pd.crosstab(df["device_type"], df["purchased"])
        fig = px.imshow(
            heatmap_data, text_auto="d", color_continuous_scale="YlGnBu",
            title="Device Type vs Purchase", aspect="auto",
            labels=dict(x="Purchased", y="Device Type", color="Count")
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Required columns for the user behaviour heatmap are missing.")

with tab_insights:
    st.header("💡 Business Insights")
    st.caption("These are descriptive observations calculated from the current filters, not causal findings.")
    if {"marketing_channel", "purchased"}.issubset(df.columns):
        by_channel = df.groupby("marketing_channel")["purchased"].mean().dropna()
        if not by_channel.empty:
            best = by_channel.idxmax()
            st.write(
                f"Highest observed purchase rate: marketing channel code "
                f"**{best}** ({by_channel.loc[best]:.1%}) across the filtered sessions."
            )
    if {"product_category", "revenue"}.issubset(df.columns):
        by_category = df.groupby("product_category")["revenue"].sum().dropna()
        if not by_category.empty:
            top = by_category.idxmax()
            st.write(
                f"Largest observed revenue contribution: product category code "
                f"**{top}** (${by_category.loc[top]:,.2f})."
            )
    if {"purchased", "session_id"}.issubset(df.columns):
        visits = df["session_id"].nunique()
        purchases = df.loc[df["purchased"] == 1, "session_id"].nunique()
        if visits:
            st.write(
                f"Overall conversion: **{purchases / visits:.1%}** "
                f"({purchases:,} purchasing sessions from {visits:,} sessions)."
            )
    st.info(
        "The CSV uses numeric category codes without a verified label mapping. "
        "Differences across groups do not imply causation. "
        "Cohort retention is descriptive and may be affected by the selected filters."
    )


st.divider()
st.caption("E-Commerce Sales Funnel Analysis Dashboard · Built with Streamlit & Plotly")
