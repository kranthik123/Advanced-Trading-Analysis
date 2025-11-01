import pandas as pd
from abc import ABC, abstractmethod
import matplotlib.pyplot as plt

class BaseStrategy(ABC):
    """
    Abstract base class for trading strategies.

    Attributes:
        data (pd.DataFrame): The OHLCV data with features.
        initial_capital (float): The starting capital for the backtest.
        capital (float): The current capital.
        position (int): The current number of shares held.
        trades (list): A log of all trades made.
    """
    def __init__(self, data: pd.DataFrame, initial_capital: float = 100000.0):
        self.data = data
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.position = 0
        self.trades = []

    @abstractmethod
    def generate_signals(self) -> pd.DataFrame:
        """
        Generates trading signals for the given data.

        Returns:
            pd.DataFrame: A DataFrame with a 'signal' column (1 for buy, -1 for sell, 0 for hold).
        """
        raise NotImplementedError("Should implement generate_signals()")

    def backtest(self):
        """
        A simple backtest implementation.

        NOTE: This is a basic example and will be replaced by the more advanced
        backtest_engine.py.
        """
        print("Running basic backtest... (This will be replaced by the backtest engine)")
        signals = self.generate_signals()
        return signals

    def plot_results(self):
        """
        Plots the equity curve and other results.

        NOTE: This is a placeholder. The backtest engine will provide plotting.
        """
        print("Plotting is not implemented in the base strategy.")
        pass
