"""Reusable JSON test data loading utilities."""

from collections.abc import Iterable
import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "data"


def load_json_data(file_name: str, data_dir: Path | None = None) -> Any:
    """Safely load and parse a JSON file from the project's data directory.

    Args:
        file_name: Relative JSON file name (e.g. ``"login_data.json"``).
        data_dir: Optional override directory; defaults to ``<project_root>/data``.

    Returns:
        Parsed JSON content.

    Raises:
        FileNotFoundError: If the target JSON file does not exist.
        ValueError: If the path is not a file or contains invalid JSON.
    """
    base_dir = data_dir if data_dir is not None else DEFAULT_DATA_DIR
    file_path = base_dir / file_name

    if not file_path.exists():
        raise FileNotFoundError(
            f"Test data file not found: '{file_path}'. Expected JSON file inside '{base_dir}'."
        )
    if not file_path.is_file():
        raise ValueError(f"Test data path is not a file: '{file_path}'.")

    logger.info("Loading JSON test data from '%s'", file_path)
    try:
        raw_content = file_path.read_text(encoding="utf-8")
        return json.loads(raw_content)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in test data file '{file_path}' at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc


def load_test_cases(
    file_name: str,
    required_keys: Iterable[str] = (),
    data_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Load and validate a list of test case dictionaries from a JSON file.

    Args:
        file_name: JSON file name in ``data/``.
        required_keys: Keys that every scenario dictionary must contain.
        data_dir: Optional directory override.

    Returns:
        Validated list of scenario dictionaries.

    Raises:
        ValueError: If the JSON root is not a non-empty list of objects or lacks required keys.
    """
    payload = load_json_data(file_name, data_dir=data_dir)
    if not isinstance(payload, list) or not payload:
        raise ValueError(
            f"Test data file '{file_name}' must contain a non-empty JSON array of test scenarios."
        )

    required = tuple(required_keys)
    validated: list[dict[str, Any]] = []
    for index, entry in enumerate(payload):
        if not isinstance(entry, dict):
            raise ValueError(
                f"Entry at index {index} in '{file_name}' must be a JSON object, got {type(entry).__name__}."
            )
        missing = [key for key in required if key not in entry]
        if missing:
            raise ValueError(
                f"Entry at index {index} in '{file_name}' is missing required keys: {missing}."
            )
        validated.append(entry)

    logger.info("Loaded %d test cases from '%s'", len(validated), file_name)
    return validated
