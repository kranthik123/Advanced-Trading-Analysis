import pandas as pd
import joblib
import os
import glob
from datetime import datetime

def find_latest_model(symbol: str, model_dir: str = "src/ml_model/models") -> str:
    """
    Finds the latest saved model file for a given symbol.

    Args:
        symbol (str): The stock symbol.
        model_dir (str): The directory where models are saved.

    Returns:
        str: The full path to the latest model file, or None if no model is found.
    """
    search_pattern = os.path.join(model_dir, f"{symbol}_*.pkl")
    model_files = glob.glob(search_pattern)

    if not model_files:
        return None

    # Sort files by date in the filename to find the most recent one
    latest_file = max(model_files, key=lambda f: datetime.strptime(os.path.basename(f).split('_')[1].split('.')[0], '%Y%m%d'))
    return latest_file

def predict_signals(df: pd.DataFrame, symbol: str) -> pd.DataFrame:
    """
    Loads the latest model for a symbol and generates prediction signals.

    Args:
        df (pd.DataFrame): The feature-engineered DataFrame.
        symbol (str): The stock symbol.

    Returns:
        pd.DataFrame: A DataFrame with the prediction and confidence probability.
                      Returns an empty DataFrame if no model is found.
    """
    latest_model_path = find_latest_model(symbol)

    if not latest_model_path:
        print(f"No trained model found for {symbol}. Cannot generate predictions.")
        return pd.DataFrame()

    print(f"Loading model: {latest_model_path}")
    model = joblib.load(latest_model_path)

    # Ensure the columns in the DataFrame match the model's features
    # (excluding the 'target' column if it's present)
    features = df.drop('target', axis=1, errors='ignore')

    # Predict the direction (up/down)
    predictions = model.predict(features)

    # Predict the confidence probability
    probabilities = model.predict_proba(features)

    # Create a structured signal DataFrame
    signal_df = pd.DataFrame(index=df.index)
    signal_df['prediction'] = predictions
    signal_df['confidence'] = probabilities.max(axis=1)

    # We only care about the last signal for the "next day"
    last_signal = signal_df.iloc[-1:]
    print("\n--- Latest Prediction Signal ---")
    print(last_signal)

    return last_signal
