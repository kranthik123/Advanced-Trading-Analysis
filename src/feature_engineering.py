import pandas as pd
import numpy as np

def add_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds a comprehensive set of technical indicators to the DataFrame using pandas.

    Args:
        df (pd.DataFrame): DataFrame with OHLCV data.

    Returns:
        pd.DataFrame: DataFrame with added indicator columns.
    """
    # Exponential Moving Averages
    df['ema_8'] = df['Close'].ewm(span=8, adjust=False).mean()
    df['ema_21'] = df['Close'].ewm(span=21, adjust=False).mean()
    df['ema_50'] = df['Close'].ewm(span=50, adjust=False).mean()
    df['ema_200'] = df['Close'].ewm(span=200, adjust=False).mean()

    # Simple Moving Averages
    df['sma_20'] = df['Close'].rolling(window=20).mean().squeeze()
    df['sma_50'] = df['Close'].rolling(window=50).mean().squeeze()
    df['sma_200'] = df['Close'].rolling(window=200).mean().squeeze()

    # Relative Strength Index (RSI)
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean().squeeze()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean().squeeze()
    rs = gain / loss
    df['rsi'] = 100 - (100 / (1 + rs))

    # Moving Average Convergence Divergence (MACD)
    ema_12 = df['Close'].ewm(span=12, adjust=False).mean()
    ema_26 = df['Close'].ewm(span=26, adjust=False).mean()
    df['macd'] = ema_12 - ema_26
    df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
    df['macd_diff'] = df['macd'] - df['macd_signal']

    # Bollinger Bands
    mavg = df['Close'].rolling(window=20).mean().squeeze()
    std = df['Close'].rolling(window=20).std().squeeze()
    df['bollinger_mavg'] = mavg
    df['bollinger_hband'] = mavg + (std * 2)
    df['bollinger_lband'] = mavg - (std * 2)

    # Volume Weighted Average Price (VWAP)
    vwap = (df['Volume'] * (df['High'] + df['Low'] + df['Close']) / 3).cumsum() / df['Volume'].cumsum()
    df['vwap'] = vwap

    # Average True Range (ATR)
    df['h-l'] = df['High'] - df['Low']
    df['h-pc'] = np.abs(df['High'] - df['Close'].shift())
    df['l-pc'] = np.abs(df['Low'] - df['Close'].shift())
    df['tr'] = df[['h-l', 'h-pc', 'l-pc']].max(axis=1)
    df['atr'] = df['tr'].rolling(window=14).mean().squeeze()
    df.drop(['h-l', 'h-pc', 'l-pc', 'tr'], axis=1, inplace=True)

    return df

def add_pattern_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds features based on recognized chart patterns.

    NOTE: This is a placeholder for the actual pattern recognition logic,
    which should be implemented in `src/strategy/pattern_recog.py` and called from here.
    For now, it just adds placeholder columns.
    """
    df['pattern_flag'] = 0  # e.g., 1 for bullish flag, -1 for bearish
    df['pattern_wedge'] = 0 # e.g., 1 for rising wedge, -1 for falling
    # Add other patterns as needed...

    print("WARNING: Pattern recognition is a placeholder and not yet implemented.")
    return df

def add_target_label(df: pd.DataFrame, look_forward: int = 3, threshold: float = 0.02) -> pd.DataFrame:
    """
    Generates a binary target label for machine learning models.

    The label is 1 if the closing price increases by a certain threshold
    over a future period, and 0 otherwise.

    Args:
        df (pd.DataFrame): The input DataFrame.
        look_forward (int): Number of periods to look forward for the price change.
        threshold (float): The percentage increase required to label as 1.

    Returns:
        pd.DataFrame: The DataFrame with the 'target' column added.
    """
    future_close = df['Close'].shift(-look_forward)
    df['target'] = ((future_close / df['Close']) - 1 > threshold).astype(int)
    return df

def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Orchestrates the entire feature engineering pipeline.

    Args:
        df (pd.DataFrame): Raw OHLCV DataFrame.

    Returns:
        pd.DataFrame: DataFrame with all features and labels, ready for backtesting or ML.
    """
    df = add_technical_indicators(df)
    df = add_pattern_features(df)
    df = add_target_label(df)

    # Drop rows with NaN values resulting from indicator calculations
    df.dropna(inplace=True)

    return df
