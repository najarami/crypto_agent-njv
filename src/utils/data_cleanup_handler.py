import os
import glob
from pathlib import Path
from datetime import datetime
from dateutil.relativedelta import relativedelta
from typing import Tuple


def delete_old_csv_files(output_dir: str = "data/historical") -> int:
    """
    Deletes all CSV files in the specified output directory.

    Args:
        output_dir: Directory containing CSV files to delete.

    Returns:
        Number of files deleted.
    """
    if not os.path.exists(output_dir):
        return 0

    csv_pattern = os.path.join(output_dir, "*.csv")
    csv_files = glob.glob(csv_pattern)

    deleted_count = 0
    for csv_file in csv_files:
        try:
            os.remove(csv_file)
            deleted_count += 1
        except OSError as e:
            print(f"Error deleting {csv_file}: {e}")

    return deleted_count


def delete_master_csv(master_file: str = "data/historical/all_instruments_historical.csv") -> bool:
    """
    Deletes the master CSV file if it exists.

    Args:
        master_file: Path to the master CSV file.

    Returns:
        True if file was deleted, False otherwise.
    """
    if os.path.exists(master_file):
        try:
            os.remove(master_file)
            return True
        except OSError as e:
            print(f"Error deleting master CSV {master_file}: {e}")
            return False
    return False


def calculate_start_date(months_back: int) -> str:
    """
    Calculates the start date by subtracting months from today.

    Args:
        months_back: Number of months to go back from today.

    Returns:
        Date string in YYYY-MM-DD format.
    """
    if months_back <= 0:
        return datetime.now().strftime("%Y-%m-%d")

    start_date = datetime.now() - relativedelta(months=months_back)
    return start_date.strftime("%Y-%m-%d")


def cleanup_and_prepare(
    output_dir: str = "data/historical",
    master_file: str = "data/historical/all_instruments_historical.csv"
) -> Tuple[int, bool]:
    """
    Performs full cleanup of old data files.

    Args:
        output_dir: Directory containing CSV files.
        master_file: Path to the master CSV file.

    Returns:
        Tuple of (files_deleted, master_deleted).
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    files_deleted = delete_old_csv_files(output_dir)
    master_deleted = delete_master_csv(master_file)

    return files_deleted, master_deleted
