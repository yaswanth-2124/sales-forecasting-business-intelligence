
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ---------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------
st.set_page_config(
    page_title="Sales Forecasting & BI",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Sales Forecasting & Business Intelligence")
st.markdown("### Interactive Sales Analytics Dashboard")
st.markdown("---")

# ---------------------------------
# 2. FIND PROJECT FILES
# ---------------------------------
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
SCREENSHOT_DIR = PROJECT_DIR / "screenshots"

SALES_FILE = DATA_DIR / "sales_data.csv"
FORECAST_FILE = DATA_DIR / "forecast_results.csv"

# ---------------------------------
# 3. LOAD DATASETS
# ---------------------------------
@st.cache_data
def load_data(file_path):
    return pd.read_csv(file_path)

if not SALES_FILE.exists():
    st.error(f"Sales dataset not found: {SALES_FILE}")
    st.stop()

if not FORECAST_FILE.exists():
    st.warning("Forecast results file was not found.")
    st.info("Run your forecasting model to generate forecast_results.csv.")
    forecast_df = pd.DataFrame()
else:
    forecast_df = load_data(str(FORECAST_FILE))

df = load_data(str(SALES_FILE))

# ---------------------------------
# 4. DATASET OVERVIEW
# ---------------------------------
st.header("📁 Dataset Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Records", f"{len(df):,}")

with col2:
    st.metric("Total Columns", len(df.columns))

with col3:
    st.metric("Missing Values", f"{df.isnull().sum().sum():,}")

with st.expander("View Sales Dataset"):
    st.dataframe(df.head(20), use_container_width=True)

# ---------------------------------
# 5. IDENTIFY IMPORTANT COLUMNS
# ---------------------------------
def find_column(data, keywords):
    for keyword in keywords:
        for column in data.columns:
            if keyword in str(column).lower():
                return column
    return None

date_col = find_column(df, ["date", "order_date", "month"])
sales_col = find_column(df, ["sales", "revenue", "amount"])

# ---------------------------------
# 6. SIDEBAR FILTERS
# ---------------------------------
st.sidebar.header("🔍 Dashboard Filters")

filtered_df = df.copy()

if date_col:
    filtered_df[date_col] = pd.to_datetime(
        filtered_df[date_col], errors="coerce"
    )

    valid_dates = filtered_df[date_col].dropna()

    if not valid_dates.empty:
        min_date = valid_dates.min().date()
        max_date = valid_dates.max().date()

        selected_dates = st.sidebar.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

        if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
            start_date, end_date = selected_dates
            filtered_df = filtered_df[
                filtered_df[date_col].dt.date.between(
                    start_date, end_date
                )
            ]

# ---------------------------------
# 7. KEY PERFORMANCE INDICATORS
# ---------------------------------
st.header("📈 Key Performance Indicators")

if sales_col:
    filtered_df[sales_col] = pd.to_numeric(
        filtered_df[sales_col], errors="coerce"
    )

    total_sales = filtered_df[sales_col].sum()
    average_sales = filtered_df[sales_col].mean()
    max_sales = filtered_df[sales_col].max()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Sales", f"{total_sales:,.2f}")
    c2.metric("Average Sales", f"{average_sales:,.2f}")
    c3.metric("Highest Sale", f"{max_sales:,.2f}")
    c4.metric("Total Transactions", f"{len(filtered_df):,}")
else:
    st.info("No sales/revenue column detected. Check your dataset column names.")

st.markdown("---")

# ---------------------------------
# 8. SALES ANALYSIS
# ---------------------------------
st.header("📊 Sales Analysis")

numeric_columns = filtered_df.select_dtypes(
    include="number"
).columns.tolist()

if numeric_columns:
    selected_column = st.selectbox(
        "Select a metric for analysis",
        numeric_columns
    )

    if date_col:
        chart_df = filtered_df.dropna(
            subset=[date_col, selected_column]
        ).sort_values(date_col)

        if not chart_df.empty:
            fig, ax = plt.subplots(figsize=(12, 5))
            ax.plot(
                chart_df[date_col],
                chart_df[selected_column],
                marker="o"
            )
            ax.set_title(f"{selected_column} Trend")
            ax.set_xlabel("Date")
            ax.set_ylabel(selected_column)
            ax.grid(True)
            plt.xticks(rotation=45)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
    else:
        st.bar_chart(filtered_df[selected_column])

# ---------------------------------
# 9. SALES FORECASTING
# ---------------------------------
st.header("🔮 Sales Forecasting Results")

if not forecast_df.empty:

    st.dataframe(forecast_df.head(20), use_container_width=True)

    forecast_date = find_column(
        forecast_df, ["date", "month", "period"]
    )

    actual_col = find_column(
        forecast_df, ["actual", "observed", "real_sales"]
    )

    predicted_col = find_column(
        forecast_df, ["forecast", "predicted", "prediction"]
    )

    if predicted_col:

        plot_df = forecast_df.copy()

        if forecast_date:
            plot_df[forecast_date] = pd.to_datetime(
                plot_df[forecast_date], errors="coerce"
            )
            plot_df = plot_df.sort_values(forecast_date)
            x_values = plot_df[forecast_date]
        else:
            x_values = range(len(plot_df))

        fig, ax = plt.subplots(figsize=(12, 5))

        if actual_col:
            ax.plot(
                x_values,
                plot_df[actual_col],
                label="Actual Sales",
                marker="o"
            )

        ax.plot(
            x_values,
            plot_df[predicted_col],
            label="Predicted Sales",
            marker="o",
            linestyle="--"
        )

        ax.set_title("Actual vs Predicted Sales")
        ax.set_xlabel("Date / Period")
        ax.set_ylabel("Sales")
        ax.legend()
        ax.grid(True)
        plt.xticks(rotation=45)
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

    else:
        st.warning(
            "Could not identify a forecast column. "
            "Check the column names in forecast_results.csv."
        )

else:
    st.info("Forecast data is not available yet.")

# ---------------------------------
# 10. POWER BI DASHBOARD
# ---------------------------------
st.header("📊 Power BI Executive Summary")

if SCREENSHOT_DIR.exists():

    image_files = []
    for extension in ["*.png", "*.jpg", "*.jpeg", "*.webp"]:
        image_files.extend(SCREENSHOT_DIR.glob(extension))

    if image_files:
        for image_file in sorted(image_files):
            st.subheader(image_file.stem.replace("_", " ").title())
            st.image(
                str(image_file),
                caption=image_file.name,
                use_container_width=True
            )
    else:
        st.info("Add Power BI dashboard screenshots to the screenshots folder.")

else:
    st.info("Screenshots folder not found.")

# ---------------------------------
# 11. DOWNLOAD DATA
# ---------------------------------
st.markdown("---")
st.header("📥 Download Reports")

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Sales Report",
    data=csv_data,
    file_name="sales_report.csv",
    mime="text/csv"
)

if not forecast_df.empty:
    forecast_csv = forecast_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Forecast Report",
        data=forecast_csv,
        file_name="forecast_report.csv",
        mime="text/csv"
    )

# ---------------------------------
# 12. FOOTER
# ---------------------------------
st.markdown("---")
st.caption(
    "Sales Forecasting & Business Intelligence Dashboard | "
    "Developed using Python, Pandas, Matplotlib and Streamlit"
)
