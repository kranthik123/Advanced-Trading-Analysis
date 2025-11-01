import pandas as pd
from .base_strategy import BaseStrategy

class EMACrossover(BaseStrategy):
    """
    A simple Exponential Moving Average (EMA) crossover strategy.

    Generates a buy signal when the short-term EMA crosses above the long-term EMA,
    and a sell signal when it crosses below.
    """
    def __init__(self, data: pd.DataFrame, initial_capital: float = 100000.0, short_window: int = 8, long_window: int = 21):
        super().__init__(data, initial_capital)
        self.short_window = short_window
        self.long_window = long_window

    def generate_signals(self) -> pd.DataFrame:
        """
        Generates buy/sell signals based on the EMA crossover.

        Returns:
            pd.DataFrame: The data with a 'signal' column.
                          -  1: Buy signal (short EMA > long EMA)
                          - -1: Sell signal (short EMA < long EMA)
                          -  0: Hold
        """
        df = self.data.copy()

        # Use existing EMA columns if they exist, otherwise calculate them
        short_ema_col = f'ema_{self.short_window}'
        long_ema_col = f'ema_{self.long_window}'

        if short_ema_col not in df.columns:
            df[short_ema_col] = df['Close'].ewm(span=self.short_window, adjust=False).mean()
        if long_ema_col not in df.columns:
            df[long_ema_col] = df['Close'].ewm(span=self.long_window, adjust=False).mean()

        # Generate the signal
        df['signal'] = 0
        df.loc[df[short_ema_col] > df[long_ema_col], 'signal'] = 1
        df.loc[df[short_ema_col] < df[long_ema_col], 'signal'] = -1

        return df
