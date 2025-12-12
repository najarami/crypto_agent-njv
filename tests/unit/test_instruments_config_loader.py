import os
import pytest
import tempfile
from src.config.instruments_config_loader import (
    load_instruments_from_yaml,
    get_enabled_instruments
)


class TestLoadInstrumentsFromYaml:
    """Tests for load_instruments_from_yaml function."""

    def test_load_valid_config(self, sample_instruments_yaml_content, temp_dir):
        """Test loading a valid instruments config file."""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write(sample_instruments_yaml_content)

        instruments = load_instruments_from_yaml(config_path)

        assert len(instruments) == 3
        assert instruments[0].id == "ethereum"
        assert instruments[0].name == "Ethereum"
        assert instruments[0].symbol == "ETH"
        assert instruments[0].enabled is True

    def test_load_config_file_not_found(self):
        """Test that FileNotFoundError is raised for missing file."""
        with pytest.raises(FileNotFoundError):
            load_instruments_from_yaml("/nonexistent/path/instruments.yaml")

    def test_load_config_disabled_instruments(self, sample_instruments_yaml_content, temp_dir):
        """Test that disabled instruments are loaded correctly."""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write(sample_instruments_yaml_content)

        instruments = load_instruments_from_yaml(config_path)

        bitcoin = next(i for i in instruments if i.id == "bitcoin")
        assert bitcoin.enabled is False

    def test_load_empty_instruments_list(self, temp_dir):
        """Test loading config with empty instruments list."""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write("instruments: []")

        instruments = load_instruments_from_yaml(config_path)
        assert len(instruments) == 0

    def test_load_config_missing_enabled_field(self, temp_dir):
        """Test that missing enabled field defaults to True."""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write("""
instruments:
  - id: test
    name: Test
    symbol: TST
""")

        instruments = load_instruments_from_yaml(config_path)
        assert instruments[0].enabled is True


class TestGetEnabledInstruments:
    """Tests for get_enabled_instruments function."""

    def test_get_enabled_instruments_filters_disabled(
        self, sample_instruments_yaml_content, temp_dir
    ):
        """Test that disabled instruments are filtered out."""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write(sample_instruments_yaml_content)

        enabled = get_enabled_instruments(config_path)

        assert len(enabled) == 2
        assert all(i.enabled for i in enabled)
        assert not any(i.id == "bitcoin" for i in enabled)

    def test_get_enabled_instruments_returns_correct_ones(
        self, sample_instruments_yaml_content, temp_dir
    ):
        """Test that correct enabled instruments are returned."""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write(sample_instruments_yaml_content)

        enabled = get_enabled_instruments(config_path)

        ids = [i.id for i in enabled]
        assert "ethereum" in ids
        assert "solana" in ids
        assert "bitcoin" not in ids

    def test_get_enabled_instruments_all_disabled(self, temp_dir):
        """Test with all instruments disabled."""
        config_path = os.path.join(temp_dir, "instruments.yaml")
        with open(config_path, "w") as f:
            f.write("""
instruments:
  - id: test1
    name: Test1
    symbol: T1
    enabled: false
  - id: test2
    name: Test2
    symbol: T2
    enabled: false
""")

        enabled = get_enabled_instruments(config_path)
        assert len(enabled) == 0
