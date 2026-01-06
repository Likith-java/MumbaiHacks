from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class AQIInsight:
    aqi: float
    category: str
    health_impact: str
    recommendations: List[str]


class ReasonAgent:
    """
    Converts raw AQI predictions into human-friendly insights and guidance.
    """

    def categorize_aqi(self, aqi: float) -> str:
        if aqi <= 50:
            return "Good"
        if aqi <= 100:
            return "Satisfactory"
        if aqi <= 200:
            return "Moderate"
        if aqi <= 300:
            return "Poor"
        if aqi <= 400:
            return "Very Poor"
        return "Severe"

    def _health_impact_and_tips(self, category: str) -> Dict[str, List[str] | str]:
        if category == "Good":
            return {
                "impact": "Air quality is considered satisfactory, and air pollution poses little or no risk.",
                "tips": [
                    "Enjoy outdoor activities.",
                    "Maintain current air quality-friendly habits.",
                ],
            }
        if category == "Satisfactory":
            return {
                "impact": "Acceptable air quality; some pollutants may be a moderate health concern for a very small number of people.",
                "tips": [
                    "Sensitive individuals (children, elderly, asthmatics) may monitor symptoms.",
                ],
            }
        if category == "Moderate":
            return {
                "impact": "May cause breathing discomfort to people with lung disease, asthma and heart disease.",
                "tips": [
                    "Limit prolonged outdoor exertion if you are sensitive.",
                    "Keep rescue inhalers or medications accessible if prescribed.",
                ],
            }
        if category == "Poor":
            return {
                "impact": "May cause breathing discomfort to people on prolonged exposure and discomfort to people with heart disease.",
                "tips": [
                    "Reduce outdoor activities, especially near traffic-heavy areas.",
                    "Consider using N95/FFP2 masks outdoors.",
                ],
            }
        if category == "Very Poor":
            return {
                "impact": "May cause respiratory illness on prolonged exposure. People with lung and heart disease have increased risk.",
                "tips": [
                    "Avoid outdoor physical activities.",
                    "Use air purifiers indoors if available.",
                    "Keep windows closed during peak pollution hours.",
                ],
            }
        # Severe
        return {
            "impact": "Severe respiratory impacts even on healthy people; serious health impacts on people with lung/heart disease.",
            "tips": [
                "Avoid going outdoors unless absolutely necessary.",
                "Use high-quality masks (N95/FFP2 or better) when outside.",
                "Seek medical help if you experience breathing difficulty, chest pain, or severe cough.",
            ],
        }

    def generate_insight(self, aqi: float) -> AQIInsight:
        category = self.categorize_aqi(aqi)
        info = self._health_impact_and_tips(category)
        return AQIInsight(
            aqi=float(round(aqi, 1)),
            category=category,
            health_impact=str(info["impact"]),
            recommendations=list(info["tips"]),  # type: ignore[arg-type]
        )


__all__ = ["ReasonAgent", "AQIInsight"]


