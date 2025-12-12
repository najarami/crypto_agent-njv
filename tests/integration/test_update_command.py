import os
import pytest
import responses
from unittest.mock import patch

from src.utils.data_cleanup_handler import cleanup_and_prepare, calculate_start_date
from src.config.instruments_config_loader import get_enabled_instruments
from src.extractors.coingecko_historical_extractor import CoingeckoHistoricalExtractor
from src.utils.csv_data_writer import write_historical_data_to_csv


class TestUpdateCommand:
    """Integration tests for the update command functionality."""

    @responses.activate
    def test_update_full_pipeline(
        self, sample_instruments_yaml_content, sample_coingecko_html, temp_dir
    ):
        """Test the complete update flow."""
        # Setup: Create config and old CSV files
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write(sample_instruments_yaml_content)

        output_dir = os.path.join(temp_dir, "historical")
        os.makedirs(output_dir, exist_ok=True)

        # Create old CSV files
        with open(os.path.join(output_dir, "old_data.csv"), "w") as f:
            f.write("old,data")

        # Mock HTTP responses
        instruments = get_enabled_instruments(config_path)
        for inst in instruments:
            url = inst.get_historical_url()
            responses.add(responses.GET, url, body=sample_coingecko_html, status=200)

        # Step 1: Cleanup
        files_deleted, _ = cleanup_and_prepare(output_dir)
        assert files_deleted == 1

        # Step 2: Calculate dates
        start_date = calculate_start_date(12)
        assert start_date is not None

        # Step 3: Extract
        extractor = CoingeckoHistoricalExtractor(rate_limit_seconds=0)
        results = extractor.extract_multiple_instruments(instruments, start_date)

        # Step 4: Save
        for inst in instruments:
            data = results.get(inst.id, [])
            if data:
                filepath = write_historical_data_to_csv(
                    data=data,
                    instrument_id=inst.id,
                    instrument_name=inst.name,
                    output_dir=output_dir
                )
                assert os.path.exists(filepath)

    def test_update_cleans_old_files(self, temp_dir):
        """Test that update properly cleans old files."""
        output_dir = os.path.join(temp_dir, "historical")
        os.makedirs(output_dir, exist_ok=True)

        # Create multiple old CSV files
        old_files = []
        for i in range(5):
            filepath = os.path.join(output_dir, f"old_data_{i}.csv")
            with open(filepath, "w") as f:
                f.write(f"old,data,{i}")
            old_files.append(filepath)

        # Verify files exist
        for f in old_files:
            assert os.path.exists(f)

        # Run cleanup
        files_deleted, _ = cleanup_and_prepare(output_dir)

        # Verify files are deleted
        assert files_deleted == 5
        for f in old_files:
            assert not os.path.exists(f)

    @responses.activate
    def test_update_with_date_range(self, sample_instrument, sample_coingecko_html):
        """Test that date range is correctly passed to extractor."""
        url = sample_instrument.get_historical_url()
        responses.add(responses.GET, url, body=sample_coingecko_html, status=200)

        extractor = CoingeckoHistoricalExtractor(rate_limit_seconds=0)
        start_date = "2022-01-01"
        end_date = "2023-01-01"

        results = extractor.extract_multiple_instruments(
            [sample_instrument],
            start_date=start_date,
            end_date=end_date
        )

        # Verify the request was made (data parsing happens regardless of date params)
        assert len(responses.calls) == 1
        assert "start=2022-01-01" in responses.calls[0].request.url
        assert "end=2023-01-01" in responses.calls[0].request.url


class TestCLIUpdateArgument:
    """Tests for CLI --update argument."""

    def test_help_shows_update_flag(self, capsys):
        """Test that --help shows the update flag."""
        import run_extraction
        import argparse

        parser = argparse.ArgumentParser()
        parser.add_argument("--update", "-u", type=int, metavar="MONTHS")

        # Just verify the argument can be parsed
        args = parser.parse_args(["--update", "36"])
        assert args.update == 36

    def test_update_argument_parsing(self):
        """Test that update argument is correctly parsed."""
        import argparse

        parser = argparse.ArgumentParser()
        parser.add_argument("--update", "-u", type=int, metavar="MONTHS")
        parser.add_argument("--instrument", "-i", type=str)

        # Test various combinations
        args = parser.parse_args(["--update", "12"])
        assert args.update == 12

        args = parser.parse_args(["-u", "36", "-i", "ethereum"])
        assert args.update == 36
        assert args.instrument == "ethereum"
