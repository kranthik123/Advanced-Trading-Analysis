import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import joblib
import os
import matplotlib.pyplot as plt
from datetime import datetime
from ..utils import save_plot

def time_based_split(df: pd.DataFrame, train_test_split_ratio: float = 0.8):
    """
    Splits the data into training and testing sets based on time.

    Args:
        df (pd.DataFrame): The input DataFrame with a datetime index.
        train_test_split_ratio (float): The proportion of the dataset to allocate to the training set.

    Returns:
        tuple: A tuple containing X_train, X_test, y_train, y_test.
    """
    split_index = int(len(df) * train_test_split_ratio)
    train_df = df.iloc[:split_index]
    test_df = df.iloc[split_index:]

    X_train = train_df.drop('target', axis=1)
    y_train = train_df['target']
    X_test = test_df.drop('target', axis=1)
    y_test = test_df['target']

    return X_train, X_test, y_train, y_test

def train_model(df: pd.DataFrame, symbol: str, model_type: str = "random_forest", save_dir: str = "src/ml_model/models"):
    """
    Trains a machine learning model and saves it.

    Args:
        df (pd.DataFrame): The feature-engineered DataFrame.
        symbol (str): The stock symbol, used for naming the saved model.
        model_type (str): The type of model to train. Currently only 'random_forest' is supported.
        save_dir (str): The directory to save the trained model.
    """
    if 'target' not in df.columns:
        raise ValueError("DataFrame must contain a 'target' column for training.")

    X = df.drop('target', axis=1)
    y = df['target']

    X_train, X_test, y_train, y_test = time_based_split(df)

    if model_type == "random_forest":
        model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
    elif model_type == "xgboost":
        # Placeholder for XGBoost implementation
        raise NotImplementedError("XGBoost model is not yet implemented.")
    else:
        raise ValueError(f"Unsupported model type: {model_type}")

    model.fit(X_train, y_train)

    # Evaluate the model
    y_pred = model.predict(X_test)
    print(f"--- Classification Report for {symbol} ---")
    print(classification_report(y_test, y_pred))

    # Save the trained model
    os.makedirs(save_dir, exist_ok=True)
    model_filename = f"{symbol}_{datetime.now().strftime('%Y%m%d')}.pkl"
    model_path = os.path.join(save_dir, model_filename)
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")

    # Visualize and save feature importance
    plot_feature_importance(model, X.columns, symbol)

def plot_feature_importance(model, feature_names, symbol):
    """
    Plots and saves the feature importance of the trained model.
    """
    importances = model.feature_importances_
    indices = importances.argsort()[::-1]

    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_title(f"Feature Importance for {symbol}")
    ax.bar(range(len(indices)), importances[indices], align="center")
    ax.set_xticks(range(len(indices)))
    ax.set_xticklabels([feature_names[i] for i in indices], rotation=90)
    plt.tight_layout()

    save_plot(fig, f"{symbol}_feature_importance.png", save_dir="plots/ml")
