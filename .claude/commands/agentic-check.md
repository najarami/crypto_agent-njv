# Agentic Project Structure Check

Review the codebase for agentic-friendly structure and naming conventions. Check for consistency and suggest improvements.

## Checklist to Verify

### 1. File Naming (No Generic Names)
Check for files that should be renamed:
- [ ] No `utils.py` → use `{purpose}_utils.py` (e.g., `csv_data_writer.py`)
- [ ] No `config.py` → use `{domain}_config_loader.py` (e.g., `instruments_config_loader.py`)
- [ ] No `helpers.py` → use `{purpose}_helpers.py`
- [ ] No `main.py` for entry points → use `run_{action}.py` (e.g., `run_extraction.py`)
- [ ] No `client.py` → use `{service}_{type}_client.py` (e.g., `coingecko_api_client.py`)

### 2. Module Naming (Verbose & Searchable)
- [ ] Extractor classes: `{Source}{DataType}Extractor` (e.g., `CoingeckoHistoricalExtractor`)
- [ ] Model classes: `{Entity}Model` suffix or descriptive name (e.g., `Instrument`, `HistoricalDataPoint`)
- [ ] Config loaders: `{domain}_config_loader.py`
- [ ] Writers/Exporters: `{format}_data_writer.py` (e.g., `csv_data_writer.py`)

### 3. Directory Structure
```
crypto-agent/
├── .claude/
│   └── commands/           # Claude Code slash commands
├── config/
│   └── instruments.yaml    # YAML configuration files
├── data/
│   └── historical/         # Output data files (CSV)
├── src/
│   ├── config/             # Configuration loaders
│   │   └── instruments_config_loader.py
│   ├── extractors/         # Data extraction modules
│   │   └── coingecko_historical_extractor.py
│   ├── models/             # Data models and dataclasses
│   │   └── instrument_model.py
│   └── utils/              # Utility functions
│       └── csv_data_writer.py
├── run_extraction.py       # Main entry point
├── requirements.txt
└── README.md
```

### 4. Python Naming Conventions
- [ ] Module files use snake_case: `coingecko_historical_extractor.py`
- [ ] Classes use PascalCase: `CoingeckoHistoricalExtractor`, `Instrument`
- [ ] Functions use snake_case: `extract_historical_data()`, `write_to_csv()`
- [ ] Constants use UPPER_SNAKE_CASE: `BASE_URL`, `HEADERS`
- [ ] Private methods prefixed with underscore: `_parse_number()`, `_clean_text()`

### 5. Barrel Exports (`__init__.py`)
- [ ] Each module folder has an `__init__.py` with exports
- [ ] Comments at top explaining what the module contains
- [ ] Use `__all__` to define public API

```python
# Extractors module: Data extraction from various sources
from src.extractors.coingecko_historical_extractor import CoingeckoHistoricalExtractor

__all__ = ["CoingeckoHistoricalExtractor"]
```

### 6. Import Consistency
- [ ] Use absolute imports: `from src.models.instrument_model import Instrument`
- [ ] Group imports: stdlib → external libs → internal → types
- [ ] Avoid wildcard imports (`from module import *`)

### 7. Configuration Files
- [ ] YAML for static configs: `config/instruments.yaml`
- [ ] Descriptive keys in YAML files
- [ ] Comments explaining configuration options
- [ ] Example values provided

### 8. Entry Points
- [ ] Main scripts named `run_{action}.py`
- [ ] CLI arguments with `argparse`
- [ ] `--help` flag with usage examples
- [ ] `--list` flag for listing available options

## Actions

1. **Scan for violations**: Look for generic file names
2. **Report findings**: List files that need renaming
3. **Suggest renames**: Provide specific rename suggestions
4. **Check consistency**: Verify naming patterns are consistent
5. **Update if needed**: Rename files and update imports
6. **Verify functionality**: Run `python run_extraction.py --list`

## Example Output

```
## Agentic Structure Report

### Violations Found
- `src/utils.py` → Should be `src/utils/csv_data_writer.py`
- `src/config.py` → Should be `src/config/instruments_config_loader.py`

### Consistency Issues
- Mixed naming: `extract.py` vs `coingecko_historical_extractor.py`

### Recommended Actions
1. Rename `utils.py` to `csv_data_writer.py`
2. Move to appropriate subdirectory
3. Update import statements

### Status: NEEDS FIXES / ALL GOOD
```

## Adding New Extractors

When adding a new data source, follow this pattern:

1. Create `src/extractors/{source}_{datatype}_extractor.py`
2. Create corresponding model in `src/models/{entity}_model.py`
3. Add configuration in `config/{source}_config.yaml`
4. Update `__init__.py` files with exports
5. Add CLI support in `run_extraction.py`
