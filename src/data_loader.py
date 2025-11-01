import pandas as pd
import yfinance as yf
import pytz
from datetime import datetime, time
import pandas_market_calendars as mcal
import os

def get_market_end_date() -> str:
    """
    Determines the appropriate end date for data fetching based on the NYSE market calendar.
    It returns the last valid trading day, which is today if it's a trading day,
    or the most recent previous trading day if it's a weekend or holiday.

    Returns:
        str: The end date in 'YYYY-MM-DD' format.
    """
    nyse = mcal.get_calendar('NYSE')
    now_utc = datetime.utcnow().replace(tzinfo=pytz.utc)
    now_et = now_utc.astimezone(pytz.timezone('US/Eastern'))

    # Get the schedule for a recent period. The end date is inclusive.
    end_date = now_et.date()
    start_date = end_date - pd.Timedelta(days=10)

    schedule = nyse.schedule(start_date=start_date, end_date=end_date)

    if schedule.empty:
        # This case handles long market holidays, defaulting to the last known close
        return nyse.previous_close(pd.Timestamp(now_et, tz='US/Eastern')).strftime('%Y-%m-%d')

    # The last valid trading day is the last entry in the schedule's index
    last_trading_day = schedule.index[-1].date()

    return last_trading_day.strftime('%Y-%m-%d')


def load_data(symbol: str, start_date: str, end_date: str = None, source: str = "yahoo", **kwargs) -> pd.DataFrame:
    """
    Loads OHLCV data for the given symbol.

    Args:
        symbol (str): The stock ticker symbol.
        start_date (str): The start date in 'YYYY-MM-DD' format.
        end_date (str, optional): The end date in 'YYYY-MM-DD' format. Defaults to auto-detection.
        source (str, optional): The data source ('yahoo', 'alpaca', 'finnhub', 'csv'). Defaults to "yahoo".

    Returns:
        pd.DataFrame: A DataFrame with OHLCV data.
    """
    if end_date is None or end_date == "auto":
        end_date = get_market_end_date()

    if source == "yahoo":
        df = yf.download(symbol, start=start_date, end=end_date, **kwargs)
    elif source == "csv":
        path = kwargs.get("path")
        if not path:
            raise ValueError("CSV source requires a 'path' keyword argument.")
        df = pd.read_csv(path, index_col='Date', parse_dates=True)
    elif source in ["alpaca", "finnhub"]:
        raise NotImplementedError(f"Data source '{source}' is not yet implemented.")
    else:
        raise ValueError(f"Unknown data source: {source}")

    # Flatten the MultiIndex columns (e.g., ('Close', 'AAPL')) and reset the index
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.droplevel(1) # Drop the ticker level
    df.reset_index(inplace=True)
    df['Date'] = pd.to_datetime(df['Date'])
    df.set_index('Date', inplace=True)

    return df

def resample_data(df: pd.DataFrame, interval: str = "1D") -> pd.DataFrame:
    """
    Resamples OHLCV data to a different interval.

    Args:
        df (pd.DataFrame): The input DataFrame with a datetime index.
        interval (str, optional): The target resampling interval (e.g., 'W', 'M'). Defaults to "1D".

    Returns:
        pd.DataFrame: The resampled DataFrame.
    """
    if df.index.freqstr == interval:
        return df

    resampling_rules = {
        'Open': 'first',
        'High': 'max',
        'Low': 'min',
        'Close': 'last',
        'Volume': 'sum',
        'Adj Close': 'last'
    }

    # Filter rules for columns present in the DataFrame
    valid_rules = {col: rule for col, rule in resampling_rules.items() if col in df.columns}

    return df.resample(interval).agg(valid_rules).dropna()


def save_data(df: pd.DataFrame, symbol: str, data_dir: str = "data/processed") -> None:
    """
    Caches a DataFrame locally as a Parquet file.

    Args:
        df (pd.DataFrame): The DataFrame to save.
        symbol (str): The stock ticker symbol, used for the filename.
        data_dir (str, optional): The directory to save the file in. Defaults to "data/processed".
    """
    os.makedirs(data_dir, exist_ok=True)
    filepath = os.path.join(data_dir, f"{symbol.lower()}.parquet")
    df.to_parquet(filepath)
    print(f"Data for {symbol} saved to {filepath}")
