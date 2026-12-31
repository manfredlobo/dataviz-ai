"""Run with: python -m streamlit run app.py"""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from config import APP_NAME, SUPPORTED_FILES, CHART_TYPES
from ai_engine import extract_data, data_summary, column_profile, clean_data

st.set_page_config(page_title=APP_NAME, page_icon="📊", layout="wide")
st.title("📊 DataViz AI")
st.caption("Upload your data, explore its quality and build interactive charts.")

with st.sidebar:
    st.header("Data source")
    source = st.radio("Choose a dataset", ["Sample sales data", "Upload a file"])
    uploaded = st.file_uploader("Select CSV or Excel", type=SUPPORTED_FILES) if source == "Upload a file" else None
    st.header("Data cleaning")
    dedup = st.checkbox("Remove duplicate rows")
    drop_missing = st.checkbox("Remove rows with missing values")

try:
    if source == "Sample sales data":
        df = pd.read_csv(Path(__file__).with_name("sample_sales.csv"))
    elif uploaded is None:
        st.info("Upload a CSV or Excel file using the sidebar to begin.")
        st.stop()
    else:
        sheet = 0
        if uploaded.name.lower().endswith(".xlsx"):
            with pd.ExcelFile(uploaded, engine="openpyxl") as workbook:
                sheet = st.sidebar.selectbox("Excel worksheet", workbook.sheet_names)
        df = extract_data(uploaded, sheet)
except Exception as error:
    st.error(f"Unable to read the file: {error}")
    st.stop()

if df.empty:
    st.warning("The selected dataset contains no data rows.")
    st.stop()

original_rows = len(df)
df = clean_data(df, dedup, drop_missing)
if df.empty:
    st.warning("No rows remain. Change the cleaning options.")
    st.stop()

if len(df) != original_rows:
    st.success(f"Cleaning removed {original_rows - len(df)} row(s).")

for col, (label, value) in zip(st.columns(4), data_summary(df).items()):
    col.metric(label, f"{value:,}")

preview, charts, quality = st.tabs(["Data preview", "Visualizations", "Data quality"])
numeric = df.select_dtypes(include="number").columns.tolist()
all_columns = df.columns.tolist()

with preview:
    st.subheader("Extracted data")
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("Download data as CSV", df.to_csv(index=False).encode("utf-8"),
                       "processed_data.csv", "text/csv")

with quality:
    st.subheader("Column profile")
    st.dataframe(column_profile(df), use_container_width=True)
    st.subheader("Descriptive statistics")
    st.dataframe(df.describe(include="all").transpose(), use_container_width=True)

with charts:
    st.subheader("Build a chart")
    chart = st.selectbox("Chart type", CHART_TYPES)
    fig = None
    try:
        if chart == "Correlation heatmap":
            if len(numeric) < 2:
                st.info("At least two numeric columns are required.")
            else:
                fig = px.imshow(df[numeric].corr(), text_auto=".2f",
                                color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                                title="Numeric correlation")
        elif chart == "Pie chart":
            category = st.selectbox("Category", all_columns)
            counts = df[category].dropna().astype(str).value_counts().head(12)
            if not counts.empty:
                pie = counts.rename_axis("Category").reset_index(name="Count")
                fig = px.pie(pie, names="Category", values="Count", hole=0.35,
                             title=f"Record counts by {category} (top 12)")
        elif not numeric:
            st.info("This chart requires a numeric column.")
        elif chart in ["Histogram", "Box plot"]:
            field = st.selectbox("Numeric field", numeric)
            fig = (px.histogram(df, x=field, nbins=20, title=f"Distribution of {field}")
                   if chart == "Histogram" else
                   px.box(df, y=field, title=f"Spread of {field}"))
        else:
            left, right = st.columns(2)
            x = left.selectbox("X-axis", numeric if chart == "Scatter plot" else all_columns)
            y = right.selectbox("Y-axis", numeric, index=min(1, len(numeric)-1))
            if chart == "Scatter plot":
                fig = px.scatter(df, x=x, y=y, title=f"{y} vs {x}")
            else:
                # Use distinct internal column names, even if X and Y are the same.
                grouped = pd.DataFrame({"Group": df[x], "Value": df[y]})
                method = st.radio("Aggregation", ["Sum", "Average"], horizontal=True)
                group = grouped.dropna(subset=["Group"]).groupby("Group", sort=False)["Value"]
                result = (group.sum(min_count=1) if method == "Sum" else group.mean()).reset_index()
                if chart == "Line chart":
                    result = result.sort_values("Group")
                    fig = px.line(result, x="Group", y="Value", markers=True,
                                  title=f"{method} of {y} by {x}")
                else:
                    fig = px.bar(result, x="Group", y="Value",
                                 title=f"{method} of {y} by {x}")
                fig.update_layout(xaxis_title=str(x), yaxis_title=f"{method} of {y}")
        if fig is not None:
            fig.update_layout(template="plotly_white", height=480, margin=dict(t=65,b=45,l=45,r=25))
            st.plotly_chart(fig, use_container_width=True)
        elif chart == "Pie chart":
            st.info("No non-missing values in the selected column.")
    except Exception as error:
        st.warning(f"Choose different chart columns: {error}")
