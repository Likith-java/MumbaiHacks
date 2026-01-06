import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split


DATA_PATH = Path("data/delhi_aqi.csv")
MODEL_PATH = Path("models/aqi_model.joblib")
RANDOM_STATE = 42


def load_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Data file not found at {path.resolve()}")

    df = pd.read_csv(path)
    if "AQI" not in df.columns:
        raise ValueError("Expected target column 'AQI' in input data.")

    return df


def train_model(
    df: pd.DataFrame,
    test_size: float = 0.2,
    random_state: int = RANDOM_STATE,
) -> tuple[RandomForestRegressor, dict]:
    # Simple heuristic: use all non-target numeric columns as features
    feature_cols = [c for c in df.columns if c != "AQI"]
    X = df[feature_cols]
    y = df["AQI"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=None,
        random_state=random_state,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))

    metrics = {"mae": float(mae), "rmse": float(rmse)}
    return model, metrics


def save_model(model: RandomForestRegressor, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)


def main():
    parser = argparse.ArgumentParser(description="Train AQI prediction model for Delhi.")
    parser.add_argument(
        "--data-path",
        type=str,
        default=str(DATA_PATH),
        help="Path to input CSV data.",
    )
    parser.add_argument(
        "--model-path",
        type=str,
        default=str(MODEL_PATH),
        help="Where to save the trained model.",
    )
    args = parser.parse_args()

    data_path = Path(args.data_path)
    model_path = Path(args.model_path)

    df = load_data(data_path)
    model, metrics = train_model(df)
    save_model(model, model_path)

    print("Training complete.")
    print(f"Model saved to: {model_path.resolve()}")
    print(f"Metrics: MAE={metrics['mae']:.3f}, RMSE={metrics['rmse']:.3f}")


if __name__ == "__main__":
    main()


