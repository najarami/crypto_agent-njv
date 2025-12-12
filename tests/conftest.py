import os
import sys
import tempfile
import pytest

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models.instrument_model import Instrument, HistoricalDataPoint


@pytest.fixture
def sample_instrument():
    """Returns a sample Instrument for testing."""
    return Instrument(
        id="ethereum",
        name="Ethereum",
        symbol="ETH",
        enabled=True
    )


@pytest.fixture
def disabled_instrument():
    """Returns a disabled Instrument for testing."""
    return Instrument(
        id="bitcoin",
        name="Bitcoin",
        symbol="BTC",
        enabled=False
    )


@pytest.fixture
def sample_instruments_list(sample_instrument, disabled_instrument):
    """Returns a list of instruments for testing."""
    return [
        sample_instrument,
        disabled_instrument,
        Instrument(id="solana", name="Solana", symbol="SOL", enabled=True)
    ]


@pytest.fixture
def sample_historical_data():
    """Returns sample historical data points for testing."""
    return [
        {
            "date": "2025-12-12",
            "market_cap": 390987823734.0,
            "volume": 29805046871.0,
            "open": 3236.1,
            "close": 3240.5
        },
        {
            "date": "2025-12-11",
            "market_cap": 401626272711.0,
            "volume": 31463676852.0,
            "open": 3326.26,
            "close": 3236.1
        }
    ]


@pytest.fixture
def temp_dir():
    """Creates a temporary directory for test outputs."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def sample_instruments_yaml_content():
    """Returns sample YAML content for instruments config."""
    return """
instruments:
  - id: ethereum
    name: Ethereum
    symbol: ETH
    enabled: true

  - id: bitcoin
    name: Bitcoin
    symbol: BTC
    enabled: false

  - id: solana
    name: Solana
    symbol: SOL
    enabled: true
"""


@pytest.fixture
def sample_coingecko_html():
    """Returns sample CoinGecko historical data HTML."""
    return """
<!DOCTYPE html>
<html>
<head><title>Ethereum Historical Data</title></head>
<body>
<table>
    <thead>
        <tr>
            <th>Date</th>
            <th>Market Cap</th>
            <th>Volume</th>
            <th>Open</th>
            <th>Close</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>2025-12-12</td>
            <td>$390,987,823,734</td>
            <td>$29,805,046,871</td>
            <td>$3,236.10</td>
            <td>$3,240.50</td>
        </tr>
        <tr>
            <td>2025-12-11</td>
            <td>$401.6B</td>
            <td>$31.4B</td>
            <td>$3,326.26</td>
            <td>$3,236.10</td>
        </tr>
        <tr>
            <td>2025-12-10</td>
            <td>N/A</td>
            <td>-</td>
            <td>$3,300.00</td>
            <td>$3,326.26</td>
        </tr>
    </tbody>
</table>
</body>
</html>
"""
