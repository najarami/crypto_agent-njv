#!/usr/bin/env python3
"""
CoinGecko Historical Data Extraction Script

Extracts historical price data for configured cryptocurrency instruments
and saves them to CSV files.

Usage:
    python run_extraction.py                    # Extract all enabled instruments
    python run_extraction.py --instrument eth   # Extract specific instrument
    python run_extraction.py --list             # List configured instruments
    python run_extraction.py --update 36        # Update all data for last 36 months
"""

import argparse
from datetime import datetime

from src.config.instruments_config_loader import get_enabled_instruments, load_instruments_from_yaml
from src.extractors.coingecko_historical_extractor import CoingeckoHistoricalExtractor
from src.utils.csv_data_writer import write_historical_data_to_csv, append_to_master_csv
from src.utils.data_cleanup_handler import cleanup_and_prepare, calculate_start_date


def list_instruments(config_path: str = "config/instruments.yaml") -> None:
    """Lists all configured instruments."""
    instruments = load_instruments_from_yaml(config_path)

    print("\nConfigured Instruments:")
    print("-" * 50)
    for inst in instruments:
        status = "enabled" if inst.enabled else "disabled"
        print(f"  {inst.symbol:6} | {inst.name:15} | {inst.id:15} | {status}")
    print("-" * 50)
    print(f"Total: {len(instruments)} instruments")


def run_extraction(
    instrument_filter: str = None,
    config_path: str = "config/instruments.yaml",
    output_dir: str = "data/historical",
    start_date: str = None,
    end_date: str = None
) -> None:
    """
    Runs the data extraction process.

    Args:
        instrument_filter: Optional instrument ID to extract only that one.
        config_path: Path to instruments configuration file.
        output_dir: Directory to save CSV output files.
        start_date: Optional start date (YYYY-MM-DD format).
        end_date: Optional end date (YYYY-MM-DD format).
    """
    print(f"\n{'='*60}")
    print(f"CoinGecko Historical Data Extraction")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    if start_date:
        print(f"Date range: {start_date} to {end_date or 'today'}")
    print(f"{'='*60}\n")

    instruments = get_enabled_instruments(config_path)

    if instrument_filter:
        instruments = [i for i in instruments if i.id == instrument_filter or i.symbol.lower() == instrument_filter.lower()]
        if not instruments:
            print(f"No instrument found matching: {instrument_filter}")
            return

    print(f"Instruments to extract: {len(instruments)}")
    for inst in instruments:
        print(f"  - {inst.name} ({inst.symbol})")
    print()

    extractor = CoingeckoHistoricalExtractor(rate_limit_seconds=2.0)
    results = extractor.extract_multiple_instruments(instruments, start_date, end_date)

    print(f"\n{'='*60}")
    print("Saving data to CSV files...")
    print(f"{'='*60}\n")

    for instrument in instruments:
        data = results.get(instrument.id, [])
        if data:
            filepath = write_historical_data_to_csv(
                data=data,
                instrument_id=instrument.id,
                instrument_name=instrument.name,
                output_dir=output_dir
            )
            print(f"Saved: {filepath} ({len(data)} rows)")

            append_to_master_csv(
                data=data,
                instrument_id=instrument.id,
                instrument_name=instrument.name
            )
        else:
            print(f"No data to save for {instrument.name}")

    print(f"\n{'='*60}")
    print(f"Extraction completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")


def run_update(
    months: int,
    instrument_filter: str = None,
    config_path: str = "config/instruments.yaml",
    output_dir: str = "data/historical"
) -> None:
    """
    Updates all data by deleting old CSVs and extracting fresh data.

    Args:
        months: Number of months of historical data to fetch.
        instrument_filter: Optional instrument ID to update only that one.
        config_path: Path to instruments configuration file.
        output_dir: Directory to save CSV output files.
    """
    print(f"\n{'='*60}")
    print(f"CoinGecko Data Update - {months} months of history")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    # Step 1: Cleanup old files
    print("Cleaning up old data files...")
    files_deleted, master_deleted = cleanup_and_prepare(output_dir)
    print(f"  Deleted {files_deleted} CSV files")
    if master_deleted:
        print("  Deleted master CSV file")
    print()

    # Step 2: Calculate date range
    start_date = calculate_start_date(months)
    end_date = datetime.now().strftime("%Y-%m-%d")
    print(f"Fetching data from {start_date} to {end_date}")
    print()

    # Step 3: Run extraction with date range
    run_extraction(
        instrument_filter=instrument_filter,
        config_path=config_path,
        output_dir=output_dir,
        start_date=start_date,
        end_date=end_date
    )


def main():
    parser = argparse.ArgumentParser(
        description="Extract historical cryptocurrency data from CoinGecko"
    )
    parser.add_argument(
        "--instrument", "-i",
        type=str,
        help="Extract data for a specific instrument (ID or symbol)"
    )
    parser.add_argument(
        "--config", "-c",
        type=str,
        default="config/instruments.yaml",
        help="Path to instruments configuration file"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="data/historical",
        help="Output directory for CSV files"
    )
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List all configured instruments"
    )
    parser.add_argument(
        "--update", "-u",
        type=int,
        metavar="MONTHS",
        help="Update all data: delete old CSVs and fetch N months of history"
    )

    args = parser.parse_args()

    if args.list:
        list_instruments(args.config)
    elif args.update is not None:
        run_update(
            months=args.update,
            instrument_filter=args.instrument,
            config_path=args.config,
            output_dir=args.output
        )
    else:
        run_extraction(
            instrument_filter=args.instrument,
            config_path=args.config,
            output_dir=args.output
        )


if __name__ == "__main__":
    main()
