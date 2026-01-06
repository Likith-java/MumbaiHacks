from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict

import pandas as pd

from .ingest_agent import IngestAgent
from .predict_agent import PredictAgent
from .reason_agent import AQIInsight, ReasonAgent


@dataclass
class PredictionResult:
    raw_features: Dict[str, Any]
    aqi: float
    insight: AQIInsight

    def to_dict(self) -> Dict[str, Any]:
        data = {
            "features": self.raw_features,
            "aqi": self.aqi,
        }
        data.update(
            {
                "category": self.insight.category,
                "health_impact": self.insight.health_impact,
                "recommendations": self.insight.recommendations,
            }
        )
        return data


class Coordinator:
    """
    High-level orchestrator that connects ingest, prediction, and reasoning.
    """

    def __init__(
        self,
        data_path: str | Path = "data/delhi_aqi.csv",
        model_path: str | Path = "models/aqi_model.joblib",
    ) -> None:
        self.ingest_agent = IngestAgent(data_path=data_path)
        self.predict_agent = PredictAgent(model_path=model_path)
        self.reason_agent = ReasonAgent()

        # Optionally infer feature names from historical data
        self._init_feature_names()

    def _init_feature_names(self) -> None:
        try:
            df = self.ingest_agent.load()
            if "AQI" in df.columns:
                feature_cols = [c for c in df.columns if c != "AQI"]
            else:
                feature_cols = list(df.columns)
            self.predict_agent.set_feature_names(feature_cols)
        except Exception:
            # Fallback: feature names must be set manually via the dashboard
            pass

    def predict_from_features(self, features: Dict[str, Any]) -> PredictionResult:
        aqi = self.predict_agent.predict_single(features)
        insight = self.reason_agent.generate_insight(aqi)
        return PredictionResult(raw_features=features, aqi=aqi, insight=insight)

    def predict_from_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        preds = self.predict_agent.predict_from_df(df)
        insights = [self.reason_agent.generate_insight(aqi) for aqi in preds]
        insight_dicts = [asdict(i) for i in insights]
        out = df.copy()
        out["AQI_pred"] = preds
        out["AQI_category"] = [i["category"] for i in insight_dicts]
        return out


__all__ = ["Coordinator", "PredictionResult"]


