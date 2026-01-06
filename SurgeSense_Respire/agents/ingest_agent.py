from pathlib import Path
from typing import Optional

import pandas as pd


class IngestAgent:
    """
    Responsible for loading raw AQI data and performing light preprocessing.

    Expected schema for `data/delhi_aqi.csv`:
      - A target column named 'AQI'
      - One or more feature columns (e.g. PM2.5, PM10, NO2, SO2, CO, O3, temperature, humidity, etc.)
    """

    def __init__(self, data_path: str | Path = "data/delhi_aqi.csv") -> None:
        self.data_path = Path(data_path)

    def load(self) -> pd.DataFrame:
        if not self.data_path.exists():
            raise FileNotFoundError(f"Data file not found at {self.data_path.resolve()}")

        df = pd.read_csv(self.data_path)
        return df

    def preprocess(self, df: pd.DataFrame, fillna: Optional[float] = None) -> pd.DataFrame:
        processed = df.copy()

        # Drop fully empty columns
        processed = processed.dropna(axis=1, how="all")

        # Basic missing value handling
        if fillna is not None:
            processed = processed.fillna(fillna)
        else:
            processed = processed.fillna(method="ffill").fillna(method="bfill")

        return processed


__all__ = ["IngestAgent"]


