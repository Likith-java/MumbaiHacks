import os
from pathlib import Path

import joblib
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split


def main() -> None:
    # Generate synthetic Delhi AQI + ER data
    np.random.seed(42)
    dates = pd.date_range("2023-01-01", periods=730, freq="D")

    data = pd.DataFrame(
        {
            "date": dates,
            "pm25": 50
            + 400 * np.sin(2 * np.pi * dates.dayofyear / 365)
            + np.random.normal(0, 50, 730),
            "temp": 25
            + 10 * np.sin(2 * np.pi * dates.dayofyear / 365)
            + np.random.normal(0, 3, 730),
            "er_cases": 0,
        }
    )

    data["er_cases"] = np.maximum(
        50, data["pm25"] * 0.7 + np.random.normal(0, 20, 730)
    )

    # Train LightGBM model
    X = data[["pm25", "temp"]].shift(1).dropna()
    y = data["er_cases"].iloc[1:]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = lgb.LGBMRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    score = model.score(X_test, y_test)
    print(f"✅ ER-case model trained! Test R²: {score:.2f}")

    # Save model
    models_dir = Path("models")
    models_dir.mkdir(parents=True, exist_ok=True)
    model_path = models_dir / "er_model.pkl"

    joblib.dump(model, model_path)
    print(f"Model saved to: {model_path.resolve()}")


if __name__ == "__main__":
    main()


