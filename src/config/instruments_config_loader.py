import yaml
from pathlib import Path
from typing import List

from src.models.instrument_model import Instrument


def load_instruments_from_yaml(config_path: str = "config/instruments.yaml") -> List[Instrument]:
    """
    Loads instrument configurations from YAML file.

    Args:
        config_path: Path to the instruments YAML configuration file.

    Returns:
        List of Instrument objects with enabled=True.
    """
    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(f"Instruments config not found: {config_path}")

    with open(path, "r") as f:
        config = yaml.safe_load(f)

    instruments = []
    for item in config.get("instruments", []):
        instrument = Instrument(
            id=item["id"],
            name=item["name"],
            symbol=item["symbol"],
            enabled=item.get("enabled", True)
        )
        instruments.append(instrument)

    return instruments


def get_enabled_instruments(config_path: str = "config/instruments.yaml") -> List[Instrument]:
    """
    Returns only enabled instruments from configuration.

    Args:
        config_path: Path to the instruments YAML configuration file.

    Returns:
        List of enabled Instrument objects.
    """
    all_instruments = load_instruments_from_yaml(config_path)
    return [i for i in all_instruments if i.enabled]
