# Chore: Add Testing Infrastructure

## Chore Description
Add comprehensive testing infrastructure to the crypto-agent project including unit tests, integration tests, and edge case coverage. The project currently has no tests, which is a gap that needs to be addressed to ensure code correctness and prevent regressions.

## Relevant Files
Use these files to resolve the chore:

- `src/models/instrument_model.py` - Contains data models that need unit tests for validation
- `src/config/instruments_config_loader.py` - Config loader needs tests for file parsing and error handling
- `src/utils/csv_data_writer.py` - CSV writer needs tests for file creation and data formatting
- `src/extractors/coingecko_historical_extractor.py` - Extractor needs tests for HTML parsing and data extraction
- `run_extraction.py` - CLI entry point needs integration tests
- `config/instruments.yaml` - Test fixture reference

### New Files
- `tests/__init__.py` - Test package marker
- `tests/conftest.py` - Pytest fixtures and configuration
- `tests/unit/test_instrument_model.py` - Unit tests for instrument model
- `tests/unit/test_instruments_config_loader.py` - Unit tests for config loader
- `tests/unit/test_csv_data_writer.py` - Unit tests for CSV writer
- `tests/unit/test_coingecko_historical_extractor.py` - Unit tests for extractor
- `tests/integration/test_extraction_pipeline.py` - Integration tests for full pipeline
- `tests/fixtures/sample_instruments.yaml` - Test fixture for instruments config
- `tests/fixtures/sample_historical_page.html` - Test fixture for HTML parsing
- `pyproject.toml` - Project configuration with pytest settings

## Step by Step Tasks
IMPORTANT: Execute every step in order, top to bottom.

### Step 1: Setup Testing Infrastructure
- Create `pyproject.toml` with pytest configuration
- Update `requirements.txt` with test dependencies (pytest, pytest-cov, responses)
- Create test directory structure: `tests/`, `tests/unit/`, `tests/integration/`, `tests/fixtures/`
- Create `tests/conftest.py` with shared fixtures

### Step 2: Create Test Fixtures
- Create `tests/fixtures/sample_instruments.yaml` with test instrument data
- Create `tests/fixtures/sample_historical_page.html` with sample CoinGecko HTML structure
- Create fixtures in `conftest.py` for common test data

### Step 3: Unit Tests for Models
- Test `Instrument` dataclass initialization
- Test `Instrument.get_historical_url()` method
- Test `Instrument.get_api_url()` method
- Test `HistoricalDataPoint` dataclass

### Step 4: Unit Tests for Config Loader
- Test `load_instruments_from_yaml()` with valid config
- Test `load_instruments_from_yaml()` with missing file (FileNotFoundError)
- Test `load_instruments_from_yaml()` with invalid YAML
- Test `get_enabled_instruments()` filters correctly

### Step 5: Unit Tests for CSV Writer
- Test `write_historical_data_to_csv()` creates file correctly
- Test `write_historical_data_to_csv()` with empty data
- Test `append_to_master_csv()` creates new file
- Test `append_to_master_csv()` appends to existing file
- Test correct metadata columns (query_date, instrument_id, instrument_name)

### Step 6: Unit Tests for Extractor
- Test `_clean_text()` method
- Test `_parse_number()` with various formats ($1,234.56, 1.2B, N/A)
- Test `_parse_historical_page()` with sample HTML
- Test `extract_historical_data()` with mocked HTTP response

### Step 7: Integration Tests
- Test full extraction pipeline with mocked HTTP
- Test CLI `--list` command
- Test CLI `--instrument` flag filtering

### Step 8: Edge Cases Coverage
- Test empty instruments config
- Test instrument with all fields disabled
- Test malformed HTML response
- Test network timeout handling
- Test CSV with special characters in data

### Step 9: Run Validation Commands
- Run all tests with pytest
- Check test coverage report
- Verify all tests pass

## Validation Commands
Execute every command to validate the chore is complete with zero regressions.

- `/opt/homebrew/bin/python3.11 -m pytest tests/ -v` - Run all tests verbosely
- `/opt/homebrew/bin/python3.11 -m pytest tests/ --cov=src --cov-report=term-missing` - Run tests with coverage
- `/opt/homebrew/bin/python3.11 run_extraction.py --list` - Verify CLI still works

## Notes
- Using `responses` library to mock HTTP requests for extractor tests
- Test fixtures should be minimal but representative of real data
- Coverage target: >80% for all modules
- Tests should be fast and not make real HTTP requests
