import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import pandas as pd
import numpy as np
from typing import List, Optional
from pathlib import Path

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 10


def plot_water_level_time_series(df: pd.DataFrame, output_path: str, site_name: str):
    """
    Plot water level time series.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with Date/Time and Observed columns
    output_path : str
        Path to save the plot
    site_name : str
        Name of the site
    """
    fig, ax = plt.subplots(figsize=(14, 6))

    ax.plot(df['Date/Time'], df['Observed'], linewidth=0.5, alpha=0.8)

    ax.set_xlabel('Date/Time')
    ax.set_ylabel('Water Level (m)')
    ax.set_title(f'Water Level Time Series - {site_name}')

    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_raw_velocity_time_series(df: pd.DataFrame, output_path: str, site_name: str):
    """
    Plot raw velocity time series.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with Date/Time and velocity_raw_m_s columns
    output_path : str
        Path to save the plot
    site_name : str
        Name of the site
    """
    fig, ax = plt.subplots(figsize=(14, 6))

    colors = ['red' if x < 0 else 'blue' for x in df['velocity_raw_m_s']]

    ax.scatter(df['Date/Time'], df['velocity_raw_m_s'], c=colors, s=1, alpha=0.5)

    ax.axhline(y=0, color='black', linestyle='--', linewidth=0.5)
    ax.set_xlabel('Date/Time')
    ax.set_ylabel('Velocity (mm/s)')
    ax.set_title(f'Raw Velocity Time Series - {site_name}')

    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_smoothed_velocity_time_series(df: pd.DataFrame, output_path: str, site_name: str):
    """
    Plot smoothed velocity time series.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with Date/Time and velocity_smooth_m_s columns
    output_path : str
        Path to save the plot
    site_name : str
        Name of the site
    """
    fig, ax = plt.subplots(figsize=(14, 6))

    ax.plot(df['Date/Time'], df['velocity_smooth_m_s'], linewidth=1.5, color='green', alpha=0.8)

    ax.axhline(y=0, color='black', linestyle='--', linewidth=0.5)
    ax.set_xlabel('Date/Time')
    ax.set_ylabel('Velocity (mm/s)')
    ax.set_title(f'Smoothed Velocity Time Series - {site_name}')

    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_velocity_comparison(df: pd.DataFrame, output_path: str, site_name: str):
    """
    Plot raw and smoothed velocity comparison.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with Date/Time, velocity_raw_m_s, and velocity_smooth_m_s columns
    output_path : str
        Path to save the plot
    site_name : str
        Name of the site
    """
    fig, ax = plt.subplots(figsize=(14, 6))

    ax.plot(df['Date/Time'], df['velocity_raw_m_s'], linewidth=0.5, alpha=0.3, color='blue', label='Raw Velocity')
    ax.plot(df['Date/Time'], df['velocity_smooth_m_s'], linewidth=1.5, color='red', label='Smoothed Velocity')

    ax.axhline(y=0, color='black', linestyle='--', linewidth=0.5)
    ax.set_xlabel('Date/Time')
    ax.set_ylabel('Velocity (mm/s)')
    ax.set_title(f'Velocity Comparison - {site_name}')
    ax.legend()

    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_velocity_distribution(df: pd.DataFrame, output_path: str, site_name: str):
    """
    Plot velocity distribution histogram.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with velocity_raw_m_s column
    output_path : str
        Path to save the plot
    site_name : str
        Name of the site
    """
    fig, ax = plt.subplots(figsize=(12, 6))

    velocity_data = df['velocity_raw_m_s'].dropna()

    ax.hist(velocity_data, bins=50, edgecolor='black', alpha=0.7, color='skyblue')

    sns.kdeplot(velocity_data, ax=ax, color='red', linewidth=2, label='KDE')

    mean_val = velocity_data.mean()
    median_val = velocity_data.median()

    ax.axvline(mean_val, color='green', linestyle='--', linewidth=2, label=f'Mean: {mean_val:.2f}')
    ax.axvline(median_val, color='orange', linestyle='--', linewidth=2, label=f'Median: {median_val:.2f}')

    ax.set_xlabel('Velocity (mm/s)')
    ax.set_ylabel('Frequency')
    ax.set_title(f'Velocity Distribution - {site_name}')
    ax.legend()

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_water_level_velocity_scatter(df: pd.DataFrame, output_path: str, site_name: str):
    """
    Plot water level vs velocity scatter plot.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with Observed and velocity_smooth_m_s columns
    output_path : str
        Path to save the plot
    site_name : str
        Name of the site
    """
    fig, ax = plt.subplots(figsize=(12, 8))

    scatter = ax.scatter(df['Observed'], df['velocity_smooth_m_s'],
                        c=pd.to_numeric(df['Date/Time'], errors='coerce'),
                        cmap='viridis', alpha=0.5, s=2)

    ax.set_xlabel('Water Level (m)')
    ax.set_ylabel('Velocity (mm/s)')
    ax.set_title(f'Water Level vs Velocity - {site_name}')

    cbar = plt.colorbar(scatter, ax=ax)
    cbar.set_label('Date/Time')

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_combined_velocity_by_site(site_data: List[dict], output_path: str):
    """
    Plot velocity comparison across all sites.

    Parameters:
    -----------
    site_data : List[dict]
        List of dictionaries with 'name', 'df' keys
    output_path : str
        Path to save the plot
    """
    num_sites = len(site_data)
    fig, axes = plt.subplots(num_sites, 1, figsize=(14, 5 * num_sites))

    if num_sites == 1:
        axes = [axes]

    for idx, site in enumerate(site_data):
        ax = axes[idx]
        df = site['df']
        name = site['name']

        ax.plot(df['Date/Time'], df['velocity_smooth_m_s'], linewidth=1.5, color='blue', alpha=0.8)
        ax.axhline(y=0, color='black', linestyle='--', linewidth=0.5)

        ax.set_xlabel('Date/Time')
        ax.set_ylabel('Velocity (mm/s)')
        ax.set_title(f'Smoothed Velocity - {name}')

        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_combined_water_level_by_site(site_data: List[dict], output_path: str):
    """
    Plot water level comparison across all sites.

    Parameters:
    -----------
    site_data : List[dict]
        List of dictionaries with 'name', 'df' keys
    output_path : str
        Path to save the plot
    """
    num_sites = len(site_data)
    fig, axes = plt.subplots(num_sites, 1, figsize=(14, 5 * num_sites))

    if num_sites == 1:
        axes = [axes]

    all_water_levels = []
    for site in site_data:
        all_water_levels.extend(site['df']['Observed'].dropna().tolist())

    global_min = min(all_water_levels)
    global_max = max(all_water_levels)
    margin = (global_max - global_min) * 0.1

    for idx, site in enumerate(site_data):
        ax = axes[idx]
        df = site['df']
        name = site['name']

        ax.plot(df['Date/Time'], df['Observed'], linewidth=0.5, alpha=0.8, color='blue')

        ax.set_xlabel('Date/Time')
        ax.set_ylabel('Water Level (m)')
        ax.set_title(f'Water Level - {name}')
        ax.set_ylim(global_min - margin, global_max + margin)

        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
