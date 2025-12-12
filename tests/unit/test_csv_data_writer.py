import os
import csv
import pytest
from datetime import datetime
from src.utils.csv_data_writer import (
    write_historical_data_to_csv,
    append_to_master_csv
)


class TestWriteHistoricalDataToCsv:
    """Tests for write_historical_data_to_csv function."""

    def test_write_creates_file(self, sample_historical_data, temp_dir):
        """Test that CSV file is created."""
        filepath = write_historical_data_to_csv(
            data=sample_historical_data,
            instrument_id="ethereum",
            instrument_name="Ethereum",
            output_dir=temp_dir
        )

        assert os.path.exists(filepath)
        assert filepath.endswith(".csv")

    def test_write_correct_content(self, sample_historical_data, temp_dir):
        """Test that CSV contains correct data."""
        filepath = write_historical_data_to_csv(
            data=sample_historical_data,
            instrument_id="ethereum",
            instrument_name="Ethereum",
            output_dir=temp_dir
        )

        with open(filepath, "r") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        assert len(rows) == 2
        assert rows[0]["instrument_id"] == "ethereum"
        assert rows[0]["instrument_name"] == "Ethereum"
        assert rows[0]["date"] == "2025-12-12"

    def test_write_includes_query_date(self, sample_historical_data, temp_dir):
        """Test that query_date is included in output."""
        filepath = write_historical_data_to_csv(
            data=sample_historical_data,
            instrument_id="ethereum",
            instrument_name="Ethereum",
            output_dir=temp_dir
        )

        with open(filepath, "r") as f:
            reader = csv.DictReader(f)
            row = next(reader)

        assert "query_date" in row
        today = datetime.now().strftime("%Y-%m-%d")
        assert row["query_date"] == today

    def test_write_empty_data(self, temp_dir):
        """Test writing with empty data list."""
        filepath = write_historical_data_to_csv(
            data=[],
            instrument_id="ethereum",
            instrument_name="Ethereum",
            output_dir=temp_dir
        )

        assert filepath.endswith(".csv")

    def test_write_creates_directory(self, sample_historical_data, temp_dir):
        """Test that output directory is created if it doesn't exist."""
        nested_dir = os.path.join(temp_dir, "nested", "deep", "dir")

        filepath = write_historical_data_to_csv(
            data=sample_historical_data,
            instrument_id="ethereum",
            instrument_name="Ethereum",
            output_dir=nested_dir
        )

        assert os.path.exists(filepath)
        assert os.path.exists(nested_dir)

    def test_write_filename_format(self, sample_historical_data, temp_dir):
        """Test that filename follows expected format."""
        filepath = write_historical_data_to_csv(
            data=sample_historical_data,
            instrument_id="ethereum",
            instrument_name="Ethereum",
            output_dir=temp_dir
        )

        filename = os.path.basename(filepath)
        assert filename.startswith("ethereum_historical_")
        assert filename.endswith(".csv")


class TestAppendToMasterCsv:
    """Tests for append_to_master_csv function."""

    def test_append_creates_new_file(self, sample_historical_data, temp_dir):
        """Test that master file is created if it doesn't exist."""
        master_file = os.path.join(temp_dir, "master.csv")

        result = append_to_master_csv(
            data=sample_historical_data,
            instrument_id="ethereum",
            instrument_name="Ethereum",
            master_file=master_file
        )

        assert os.path.exists(master_file)
        assert result == master_file

    def test_append_includes_header_once(self, sample_historical_data, temp_dir):
        """Test that header is only written once."""
        master_file = os.path.join(temp_dir, "master.csv")

        append_to_master_csv(
            data=sample_historical_data,
            instrument_id="ethereum",
            instrument_name="Ethereum",
            master_file=master_file
        )

        append_to_master_csv(
            data=sample_historical_data,
            instrument_id="bitcoin",
            instrument_name="Bitcoin",
            master_file=master_file
        )

        with open(master_file, "r") as f:
            lines = f.readlines()

        header_count = sum(1 for line in lines if line.startswith("query_date,"))
        assert header_count == 1

    def test_append_accumulates_data(self, sample_historical_data, temp_dir):
        """Test that data accumulates across multiple appends."""
        master_file = os.path.join(temp_dir, "master.csv")

        append_to_master_csv(
            data=sample_historical_data,
            instrument_id="ethereum",
            instrument_name="Ethereum",
            master_file=master_file
        )

        append_to_master_csv(
            data=sample_historical_data,
            instrument_id="bitcoin",
            instrument_name="Bitcoin",
            master_file=master_file
        )

        with open(master_file, "r") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        assert len(rows) == 4  # 2 + 2

    def test_append_empty_data(self, temp_dir):
        """Test appending empty data."""
        master_file = os.path.join(temp_dir, "master.csv")

        result = append_to_master_csv(
            data=[],
            instrument_id="ethereum",
            instrument_name="Ethereum",
            master_file=master_file
        )

        assert result == master_file
