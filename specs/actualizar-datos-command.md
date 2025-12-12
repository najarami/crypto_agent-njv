# Feature: Comando Actualizar Datos

## Feature Description
Crear un comando `/actualizar_datos` (slash command de Claude Code) y su equivalente CLI que permita actualizar todos los datos históricos de criptomonedas. El comando eliminará los CSV antiguos y descargará datos frescos para un periodo especificado en meses hacia atrás desde la fecha actual.

## User Story
As a **data analyst**
I want to **refresh all historical crypto data with a single command specifying months of history**
So that **I always have clean, up-to-date data without manual cleanup or multiple commands**

## Problem Statement
Actualmente el sistema extrae datos pero:
1. No permite especificar un rango de fechas basado en meses
2. No limpia automáticamente los CSV antiguos antes de actualizar
3. No existe un comando simple para hacer refresh completo de todos los datos
4. El extractor no pasa las fechas start/end a `extract_multiple_instruments`

## Solution Statement
Implementar:
1. Un slash command `/actualizar_datos <months>` para Claude Code
2. Un flag `--update <months>` en el CLI existente
3. Función para eliminar CSVs antiguos del directorio de datos
4. Modificar el extractor para soportar rango de fechas en extracción múltiple
5. Calcular automáticamente start_date basado en el número de meses

## Relevant Files
Use these files to implement the feature:

- `run_extraction.py` - Entry point principal, agregar flag `--update` y lógica de actualización
- `src/extractors/coingecko_historical_extractor.py` - Modificar `extract_multiple_instruments` para pasar fechas
- `src/utils/csv_data_writer.py` - Agregar función para eliminar CSVs antiguos

### New Files
- `.claude/commands/actualizar_datos.md` - Slash command para Claude Code
- `src/utils/data_cleanup_handler.py` - Funciones para limpieza de datos antiguos

## Implementation Plan

### Phase 1: Foundation
- Crear `src/utils/data_cleanup_handler.py` con función para eliminar CSVs
- Agregar función de cálculo de fecha inicio basada en meses

### Phase 2: Core Implementation
- Modificar `CoingeckoHistoricalExtractor.extract_multiple_instruments()` para aceptar y pasar start_date/end_date
- Agregar función `run_update()` en `run_extraction.py`
- Implementar flag `--update/-u <months>` en argparse

### Phase 3: Integration
- Crear slash command `.claude/commands/actualizar_datos.md`
- Agregar tests para las nuevas funcionalidades
- Actualizar README con documentación del nuevo comando

## Step by Step Tasks
IMPORTANT: Execute every step in order, top to bottom.

### Step 1: Create Data Cleanup Handler
- Create `src/utils/data_cleanup_handler.py`
- Implement `delete_old_csv_files(output_dir: str) -> int` function
- Implement `delete_master_csv(master_file: str) -> bool` function
- Add proper error handling and logging

### Step 2: Create Date Calculation Utility
- Add `calculate_start_date(months_back: int) -> str` function to return YYYY-MM-DD format
- Handle edge cases (month boundaries, leap years via dateutil)

### Step 3: Modify Extractor for Date Range Support
- Update `extract_multiple_instruments()` signature to accept `start_date` and `end_date` optional params
- Pass these params to `extract_historical_data()` for each instrument
- Update corresponding `__init__.py` exports

### Step 4: Implement Update Function in CLI
- Add `run_update(months: int, config_path: str, output_dir: str)` function
- Call cleanup functions first
- Then run extraction with calculated date range
- Print summary of deleted files and new data

### Step 5: Add CLI Arguments
- Add `--update/-u` argument accepting integer (months)
- Make it mutually exclusive with `--list`
- Update help text and docstring

### Step 6: Create Slash Command
- Create `.claude/commands/actualizar_datos.md`
- Document usage: `/actualizar_datos 36`
- Include instructions to run the Python command

### Step 7: Add Unit Tests
- Test `delete_old_csv_files()` function
- Test `calculate_start_date()` function
- Test `extract_multiple_instruments()` with date params
- Test `run_update()` integration

### Step 8: Update Documentation
- Update README.md with new `--update` flag usage
- Add examples for the slash command

### Step 9: Run Validation Commands
- Run all tests to ensure no regressions
- Test CLI manually with `--update 12`
- Verify CSVs are deleted and recreated

## Testing Strategy

### Unit Tests
- `test_delete_old_csv_files()`: verify files are deleted, returns count
- `test_delete_old_csv_files_empty_dir()`: handle empty directory
- `test_calculate_start_date()`: verify correct date calculation for various months
- `test_extract_multiple_instruments_with_dates()`: verify dates are passed correctly

### Integration Tests
- `test_run_update_full_pipeline()`: test complete update flow with mocked HTTP
- `test_update_cleans_old_files()`: verify old CSVs are removed before extraction

### Edge Cases
- Directory doesn't exist (should create it)
- No CSV files to delete (should not error)
- 0 months (should use current date only)
- Large month values (36, 60, 120 months)

## Acceptance Criteria
- [ ] `python run_extraction.py --update 36` deletes old CSVs and extracts 36 months of data
- [ ] `/actualizar_datos 36` slash command works in Claude Code
- [ ] Old individual CSVs and master CSV are deleted before new extraction
- [ ] Start date is correctly calculated as (today - N months)
- [ ] All existing tests still pass
- [ ] New tests cover the update functionality with >80% coverage

## Validation Commands
Execute every command to validate the feature works correctly with zero regressions.

- `/opt/homebrew/bin/python3.11 -m pytest tests/ -v` - Run all tests
- `/opt/homebrew/bin/python3.11 run_extraction.py --help` - Verify --update flag appears in help
- `/opt/homebrew/bin/python3.11 run_extraction.py --update 1 --instrument ethereum` - Test update for single instrument
- `ls -la data/historical/` - Verify CSVs are created fresh

## Notes
- CoinGecko may have rate limits, keep the 2-second delay between requests
- The `start` and `end` URL params format needs to be verified against CoinGecko's actual API
- Consider adding `--dry-run` flag in future to preview what would be deleted
- The slash command delegates to the Python CLI for actual execution
