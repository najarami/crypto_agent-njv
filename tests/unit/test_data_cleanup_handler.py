import os
import pytest
from datetime import datetime
from dateutil.relativedelta import relativedelta

from src.utils.data_cleanup_handler import (
    delete_old_csv_files,
    delete_master_csv,
    calculate_start_date,
    cleanup_and_prepare
)


class TestDeleteOldCsvFiles:
    """Tests for delete_old_csv_files function."""

    def test_delete_csv_files(self, temp_dir):
        """Test that CSV files are deleted."""
        # Create some CSV files
        for i in range(3):
            with open(os.path.join(temp_dir, f"test_{i}.csv"), "w") as f:
                f.write("data")

        deleted = delete_old_csv_files(temp_dir)

        assert deleted == 3
        assert len(os.listdir(temp_dir)) == 0

    def test_delete_empty_directory(self, temp_dir):
        """Test deleting from empty directory."""
        deleted = delete_old_csv_files(temp_dir)
        assert deleted == 0

    def test_delete_nonexistent_directory(self):
        """Test deleting from nonexistent directory."""
        deleted = delete_old_csv_files("/nonexistent/path")
        assert deleted == 0

    def test_only_deletes_csv_files(self, temp_dir):
        """Test that only CSV files are deleted."""
        # Create CSV and non-CSV files
        with open(os.path.join(temp_dir, "test.csv"), "w") as f:
            f.write("csv data")
        with open(os.path.join(temp_dir, "test.txt"), "w") as f:
            f.write("txt data")

        deleted = delete_old_csv_files(temp_dir)

        assert deleted == 1
        assert os.path.exists(os.path.join(temp_dir, "test.txt"))


class TestDeleteMasterCsv:
    """Tests for delete_master_csv function."""

    def test_delete_existing_master(self, temp_dir):
        """Test deleting existing master CSV."""
        master_file = os.path.join(temp_dir, "master.csv")
        with open(master_file, "w") as f:
            f.write("data")

        result = delete_master_csv(master_file)

        assert result is True
        assert not os.path.exists(master_file)

    def test_delete_nonexistent_master(self, temp_dir):
        """Test deleting nonexistent master CSV."""
        master_file = os.path.join(temp_dir, "nonexistent.csv")

        result = delete_master_csv(master_file)

        assert result is False


class TestCalculateStartDate:
    """Tests for calculate_start_date function."""

    def test_calculate_12_months_back(self):
        """Test calculating 12 months back."""
        result = calculate_start_date(12)
        expected = (datetime.now() - relativedelta(months=12)).strftime("%Y-%m-%d")
        assert result == expected

    def test_calculate_36_months_back(self):
        """Test calculating 36 months (3 years) back."""
        result = calculate_start_date(36)
        expected = (datetime.now() - relativedelta(months=36)).strftime("%Y-%m-%d")
        assert result == expected

    def test_calculate_0_months(self):
        """Test calculating 0 months returns today."""
        result = calculate_start_date(0)
        expected = datetime.now().strftime("%Y-%m-%d")
        assert result == expected

    def test_calculate_negative_months(self):
        """Test calculating negative months returns today."""
        result = calculate_start_date(-5)
        expected = datetime.now().strftime("%Y-%m-%d")
        assert result == expected

    def test_date_format(self):
        """Test that date is in YYYY-MM-DD format."""
        result = calculate_start_date(6)
        # Verify format with regex pattern
        import re
        assert re.match(r"\d{4}-\d{2}-\d{2}", result)


class TestCleanupAndPrepare:
    """Tests for cleanup_and_prepare function."""

    def test_cleanup_with_files(self, temp_dir):
        """Test full cleanup with existing files."""
        # Create CSV files
        for i in range(3):
            with open(os.path.join(temp_dir, f"test_{i}.csv"), "w") as f:
                f.write("data")

        master_file = os.path.join(temp_dir, "all_instruments_historical.csv")
        with open(master_file, "w") as f:
            f.write("master data")

        files_deleted, master_deleted = cleanup_and_prepare(temp_dir, master_file)

        assert files_deleted == 4  # 3 + master
        assert master_deleted is False  # Already deleted by delete_old_csv_files

    def test_cleanup_creates_directory(self, temp_dir):
        """Test that cleanup creates directory if it doesn't exist."""
        nested_dir = os.path.join(temp_dir, "nested", "deep")

        files_deleted, master_deleted = cleanup_and_prepare(nested_dir)

        assert os.path.exists(nested_dir)
        assert files_deleted == 0
        assert master_deleted is False

    def test_cleanup_empty_directory(self, temp_dir):
        """Test cleanup on empty directory."""
        files_deleted, master_deleted = cleanup_and_prepare(temp_dir)

        assert files_deleted == 0
        assert master_deleted is False
