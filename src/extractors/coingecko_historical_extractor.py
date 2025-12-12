import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
from datetime import datetime
import time
import re

from src.models.instrument_model import Instrument


class CoingeckoHistoricalExtractor:
    """Extracts historical price data from CoinGecko."""

    BASE_URL = "https://www.coingecko.com/en/coins/{instrument_id}/historical_data"

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }

    def __init__(self, rate_limit_seconds: float = 2.0):
        """
        Initialize the extractor.

        Args:
            rate_limit_seconds: Delay between requests to avoid rate limiting.
        """
        self.rate_limit_seconds = rate_limit_seconds
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def extract_historical_data(
        self,
        instrument: Instrument,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Extracts historical data for a given instrument.

        Args:
            instrument: The instrument to extract data for.
            start_date: Optional start date (YYYY-MM-DD format).
            end_date: Optional end date (YYYY-MM-DD format).

        Returns:
            List of dictionaries with historical data points.
        """
        url = self.BASE_URL.format(instrument_id=instrument.id)

        params = {}
        if start_date:
            params["start"] = start_date
        if end_date:
            params["end"] = end_date

        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"Error fetching data for {instrument.name}: {e}")
            return []

        return self._parse_historical_page(response.text)

    def _parse_historical_page(self, html_content: str) -> List[Dict[str, Any]]:
        """
        Parses the historical data page HTML.

        Args:
            html_content: Raw HTML content from the page.

        Returns:
            List of dictionaries with parsed historical data.
        """
        soup = BeautifulSoup(html_content, "html.parser")
        data_points = []

        table = soup.find("table")
        if not table:
            print("No historical data table found")
            return data_points

        rows = table.find_all("tr")

        for row in rows[1:]:
            cells = row.find_all("td")
            if len(cells) >= 4:
                try:
                    data_point = {
                        "date": self._clean_text(cells[0].get_text()),
                        "market_cap": self._parse_number(cells[1].get_text()),
                        "volume": self._parse_number(cells[2].get_text()),
                        "open": self._parse_number(cells[3].get_text()),
                        "close": self._parse_number(cells[4].get_text()) if len(cells) > 4 else None,
                    }
                    data_points.append(data_point)
                except (IndexError, ValueError) as e:
                    print(f"Error parsing row: {e}")
                    continue

        return data_points

    def _clean_text(self, text: str) -> str:
        """Cleans and normalizes text content."""
        return " ".join(text.strip().split())

    def _parse_number(self, text: str) -> Optional[float]:
        """
        Parses a number from text, handling currency symbols and suffixes.

        Args:
            text: Text containing a number (e.g., "$1,234.56", "1.2B").

        Returns:
            Parsed float value or None if parsing fails.
        """
        text = self._clean_text(text)

        if not text or text == "N/A" or text == "-":
            return None

        text = re.sub(r"[,$]", "", text)

        multipliers = {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}

        for suffix, multiplier in multipliers.items():
            if text.upper().endswith(suffix):
                try:
                    return float(text[:-1]) * multiplier
                except ValueError:
                    return None

        try:
            return float(text)
        except ValueError:
            return None

    def extract_multiple_instruments(
        self,
        instruments: List[Instrument],
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Extracts historical data for multiple instruments.

        Args:
            instruments: List of instruments to extract data for.
            start_date: Optional start date (YYYY-MM-DD format) for all instruments.
            end_date: Optional end date (YYYY-MM-DD format) for all instruments.

        Returns:
            Dictionary mapping instrument IDs to their historical data.
        """
        results = {}

        for i, instrument in enumerate(instruments):
            if not instrument.enabled:
                continue

            print(f"Extracting data for {instrument.name} ({instrument.symbol})...")
            data = self.extract_historical_data(instrument, start_date, end_date)
            results[instrument.id] = data
            print(f"  Found {len(data)} data points")

            if i < len(instruments) - 1:
                time.sleep(self.rate_limit_seconds)

        return results
