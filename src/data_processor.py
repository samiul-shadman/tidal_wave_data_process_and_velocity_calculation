from typing import Optional, Tuple

import pandas as pd


def load_excel_data(filepath: str) -> Tuple[pd.DataFrame, dict]:
    """
    Load and clean Excel data for tidal velocity calculation.

    Parameters:
    -----------
    filepath : str
        Path to the Excel file

    Returns:
    --------
    Tuple[pd.DataFrame, dict]
        Cleaned DataFrame and metadata dictionary
    """
    df = pd.read_excel(filepath, header=None)

    if len(df) < 3:
        raise ValueError(f"Excel file {filepath} has insufficient data rows")

    columns = ["idSite", "Site Name", "Date/Time", "Observed"]

    if df.shape[1] == 3:
        columns = ["Site Name", "Date/Time", "Observed"]

    df.columns = columns

    df = df.iloc[2:].reset_index(drop=True)

    df["Date/Time"] = pd.to_datetime(df["Date/Time"], errors='coerce')
    df["Observed"] = pd.to_numeric(df["Observed"], errors="coerce")

    df = df.dropna(subset=["Observed", "Date/Time"])

    df = df.sort_values("Date/Time").reset_index(drop=True)

    metadata = {
        "file": filepath,
        "original_rows": len(df),
        "columns": df.columns.tolist(),
        "date_range": (df["Date/Time"].min(), df["Date/Time"].max()),
        "observed_range": (df["Observed"].min(), df["Observed"].max()),
    }

    return df, metadata


def process_site_data(df: pd.DataFrame, site_name: str) -> pd.DataFrame:
    """
    Process site data to ensure consistent structure.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with site data
    site_name : str
        Name of the site

    Returns:
    --------
    pd.DataFrame
        Processed DataFrame with consistent columns
    """
    df = df.copy()

    required_cols = ["Site Name", "Date/Time", "Observed"]
    missing_cols = [col for col in required_cols if col not in df.columns]

    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    df["Site Name"] = df["Site Name"].fillna(site_name)

    if "idSite" not in df.columns:
        df["idSite"] = None

    df = df[["Site Name", "Date/Time", "Observed"]]

    return df
