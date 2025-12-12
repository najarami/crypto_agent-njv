import pytest
import responses
from requests.exceptions import ConnectionError as RequestsConnectionError
from src.extractors.coingecko_historical_extractor import CoingeckoHistoricalExtractor
from src.models.instrument_model import Instrument


class TestCoingeckoHistoricalExtractor:
    """Tests for CoingeckoHistoricalExtractor class."""

    @pytest.fixture
    def extractor(self):
        """Returns a configured extractor instance."""
        return CoingeckoHistoricalExtractor(rate_limit_seconds=0)

    def test_extractor_initialization(self, extractor):
        """Test extractor initializes correctly."""
        assert extractor.rate_limit_seconds == 0
        assert extractor.session is not None

    def test_clean_text(self, extractor):
        """Test _clean_text removes extra whitespace."""
        assert extractor._clean_text("  hello  world  ") == "hello world"
        assert extractor._clean_text("\n\t test \n") == "test"
        assert extractor._clean_text("normal") == "normal"

    def test_parse_number_simple(self, extractor):
        """Test _parse_number with simple numbers."""
        assert extractor._parse_number("123.45") == 123.45
        assert extractor._parse_number("1000") == 1000.0

    def test_parse_number_with_currency(self, extractor):
        """Test _parse_number with currency symbols."""
        assert extractor._parse_number("$1,234.56") == 1234.56
        assert extractor._parse_number("$100") == 100.0

    def test_parse_number_with_commas(self, extractor):
        """Test _parse_number with thousands separators."""
        assert extractor._parse_number("1,234,567") == 1234567.0
        assert extractor._parse_number("$1,234,567.89") == 1234567.89

    def test_parse_number_with_suffix_b(self, extractor):
        """Test _parse_number with B (billion) suffix."""
        assert extractor._parse_number("1.5B") == 1.5e9
        assert extractor._parse_number("$401.6B") == 401.6e9

    def test_parse_number_with_suffix_m(self, extractor):
        """Test _parse_number with M (million) suffix."""
        assert extractor._parse_number("2.5M") == 2.5e6
        assert extractor._parse_number("$100M") == 100e6

    def test_parse_number_with_suffix_k(self, extractor):
        """Test _parse_number with K (thousand) suffix."""
        assert extractor._parse_number("1.5K") == 1500.0
        assert extractor._parse_number("$50K") == 50000.0

    def test_parse_number_with_suffix_t(self, extractor):
        """Test _parse_number with T (trillion) suffix."""
        assert extractor._parse_number("1.2T") == 1.2e12

    def test_parse_number_na(self, extractor):
        """Test _parse_number with N/A values."""
        assert extractor._parse_number("N/A") is None
        assert extractor._parse_number("-") is None
        assert extractor._parse_number("") is None

    def test_parse_number_invalid(self, extractor):
        """Test _parse_number with invalid values."""
        assert extractor._parse_number("invalid") is None
        assert extractor._parse_number("abc123") is None

    def test_parse_historical_page(self, extractor, sample_coingecko_html):
        """Test _parse_historical_page extracts data correctly."""
        data = extractor._parse_historical_page(sample_coingecko_html)

        assert len(data) == 3
        assert data[0]["date"] == "2025-12-12"
        assert data[0]["market_cap"] == 390987823734.0
        assert data[0]["volume"] == 29805046871.0

    def test_parse_historical_page_handles_billions(self, extractor, sample_coingecko_html):
        """Test that B suffix is parsed correctly."""
        data = extractor._parse_historical_page(sample_coingecko_html)

        assert data[1]["market_cap"] == 401.6e9
        assert data[1]["volume"] == 31.4e9

    def test_parse_historical_page_handles_na(self, extractor, sample_coingecko_html):
        """Test that N/A values are handled."""
        data = extractor._parse_historical_page(sample_coingecko_html)

        assert data[2]["market_cap"] is None
        assert data[2]["volume"] is None

    def test_parse_historical_page_no_table(self, extractor):
        """Test parsing HTML without table."""
        html = "<html><body><p>No data</p></body></html>"
        data = extractor._parse_historical_page(html)
        assert data == []

    @responses.activate
    def test_extract_historical_data_success(self, extractor, sample_instrument, sample_coingecko_html):
        """Test successful data extraction."""
        url = sample_instrument.get_historical_url()
        responses.add(responses.GET, url, body=sample_coingecko_html, status=200)

        data = extractor.extract_historical_data(sample_instrument)

        assert len(data) == 3
        assert data[0]["date"] == "2025-12-12"

    @responses.activate
    def test_extract_historical_data_http_error(self, extractor, sample_instrument):
        """Test handling of HTTP errors."""
        url = sample_instrument.get_historical_url()
        responses.add(responses.GET, url, status=404)

        data = extractor.extract_historical_data(sample_instrument)

        assert data == []

    @responses.activate
    def test_extract_historical_data_timeout(self, extractor, sample_instrument):
        """Test handling of timeouts."""
        url = sample_instrument.get_historical_url()
        responses.add(
            responses.GET, url,
            body=RequestsConnectionError("Connection timeout")
        )

        data = extractor.extract_historical_data(sample_instrument)

        assert data == []

    @responses.activate
    def test_extract_multiple_instruments(self, extractor, sample_coingecko_html):
        """Test extracting data for multiple instruments."""
        instruments = [
            Instrument(id="ethereum", name="Ethereum", symbol="ETH", enabled=True),
            Instrument(id="bitcoin", name="Bitcoin", symbol="BTC", enabled=True),
        ]

        for inst in instruments:
            url = inst.get_historical_url()
            responses.add(responses.GET, url, body=sample_coingecko_html, status=200)

        results = extractor.extract_multiple_instruments(instruments)

        assert len(results) == 2
        assert "ethereum" in results
        assert "bitcoin" in results

    @responses.activate
    def test_extract_multiple_instruments_skips_disabled(self, extractor, sample_coingecko_html):
        """Test that disabled instruments are skipped."""
        instruments = [
            Instrument(id="ethereum", name="Ethereum", symbol="ETH", enabled=True),
            Instrument(id="bitcoin", name="Bitcoin", symbol="BTC", enabled=False),
        ]

        url = instruments[0].get_historical_url()
        responses.add(responses.GET, url, body=sample_coingecko_html, status=200)

        results = extractor.extract_multiple_instruments(instruments)

        assert "ethereum" in results
        assert "bitcoin" not in results
