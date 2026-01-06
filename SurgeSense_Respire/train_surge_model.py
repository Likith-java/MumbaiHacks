from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd


DATA_DIR = Path("data")
MODELS_DIR = Path("models")
TRAIN_CSV = DATA_DIR / "training_data.csv"
MODEL_PATH = MODELS_DIR / "surge_model_fixed.txt"


def generate_training_data() -> pd.DataFrame:
    dates = pd.date_range("2020-01-01", "2025-11-28", freq="D")
    np.random.seed(42)
    df = pd.DataFrame(
        {
            "date": dates,
            "PM25": np.clip(
                60 + 80 * (dates.month.isin([10, 11, 12])) + np.random.normal(0, 50, len(dates)),
                20,
                500,
            ),
            "temp": 25
            + 12 * np.sin(2 * np.pi * (dates.dayofyear - 80) / 365)
            + np.random.normal(0, 3, len(dates)),
            "humidity": 65 + np.random.normal(0, 15, len(dates)),
        }
    )
    df["admissions"] = np.clip(40 + 0.15 * df["PM25"], 10, 150).astype(int)
    df["target_7d"] = df["admissions"].shift(-7).fillna(50)

    for lag in [1, 3, 7]:
        df[f"PM25_lag{lag}"] = df["PM25"].shift(lag).fillna(df["PM25"].mean())
    df["PM25_roll7"] = df["PM25"].rolling(7).mean().fillna(df["PM25"].mean())
    df["month"] = df["date"].dt.month
    df["is_winter"] = ((df["month"] >= 10) | (df["month"] <= 2)).astype(int)
    return df


def train_and_save() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    df = generate_training_data()
    features = [
        "PM25",
        "PM25_lag1",
        "PM25_lag3",
        "PM25_lag7",
        "PM25_roll7",
        "temp",
        "humidity",
        "month",
        "is_winter",
    ]
    X = df[features].fillna(0)
    y = df["target_7d"]

    train_data = lgb.Dataset(X, label=y)
    params = {"objective": "regression", "verbosity": -1}
    model = lgb.train(params, train_data, num_boost_round=120)
    model.save_model(str(MODEL_PATH))

    df.to_csv(TRAIN_CSV, index=False)
    print(f"✅ Surge model trained and saved to {MODEL_PATH}")
    print(f"✅ Training data saved to {TRAIN_CSV} ({len(df)} days)")


if __name__ == "__main__":
    train_and_save()


