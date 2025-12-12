# Crypto Agent - CoinGecko Data Extractor

Extracts historical cryptocurrency price data from CoinGecko and saves it to CSV files.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Extract all enabled instruments
python run_extraction.py

# Extract a specific instrument
python run_extraction.py --instrument ethereum
python run_extraction.py -i BTC

# List configured instruments
python run_extraction.py --list

# Custom output directory
python run_extraction.py --output my_data/

# Update all data (delete old CSVs and fetch fresh data)
python run_extraction.py --update 36      # Fetch 36 months of history
python run_extraction.py -u 12            # Fetch 12 months of history
python run_extraction.py -u 36 -i ETH     # Update only Ethereum for 36 months
```

## Update Command

The `--update` flag provides a complete data refresh:

1. **Deletes** all existing CSV files in the output directory
2. **Calculates** the start date based on months specified
3. **Fetches** fresh historical data for all enabled instruments
4. **Saves** new CSV files with updated data

```bash
# Example: Refresh all data with 3 years of history
python run_extraction.py --update 36
```

### Claude Code Slash Command

You can also use the slash command in Claude Code:

```
/actualizar_datos 36
```

## Configuration

Edit `config/instruments.yaml` to add/remove instruments:

```yaml
instruments:
  - id: ethereum       # CoinGecko ID (from URL)
    name: Ethereum     # Display name
    symbol: ETH        # Symbol
    enabled: true      # Enable/disable extraction
```

## Project Structure

```
crypto-agent/
├── config/
│   └── instruments.yaml         # Instruments configuration
├── data/
│   └── historical/              # CSV output files
├── src/
│   ├── config/
│   │   └── instruments_config_loader.py
│   ├── extractors/
│   │   └── coingecko_historical_extractor.py
│   ├── models/
│   │   └── instrument_model.py
│   └── utils/
│       ├── csv_data_writer.py
│       └── data_cleanup_handler.py
├── tests/                       # Unit and integration tests
├── run_extraction.py            # Main entry point
└── requirements.txt
```

## Output

CSV files are saved with:
- `query_date`: Date of extraction
- `instrument_id`: CoinGecko instrument ID
- `instrument_name`: Display name
- Historical data columns: date, market_cap, volume, open, close

## Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=term-missing
```
