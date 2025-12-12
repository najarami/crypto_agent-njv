# Actualizar Datos

Update all cryptocurrency historical data by deleting old CSV files and fetching fresh data for the specified number of months.

## Usage

```
/actualizar_datos <months>
```

## Arguments

- `months` (required): Number of months of historical data to fetch (e.g., 36 for 3 years)

## Examples

```bash
# Update with 36 months (3 years) of historical data
/actualizar_datos 36

# Update with 12 months (1 year) of historical data
/actualizar_datos 12

# Update with 6 months of historical data
/actualizar_datos 6
```

## What it does

1. Deletes all existing CSV files in `data/historical/`
2. Deletes the master CSV file
3. Calculates the start date based on months back from today
4. Extracts fresh historical data for all enabled instruments
5. Saves new CSV files with updated data

## Run Command

Execute the following command to update data:

```bash
python3 run_extraction.py --update $ARGUMENTS
```

## Notes

- This command will DELETE all existing data before fetching new data
- Rate limiting is applied (2 seconds between requests) to avoid CoinGecko blocks
- Only enabled instruments in `config/instruments.yaml` will be updated
