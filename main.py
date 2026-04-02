import sys
from pathlib import Path
import time

from src.data_processor import load_excel_data, process_site_data
from src.velocity_calc import calculate_raw_velocity, calculate_smoothed_velocity, format_velocity_output, get_velocity_statistics
from src.visualization import (
    plot_water_level_time_series,
    plot_raw_velocity_time_series,
    plot_smoothed_velocity_time_series,
    plot_velocity_comparison,
    plot_velocity_distribution,
    plot_water_level_velocity_scatter,
    plot_combined_velocity_by_site,
    plot_combined_water_level_by_site
)


def process_file(filepath: str, output_dir: str, plots_dir: str) -> dict:
    """
    Process a single Excel file and generate outputs.

    Parameters:
    -----------
    filepath : str
        Path to the Excel file
    output_dir : str
        Directory to save CSV output
    plots_dir : str
        Directory to save plots

    Returns:
    --------
    dict
        Summary statistics and metadata
    """
    filename = Path(filepath).stem

    print(f"\n{'='*60}")
    print(f"Processing: {filename}")
    print(f"{'='*60}")

    start_time = time.time()

    df, metadata = load_excel_data(filepath)
    print(f"Loaded {len(df)} data points")

    site_name = df['Site Name'].iloc[0] if 'Site Name' in df.columns else 'Unknown'
    print(f"Site: {site_name}")

    df = process_site_data(df, site_name)

    df = calculate_raw_velocity(df)
    print("Calculated raw velocity")

    df = calculate_smoothed_velocity(df)
    print("Calculated smoothed velocity")

    df = format_velocity_output(df)
    print("Formatted output columns")

    stats = get_velocity_statistics(df)

    file_key = filename.lower().replace(' ', '_').replace('-', '_')
    output_csv = Path(output_dir) / f"{file_key}_velocity.csv"
    df.to_csv(output_csv, index=False, float_format='%.5f')
    print(f"Saved output to: {output_csv}")

    plot_subdir = Path(plots_dir) / file_key
    plot_subdir.mkdir(parents=True, exist_ok=True)

    print("\nGenerating plots...")

    plot_water_level_time_series(
        df, str(plot_subdir / "water_level_time_series.png"), site_name
    )
    print(f"  - Water level time series")

    plot_raw_velocity_time_series(
        df, str(plot_subdir / "velocity_raw_time_series.png"), site_name
    )
    print(f"  - Raw velocity time series")

    plot_smoothed_velocity_time_series(
        df, str(plot_subdir / "velocity_smooth_time_series.png"), site_name
    )
    print(f"  - Smoothed velocity time series")

    plot_velocity_comparison(
        df, str(plot_subdir / "velocity_comparison.png"), site_name
    )
    print(f"  - Velocity comparison")

    plot_velocity_distribution(
        df, str(plot_subdir / "velocity_distribution.png"), site_name
    )
    print(f"  - Velocity distribution")

    plot_water_level_velocity_scatter(
        df, str(plot_subdir / "water_level_velocity_scatter.png"), site_name
    )
    print(f"  - Water level vs velocity scatter")

    processing_time = time.time() - start_time

    summary = {
        'filename': filename,
        'site_name': site_name,
        'data_points': len(df),
        'date_range': metadata['date_range'],
        'water_level_range': metadata['observed_range'],
        'velocity_stats': stats,
        'output_csv': str(output_csv),
        'plots_dir': str(plot_subdir),
        'processing_time': processing_time,
        'dataframe': df
    }

    return summary


def print_summary(summaries: list):
    """
    Print summary statistics for all processed files.

    Parameters:
    -----------
    summaries : list
        List of summary dictionaries
    """
    print("\n" + "="*80)
    print("SUMMARY STATISTICS")
    print("="*80)

    total_time = 0
    total_points = 0

    for i, summary in enumerate(summaries, 1):
        print(f"\n{i}. {summary['site_name']} ({summary['filename']})")
        print(f"   Data points: {summary['data_points']:,}")
        print(f"   Date range: {summary['date_range'][0]} to {summary['date_range'][1]}")
        print(f"   Water level range: {summary['water_level_range'][0]:.3f} to {summary['water_level_range'][1]:.3f} m")
        print(f"   Raw velocity (mm/s):")
        print(f"     Min: {summary['velocity_stats']['raw']['min']:.5f}")
        print(f"     Max: {summary['velocity_stats']['raw']['max']:.5f}")
        print(f"     Mean: {summary['velocity_stats']['raw']['mean']:.5f}")
        print(f"     Std:  {summary['velocity_stats']['raw']['std']:.5f}")
        print(f"   Smoothed velocity (mm/s):")
        print(f"     Min: {summary['velocity_stats']['smooth']['min']:.5f}")
        print(f"     Max: {summary['velocity_stats']['smooth']['max']:.5f}")
        print(f"     Mean: {summary['velocity_stats']['smooth']['mean']:.5f}")
        print(f"     Std:  {summary['velocity_stats']['smooth']['std']:.5f}")
        print(f"   Processing time: {summary['processing_time']:.2f} seconds")

        total_time += summary['processing_time']
        total_points += summary['data_points']

    print(f"\n{'='*80}")
    print(f"TOTAL")
    print(f"{'='*80}")
    print(f"Files processed: {len(summaries)}")
    print(f"Total data points: {total_points:,}")
    print(f"Total processing time: {total_time:.2f} seconds")


def generate_combined_plots(summaries: list, output_dir: str):
    """
    Generate combined comparison plots across all sites.

    Parameters:
    -----------
    summaries : list
        List of summary dictionaries
    output_dir : str
        Directory to save combined plots
    """
    print(f"\nGenerating combined plots...")

    site_data = []
    for summary in summaries:
        df = summary['dataframe']
        site_data.append({'name': summary['site_name'], 'df': df})

    plot_combined_velocity_by_site(
        site_data,
        str(Path(output_dir) / "velocity_by_site.png")
    )
    print(f"  - Combined velocity by site")

    plot_combined_water_level_by_site(
        site_data,
        str(Path(output_dir) / "water_level_by_site.png")
    )
    print(f"  - Combined water level by site")


def main():
    """
    Main execution function.
    """
    print("Tidal Velocity Calculation and Visualization")
    print("="*60)

    output_dir = "output"
    plots_dir = "plots"
    combined_plots_dir = Path(plots_dir) / "combined"
    combined_plots_dir.mkdir(parents=True, exist_ok=True)

    data_dir = Path("data")
    data_files = sorted([
        str(f) for f in data_dir.glob("*.xlsx")
        if not f.name.startswith("~$")  # Exclude temporary Excel files
    ])
    print(f"Found {len(data_files)} Excel files to process")

    summaries = []

    for filepath in data_files:
        if not Path(filepath).exists():
            print(f"Warning: File not found: {filepath}")
            continue

        try:
            summary = process_file(filepath, output_dir, plots_dir)
            summaries.append(summary)
        except Exception as e:
            print(f"Error processing {filepath}: {e}")
            import traceback
            traceback.print_exc()

    if summaries:
        generate_combined_plots(summaries, str(combined_plots_dir))
        print_summary(summaries)
    else:
        print("\nNo files were processed successfully.")

    print("\n" + "="*60)
    print("Processing complete!")
    print("="*60)


if __name__ == "__main__":
    main()
