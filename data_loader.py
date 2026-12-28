"""Load the bundled historical sample or validate a user-provided CSV."""
from pathlib import Path
import numpy as np
import pandas as pd


DATA_FILE = Path(__file__).parent / "data" / "stock_sample.csv"


def sample_data() -> pd.DataFrame:
    data = pd.read_csv(DATA_FILE, parse_dates=["date"])
    return data.set_index("date").sort_index()


def read_price_csv(source) -> pd.Series:
    """Accept date + close, adjusted close, or price. Never silently drop bad rows."""
    try:
        frame = pd.read_csv(source)
    except Exception as exc:
        raise ValueError("Could not read the CSV. Check its formatting.") from exc
    if len(frame) < 5 or len(frame) > 50_000:
        raise ValueError("Provide between 5 and 50,000 price observations.")
    frame.columns = [str(col).strip().lower().replace("_", " ") for col in frame.columns]
    if frame.columns.duplicated().any():
        raise ValueError("CSV column names must be unique.")
    date_col = next((c for c in ["date", "timestamp", "datetime"] if c in frame), None)
    price_col = next((c for c in ["adj close", "adjusted close", "close", "price"] if c in frame), None)
    if date_col is None or price_col is None:
        raise ValueError("CSV must contain a date column and a close, adjusted close, or price column.")
    dates = pd.to_datetime(frame[date_col], errors="coerce", utc=True)
    values = pd.to_numeric(frame[price_col], errors="coerce")
    if dates.isna().any() or not np.isfinite(values.to_numpy()).all() or (values <= 0).any():
        raise ValueError("Every row must contain a valid date and a finite positive price.")
    if dates.duplicated().any():
        raise ValueError("Duplicate dates found. Keep one observation per date.")
    return pd.Series(values.to_numpy(dtype=float), index=pd.DatetimeIndex(dates).tz_convert(None),
                     name="price").sort_index()
