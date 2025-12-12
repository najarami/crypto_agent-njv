import csv
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any


def write_historical_data_to_csv(
    data: List[Dict[str, Any]],
    instrument_id: str,
    instrument_name: str,
    output_dir: str = "data/historical"
) -> str:
    """
    Writes historical data to a CSV file.

    Args:
        data: List of dictionaries with historical data points.
        instrument_id: CoinGecko instrument ID.
        instrument_name: Display name of the instrument.
        output_dir: Directory to save CSV files.

    Returns:
        Path to the created CSV file.
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    query_date = datetime.now().strftime("%Y-%m-%d")
    query_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{instrument_id}_historical_{query_timestamp}.csv"
    filepath = Path(output_dir) / filename

    if not data:
        return str(filepath)

    fieldnames = ["query_date", "instrument_id", "instrument_name"] + list(data[0].keys())

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for row in data:
            row_with_meta = {
                "query_date": query_date,
                "instrument_id": instrument_id,
                "instrument_name": instrument_name,
                **row
            }
            writer.writerow(row_with_meta)

    return str(filepath)


def append_to_master_csv(
    data: List[Dict[str, Any]],
    instrument_id: str,
    instrument_name: str,
    master_file: str = "data/historical/all_instruments_historical.csv"
) -> str:
    """
    Appends historical data to a master CSV file containing all instruments.

    Args:
        data: List of dictionaries with historical data points.
        instrument_id: CoinGecko instrument ID.
        instrument_name: Display name of the instrument.
        master_file: Path to the master CSV file.

    Returns:
        Path to the master CSV file.
    """
    Path(master_file).parent.mkdir(parents=True, exist_ok=True)

    query_date = datetime.now().strftime("%Y-%m-%d")
    file_exists = Path(master_file).exists()

    if not data:
        return master_file

    fieldnames = ["query_date", "instrument_id", "instrument_name"] + list(data[0].keys())

    with open(master_file, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        for row in data:
            row_with_meta = {
                "query_date": query_date,
                "instrument_id": instrument_id,
                "instrument_name": instrument_name,
                **row
            }
            writer.writerow(row_with_meta)

    return master_file
