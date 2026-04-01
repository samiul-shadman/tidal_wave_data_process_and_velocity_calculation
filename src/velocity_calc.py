import pandas as pd
import numpy as np
from scipy.signal import savgol_filter
from typing import Tuple


def calculate_raw_velocity(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate raw tidal velocity from water level observations.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with 'Date/Time' and 'Observed' columns

    Returns:
    --------
    pd.DataFrame
        DataFrame with velocity_raw_m_s column added
    """
    df = df.copy()

    delta_observed = df['Observed'].diff()
    delta_time = df['Date/Time'].diff().dt.total_seconds()

    velocity_raw = delta_observed / delta_time

    df['velocity_raw_m_s'] = velocity_raw

    return df


def calculate_smoothed_velocity(df: pd.DataFrame, window_length: int = 5, polyorder: int = 2) -> pd.DataFrame:
    """
    Apply Savitzky-Golay filter to smooth velocity data.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with velocity_raw_m_s column
    window_length : int
        Window length for Savitzky-Golay filter (default: 5)
    polyorder : int
        Polynomial order for Savitzky-Golay filter (default: 2)

    Returns:
    --------
    pd.DataFrame
        DataFrame with velocity_smooth_m_s column added
    """
    df = df.copy()

    valid_mask = ~df['velocity_raw_m_s'].isna()
    valid_indices = df[valid_mask].index

    if len(valid_indices) < window_length:
        window_length = max(3, min(len(valid_indices), 5))

    if window_length % 2 == 0:
        window_length -= 1

    if window_length < 3 or len(valid_indices) < window_length:
        df['velocity_smooth_m_s'] = df['velocity_raw_m_s']
        return df

    velocity_smooth = np.full(len(df), np.nan)

    valid_velocity = df.loc[valid_indices, 'velocity_raw_m_s'].values

    try:
        smoothed = savgol_filter(valid_velocity, window_length=window_length, polyorder=polyorder)
        velocity_smooth[valid_indices] = smoothed
    except Exception as e:
        print(f"Warning: Savitzky-Golay filter failed: {e}. Using raw velocity.")
        velocity_smooth = df['velocity_raw_m_s'].values

    df['velocity_smooth_m_s'] = velocity_smooth

    return df


def format_velocity_output(df: pd.DataFrame) -> pd.DataFrame:
    """
    Format velocity columns for output.

    Converts velocity from m/s to mm/s (multiply by 10000)
    and formats to 5 decimal places.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with velocity_raw_m_s and velocity_smooth_m_s columns

    Returns:
    --------
    pd.DataFrame
        DataFrame with formatted velocity columns
    """
    df = df.copy()

    df['velocity_raw_m_s'] = (df['velocity_raw_m_s'] * 10000).round(5)
    df['velocity_smooth_m_s'] = (df['velocity_smooth_m_s'] * 10000).round(5)

    return df


def get_velocity_statistics(df: pd.DataFrame) -> dict:
    """
    Calculate statistics for velocity data.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with velocity columns

    Returns:
    --------
    dict
        Dictionary of statistics
    """
    stats = {
        'raw': {
            'min': df['velocity_raw_m_s'].min(),
            'max': df['velocity_raw_m_s'].max(),
            'mean': df['velocity_raw_m_s'].mean(),
            'std': df['velocity_raw_m_s'].std(),
            'median': df['velocity_raw_m_s'].median()
        },
        'smooth': {
            'min': df['velocity_smooth_m_s'].min(),
            'max': df['velocity_smooth_m_s'].max(),
            'mean': df['velocity_smooth_m_s'].mean(),
            'std': df['velocity_smooth_m_s'].std(),
            'median': df['velocity_smooth_m_s'].median()
        }
    }
    return stats
