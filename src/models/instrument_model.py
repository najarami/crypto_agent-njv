from dataclasses import dataclass
from typing import Optional


@dataclass
class Instrument:
    """Represents a cryptocurrency instrument from CoinGecko."""

    id: str
    name: str
    symbol: str
    enabled: bool = True

    def get_historical_url(self) -> str:
        """Returns the CoinGecko historical data URL for this instrument."""
        return f"https://www.coingecko.com/en/coins/{self.id}/historical_data"

    def get_api_url(self) -> str:
        """Returns the CoinGecko API URL for market chart data."""
        return f"https://api.coingecko.com/api/v3/coins/{self.id}/market_chart"


@dataclass
class HistoricalDataPoint:
    """Represents a single historical data point."""

    date: str
    price: Optional[float] = None
    market_cap: Optional[float] = None
    volume: Optional[float] = None
