"""Extract, profile and clean tabular data using pandas."""
from pathlib import Path
import pandas as pd

def extract_data(file, sheet_name=0):
    extension = Path(file.name).suffix.lower()
    file.seek(0)
    if extension == ".csv":
        try:
            return pd.read_csv(file, encoding="utf-8-sig")
        except UnicodeDecodeError:
            file.seek(0)
            return pd.read_csv(file, encoding="cp1252")
    if extension == ".xlsx":
        return pd.read_excel(file, sheet_name=sheet_name, engine="openpyxl")
    raise ValueError("Please upload a CSV or XLSX file.")

def data_summary(df):
    return {
        "Rows": len(df),
        "Columns": len(df.columns),
        "Missing values": int(df.isna().sum().sum()),
        "Duplicate rows": int(df.duplicated().sum()),
    }

def column_profile(df):
    return pd.DataFrame({
        "Data type": df.dtypes.astype(str),
        "Missing values": df.isna().sum(),
        "Unique values": df.nunique(),
    })

def clean_data(df, remove_duplicates=False, drop_missing=False):
    cleaned = df.copy()
    if remove_duplicates:
        cleaned = cleaned.drop_duplicates()
    if drop_missing:
        cleaned = cleaned.dropna()
    return cleaned
