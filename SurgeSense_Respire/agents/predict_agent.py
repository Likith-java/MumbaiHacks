from pathlib import Path
from typing import Any, Dict, List

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor


class PredictAgent:
    """
    Loads a trained AQI prediction model and serves predictions.

    The model is assumed to be a scikit-learn `RandomForestRegressor` saved with joblib.
    """

    def __init__(self, model_path: str | Path = "models/aqi_model.joblib") -> None:
        self.model_path = Path(model_path)
        self._model: RandomForestRegressor | None = None
        self._feature_names: List[str] | None = None

    def load_model(self) -> RandomForestRegressor:
        if self._model is not None:
            return self._model

        if not self.model_path.exists():
            raise FileNotFoundError(f"Model file not found at {self.model_path.resolve()}")

        model: RandomForestRegressor = joblib.load(self.model_path)
        self._model = model
        return model

    def set_feature_names(self, feature_names: List[str]) -> None:
        """
        Store the feature ordering used during training, to ensure proper alignment at prediction time.
        """
        self._feature_names = list(feature_names)

    def predict_from_df(self, df: pd.DataFrame) -> np.ndarray:
        model = self.load_model()
        if self._feature_names is not None:
            missing = [f for f in self._feature_names if f not in df.columns]
            if missing:
                raise ValueError(f"Missing required features for prediction: {missing}")
            X = df[self._feature_names]
        else:
            X = df
        return model.predict(X)

    def predict_single(self, features: Dict[str, Any]) -> float:
        """
        Predict AQI for a single feature dict, e.g.:
          {
            "PM2.5": 80,
            "PM10": 120,
            "NO2": 40,
            ...
          }
        """
        df = pd.DataFrame([features])
        preds = self.predict_from_df(df)
        return float(preds[0])


__all__ = ["PredictAgent"]


