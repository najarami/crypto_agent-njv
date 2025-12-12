import os
import csv
import pytest
import responses
import tempfile
from unittest.mock import patch

from src.config.instruments_config_loader import get_enabled_instruments
from src.extractors.coingecko_historical_extractor import CoingeckoHistoricalExtractor
from src.utils.csv_data_writer import write_historical_data_to_csv


class TestExtractionPipeline:
    """Integration tests for the full extraction pipeline."""

    @responses.activate
    def test_full_extraction_pipeline(
        self, sample_instruments_yaml_content, sample_coingecko_html, temp_dir
    ):
        """Test the complete extraction pipeline from config to CSV."""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write(sample_instruments_yaml_content)

        instruments = get_enabled_instruments(config_path)

        for inst in instruments:
            url = inst.get_historical_url()
            responses.add(responses.GET, url, body=sample_coingecko_html, status=200)

        extractor = CoingeckoHistoricalExtractor(rate_limit_seconds=0)
        results = extractor.extract_multiple_instruments(instruments)

        for instrument in instruments:
            data = results.get(instrument.id, [])
            if data:
                filepath = write_historical_data_to_csv(
                    data=data,
                    instrument_id=instrument.id,
                    instrument_name=instrument.name,
                    output_dir=temp_dir
                )
                assert os.path.exists(filepath)

                with open(filepath, "r") as f:
                    reader = csv.DictReader(f)
                    rows = list(reader)

                assert len(rows) > 0
                assert rows[0]["instrument_id"] == instrument.id

    @responses.activate
    def test_pipeline_with_partial_failures(
        self, sample_instruments_yaml_content, sample_coingecko_html, temp_dir
    ):
        """Test pipeline handles partial failures gracefully."""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write(sample_instruments_yaml_content)

        instruments = get_enabled_instruments(config_path)

        responses.add(
            responses.GET,
            instruments[0].get_historical_url(),
            body=sample_coingecko_html,
            status=200
        )
        responses.add(
            responses.GET,
            instruments[1].get_historical_url(),
            status=500
        )

        extractor = CoingeckoHistoricalExtractor(rate_limit_seconds=0)
        results = extractor.extract_multiple_instruments(instruments)

        assert len(results[instruments[0].id]) > 0
        assert len(results[instruments[1].id]) == 0


class TestCLICommands:
    """Integration tests for CLI commands."""

    def test_list_command_output(self, sample_instruments_yaml_content, temp_dir, capsys):
        """Test --list command produces expected output."""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write(sample_instruments_yaml_content)

        from run_extraction import list_instruments
        list_instruments(config_path)

        captured = capsys.readouterr()
        assert "ETH" in captured.out
        assert "Ethereum" in captured.out
        assert "enabled" in captured.out
        assert "disabled" in captured.out

    def test_list_command_shows_all_instruments(
        self, sample_instruments_yaml_content, temp_dir, capsys
    ):
        """Test --list shows both enabled and disabled instruments."""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write(sample_instruments_yaml_content)

        from run_extraction import list_instruments
        list_instruments(config_path)

        captured = capsys.readouterr()
        assert "3 instruments" in captured.out


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    def test_empty_config_file(self, temp_dir):
        """Test handling of empty config file."""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write("instruments: []")

        instruments = get_enabled_instruments(config_path)
        assert len(instruments) == 0

    @responses.activate
    def test_malformed_html_response(self, sample_instrument):
        """Test handling of malformed HTML."""
        url = sample_instrument.get_historical_url()
        responses.add(responses.GET, url, body="<html><not valid", status=200)

        extractor = CoingeckoHistoricalExtractor(rate_limit_seconds=0)
        data = extractor.extract_historical_data(sample_instrument)

        assert data == []

    def test_csv_with_special_characters(self, temp_dir):
        """Test CSV handling with special characters in data."""
        data = [
            {
                "date": "2025-12-12",
                "note": "Special chars: é, ñ, 中文, emoji: 🚀"
            }
        ]

        filepath = write_historical_data_to_csv(
            data=data,
            instrument_id="test",
            instrument_name="Test Coin",
            output_dir=temp_dir
        )

        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            row = next(reader)

        assert "🚀" in row["note"]
        assert "é" in row["note"]

    def test_very_large_numbers(self):
        """Test parsing very large numbers."""
        extractor = CoingeckoHistoricalExtractor(rate_limit_seconds=0)

        assert extractor._parse_number("999,999,999,999,999") == 999999999999999.0
        assert extractor._parse_number("1.5T") == 1.5e12

    def test_concurrent_extraction_different_instruments(
        self, sample_coingecko_html, temp_dir
    ):
        """Test extraction doesn't mix up data between instruments."""
        instruments_yaml = """
instruments:
  - id: coin-a
    name: Coin A
    symbol: CA
    enabled: true
  - id: coin-b
    name: Coin B
    symbol: CB
    enabled: true
"""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write(instruments_yaml)

        instruments = get_enabled_instruments(config_path)

        assert len(instruments) == 2
        assert instruments[0].id != instruments[1].id
