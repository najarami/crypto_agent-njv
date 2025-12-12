import pytest
from src.models.instrument_model import Instrument, HistoricalDataPoint


class TestInstrument:
    """Tests for the Instrument dataclass."""

    def test_instrument_initialization(self, sample_instrument):
        """Test basic instrument initialization."""
        assert sample_instrument.id == "ethereum"
        assert sample_instrument.name == "Ethereum"
        assert sample_instrument.symbol == "ETH"
        assert sample_instrument.enabled is True

    def test_instrument_default_enabled(self):
        """Test that enabled defaults to True."""
        instrument = Instrument(id="test", name="Test", symbol="TST")
        assert instrument.enabled is True

    def test_instrument_disabled(self, disabled_instrument):
        """Test disabled instrument."""
        assert disabled_instrument.enabled is False

    def test_get_historical_url(self, sample_instrument):
        """Test historical URL generation."""
        url = sample_instrument.get_historical_url()
        assert url == "https://www.coingecko.com/en/coins/ethereum/historical_data"

    def test_get_historical_url_different_id(self):
        """Test historical URL with different instrument ID."""
        instrument = Instrument(id="bitcoin", name="Bitcoin", symbol="BTC")
        url = instrument.get_historical_url()
        assert url == "https://www.coingecko.com/en/coins/bitcoin/historical_data"

    def test_get_api_url(self, sample_instrument):
        """Test API URL generation."""
        url = sample_instrument.get_api_url()
        assert url == "https://api.coingecko.com/api/v3/coins/ethereum/market_chart"

    def test_get_api_url_different_id(self):
        """Test API URL with different instrument ID."""
        instrument = Instrument(id="solana", name="Solana", symbol="SOL")
        url = instrument.get_api_url()
        assert url == "https://api.coingecko.com/api/v3/coins/solana/market_chart"


class TestHistoricalDataPoint:
    """Tests for the HistoricalDataPoint dataclass."""

    def test_historical_data_point_initialization(self):
        """Test basic initialization with all fields."""
        data_point = HistoricalDataPoint(
            date="2025-12-12",
            price=3236.10,
            market_cap=390987823734.0,
            volume=29805046871.0
        )
        assert data_point.date == "2025-12-12"
        assert data_point.price == 3236.10
        assert data_point.market_cap == 390987823734.0
        assert data_point.volume == 29805046871.0

    def test_historical_data_point_optional_fields(self):
        """Test initialization with only required fields."""
        data_point = HistoricalDataPoint(date="2025-12-12")
        assert data_point.date == "2025-12-12"
        assert data_point.price is None
        assert data_point.market_cap is None
        assert data_point.volume is None

    def test_historical_data_point_partial_fields(self):
        """Test initialization with some optional fields."""
        data_point = HistoricalDataPoint(
            date="2025-12-12",
            price=3236.10
        )
        assert data_point.date == "2025-12-12"
        assert data_point.price == 3236.10
        assert data_point.market_cap is None
