
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Sales Forecasting | BI Dashboard",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# 2. CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #0e1117;
    color: #ffffff;
}
[data-testid="stSidebar"] {
    background-color: #171c29;
}
.metric-card {
    background: linear-gradient(135deg, #202b43, #172033);
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #34425e;
}
.metric-label {
    color: #aab7cf;
    font-size: 14px;
}
.metric-value {
    color: #ffffff;
    font-size: 27px;
    font-weight: bold;
}
.section-title {
    color: #69b7ff;
    font-size: 23px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. FILE PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

possible_dirs = [
    BASE_DIR / "Sales_Forecasting_BI_Project(1)",
    BASE_DIR
]

PROJECT_DIR = next(
    (p for p in possible_dirs if (p / "data").exists()),
    BASE_DIR
)

DATA_DIR = PROJECT_DIR / "data"

SALES_FILE = DATA_DIR / "sales_data.csv"
FORECAST_FILE = DATA_DIR / "forecast_results.csv"

# ==========================================
# 4. LOAD DATA
# ==========================================

@st.cache_data
def load_csv(path):
    return pd.read_csv(path)

if not SALES_FILE.exists():
    st.error(f"Sales data not found: {SALES_FILE}")
    st.stop()

df = load_csv(str(SALES_FILE))

if not FORECAST_FILE.exists():
    forecast_df = pd.DataFrame()
else:
    forecast_df = load_csv(str(FORECAST_FILE))

# ==========================================
# 5. DATA CLEANING
# ==========================================

required_columns = [
    "Order_Date", "Sales", "Profit", "Quantity",
    "Product", "Category", "Region", "Discount"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    st.error(f"Missing required columns: {missing_columns}")
    st.stop()

df["Order_Date"] = pd.to_datetime(
    df["Order_Date"], errors="coerce"
)

for col in ["Sales", "Profit", "Quantity", "Discount", "Unit_Price"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["Order_Date", "Sales"])

# ==========================================
# 6. HEADER
# ==========================================

st.markdown("""
# 📊 Sales Forecasting & Business Intelligence
### Executive Analytics Dashboard
""")

st.caption(
    "Monitor business performance | Analyze sales | Explore future forecasts"
)

st.divider()

# ==========================================
# 7. SIDEBAR FILTERS
# ==========================================

st.sidebar.title("🎛️ Dashboard Controls")

min_date = df["Order_Date"].min().date()
max_date = df["Order_Date"].max().date()

date_range = st.sidebar.date_input(
    "📅 Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

filtered_df = df.copy()

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df = filtered_df[
        filtered_df["Order_Date"].dt.date.between(
            start_date, end_date
        )
    ]

regions = sorted(
    filtered_df["Region"].dropna().astype(str).unique()
)

selected_regions = st.sidebar.multiselect(
    "🌍 Select Region",
    regions,
    default=regions
)

filtered_df = filtered_df[
    filtered_df["Region"].astype(str).isin(selected_regions)
]

categories = sorted(
    filtered_df["Category"].dropna().astype(str).unique()
)

selected_categories = st.sidebar.multiselect(
    "📦 Select Category",
    categories,
    default=categories
)

filtered_df = filtered_df[
    filtered_df["Category"].astype(str).isin(selected_categories)
]

st.sidebar.divider()
st.sidebar.caption("Sales Forecasting & BI Dashboard")

if filtered_df.empty:
    st.warning("No sales records match the selected filters.")
    st.stop()

# ==========================================
# 8. KPI CARDS
# ==========================================

st.markdown('<p class="section-title">📈 Business Performance</p>',
            unsafe_allow_html=True)

total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_quantity = filtered_df["Quantity"].sum()
transactions = (
    filtered_df["Order_ID"].nunique()
    if "Order_ID" in filtered_df.columns
    else len(filtered_df)
)

avg_order = (
    total_sales / transactions if transactions else 0
)

def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    metric_card("💰 Total Revenue", f"₹{total_sales:,.2f}")

with c2:
    metric_card("📈 Total Profit", f"₹{total_profit:,.2f}")

with c3:
    metric_card("📦 Units Sold", f"{total_quantity:,.0f}")

with c4:
    metric_card("🛒 Transactions", f"{transactions:,}")

with c5:
    metric_card("🧾 Average Order", f"₹{avg_order:,.2f}")

st.divider()

# ==========================================
# 9. MONTHLY SALES TREND
# ==========================================

st.markdown('<p class="section-title">📅 Monthly Sales Performance</p>',
            unsafe_allow_html=True)

monthly = (
    filtered_df
    .set_index("Order_Date")
    .resample("MS")
    .agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )
    .reset_index()
)

fig = go.Figure()

fig.add_trace(go.Scatter(
    x=monthly["Order_Date"],
    y=monthly["Sales"],
    name="Revenue",
    mode="lines+markers",
    line=dict(width=3)
))

fig.add_trace(go.Scatter(
    x=monthly["Order_Date"],
    y=monthly["Profit"],
    name="Profit",
    mode="lines+markers",
    line=dict(width=3, dash="dot")
))

fig.update_layout(
    title="Monthly Revenue and Profit",
    template="plotly_dark",
    height=430,
    hovermode="x unified",
    xaxis_title="Month",
    yaxis_title="Amount"
)

st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 10. REGION AND CATEGORY ANALYSIS
# ==========================================

st.markdown('<p class="section-title">🌍 Regional & Category Analysis</p>',
            unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    region_data = (
        filtered_df.groupby("Region", as_index=False)
        .agg(Sales=("Sales", "sum"))
        .sort_values("Sales", ascending=False)
    )

    fig = px.bar(
        region_data,
        x="Region",
        y="Sales",
        color="Region",
        title="Sales by Region",
        template="plotly_dark",
        text_auto=".2s"
    )

    fig.update_layout(showlegend=False, height=400)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    category_data = (
        filtered_df.groupby("Category", as_index=False)
        .agg(Sales=("Sales", "sum"))
        .sort_values("Sales", ascending=False)
    )

    fig = px.pie(
        category_data,
        names="Category",
        values="Sales",
        hole=0.5,
        title="Revenue Distribution by Category",
        template="plotly_dark"
    )

    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 11. TOP 10 PRODUCTS
# ==========================================

st.markdown('<p class="section-title">🏆 Top 10 Best-Selling Products</p>',
            unsafe_allow_html=True)

top_products = (
    filtered_df.groupby("Product", as_index=False)
    .agg(
        Sales=("Sales", "sum"),
        Quantity=("Quantity", "sum"),
        Profit=("Profit", "sum")
    )
    .sort_values("Sales", ascending=False)
    .head(10)
)

fig = px.bar(
    top_products.sort_values("Sales"),
    x="Sales",
    y="Product",
    orientation="h",
    color="Sales",
    title="Top Products by Revenue",
    template="plotly_dark",
    text_auto=".2s"
)

fig.update_layout(height=450)
st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    top_products,
    use_container_width=True,
    hide_index=True
)

# ==========================================
# 12. PROFIT AND DISCOUNT ANALYSIS
# ==========================================

st.markdown('<p class="section-title">💹 Profit & Discount Analysis</p>',
            unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    profit_data = (
        filtered_df.groupby("Category", as_index=False)
        .agg(Profit=("Profit", "sum"))
    )

    fig = px.bar(
        profit_data,
        x="Category",
        y="Profit",
        color="Profit",
        title="Profit by Category",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:
    discount_data = (
        filtered_df.groupby("Discount", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        )
        .sort_values("Discount")
    )

    fig = px.scatter(
        discount_data,
        x="Discount",
        y="Profit",
        size="Sales",
        color="Sales",
        title="Discount vs Profit",
        template="plotly_dark",
        hover_data=["Sales"]
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 13. SALES FORECASTING
# ==========================================

st.divider()

st.markdown('<p class="section-title">🔮 Future Sales Forecast</p>',
            unsafe_allow_html=True)

if not forecast_df.empty:

    required_forecast = [
        "Date", "Forecast_Sales", "Lower_Bound", "Upper_Bound"
    ]

    if all(col in forecast_df.columns for col in required_forecast):

        forecast = forecast_df.copy()

        forecast["Date"] = pd.to_datetime(
            forecast["Date"], errors="coerce"
        )

        for col in ["Forecast_Sales", "Lower_Bound", "Upper_Bound"]:
            forecast[col] = pd.to_numeric(
                forecast[col], errors="coerce"
            )

        forecast = forecast.dropna(
            subset=required_forecast
        ).sort_values("Date")

        if not forecast.empty:

            forecast_total = forecast["Forecast_Sales"].sum()

            st.metric(
                "Total Forecasted Revenue",
                f"₹{forecast_total:,.2f}"
            )

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=forecast["Date"],
                y=forecast["Upper_Bound"],
                mode="lines",
                line=dict(width=0),
                showlegend=False,
                hoverinfo="skip"
            ))

            fig.add_trace(go.Scatter(
                x=forecast["Date"],
                y=forecast["Lower_Bound"],
                mode="lines",
                line=dict(width=0),
                fill="tonexty",
                fillcolor="rgba(0, 180, 255, 0.18)",
                name="Confidence Range"
            ))

            fig.add_trace(go.Scatter(
                x=forecast["Date"],
                y=forecast["Forecast_Sales"],
                mode="lines+markers",
                name="Forecast Sales",
                line=dict(width=3)
            ))

            fig.update_layout(
                title="Sales Forecast with Confidence Interval",
                template="plotly_dark",
                height=450,
                xaxis_title="Forecast Date",
                yaxis_title="Predicted Sales"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Forecast Data")
            st.dataframe(
                forecast,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.warning("No valid forecast rows found.")

    else:
        st.warning(
            "Forecast file must contain Date, Forecast_Sales, "
            "Lower_Bound and Upper_Bound columns."
        )

else:
    st.info("Forecast results are not available.")

# ==========================================
# 14. DOWNLOAD REPORTS
# ==========================================

st.divider()

st.markdown('<p class="section-title">📥 Download Reports</p>',
            unsafe_allow_html=True)

c1, c2 = st.columns(2)

with c1:
    st.download_button(
        "⬇️ Download Sales Report",
        filtered_df.to_csv(index=False).encode("utf-8"),
        "sales_report.csv",
        "text/csv"
    )

with c2:
    if not forecast_df.empty:
        st.download_button(
            "⬇️ Download Forecast Report",
            forecast_df.to_csv(index=False).encode("utf-8"),
            "forecast_report.csv",
            "text/csv"
        )

# ==========================================
# 15. FOOTER
# ==========================================

st.divider()

st.markdown("""
<center>
<h4>📊 Sales Forecasting & Business Intelligence</h4>
<p>Developed using Python | Pandas | Plotly | Streamlit</p>
<p>Interactive Business Analytics Dashboard</p>
</center>
""", unsafe_allow_html=True)
