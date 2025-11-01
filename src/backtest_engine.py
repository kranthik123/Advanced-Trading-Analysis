import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from .strategy.base_strategy import BaseStrategy
from .utils import save_plot

class Backtest:
    """
    A vectorized backtesting engine to evaluate trading strategies.
    """
    def __init__(self, data: pd.DataFrame, strategy_class: BaseStrategy, cash: float = 100000, commission: float = 0.001, slippage: float = 0.001):
        self.data = data.copy()
        self.strategy = strategy_class(self.data, initial_capital=cash)
        self.initial_capital = cash
        self.commission = commission
        self.slippage = slippage
        self.results = None
        self.trade_log = None

    def _calculate_performance_metrics(self, portfolio: pd.DataFrame):
        """Calculates and returns a dictionary of performance metrics."""
        total_return = (portfolio['total'].iloc[-1] / self.initial_capital) - 1
        num_years = (portfolio.index[-1] - portfolio.index[0]).days / 365.25
        cagr = (1 + total_return) ** (1 / num_years) - 1 if num_years > 0 else 0

        portfolio['returns'] = portfolio['total'].pct_change().fillna(0)
        sharpe_ratio = self._calculate_sharpe_ratio(portfolio['returns'])
        sortino_ratio = self._calculate_sortino_ratio(portfolio['returns'])

        portfolio['drawdown'] = 1 - portfolio['total'] / portfolio['total'].cummax()
        max_drawdown = portfolio['drawdown'].max()

        trades = self.trade_log
        if trades.empty:
            win_rate, profit_factor = 0, 0
        else:
            wins = trades[trades['pnl'] > 0]
            losses = trades[trades['pnl'] < 0]
            win_rate = len(wins) / len(trades) if not trades.empty else 0
            total_profit = wins['pnl'].sum()
            total_loss = abs(losses['pnl'].sum())
            profit_factor = total_profit / total_loss if total_loss > 0 else np.inf

        return {
            "Total Return": f"{total_return:.2%}",
            "CAGR": f"{cagr:.2%}",
            "Sharpe Ratio": f"{sharpe_ratio:.2f}",
            "Sortino Ratio": f"{sortino_ratio:.2f}",
            "Max Drawdown": f"{max_drawdown:.2%}",
            "Win Rate": f"{win_rate:.2%}",
            "Profit Factor": f"{profit_factor:.2f}",
            "Total Trades": len(trades)
        }

    def _calculate_sharpe_ratio(self, returns: pd.Series, risk_free_rate: float = 0.0, periods_per_year: int = 252) -> float:
        excess_returns = returns - risk_free_rate / periods_per_year
        mean_excess_return = excess_returns.mean()
        std_dev = excess_returns.std()
        return (mean_excess_return / std_dev) * np.sqrt(periods_per_year) if std_dev > 0 else 0

    def _calculate_sortino_ratio(self, returns: pd.Series, risk_free_rate: float = 0.0, periods_per_year: int = 252) -> float:
        excess_returns = returns - risk_free_rate / periods_per_year
        mean_excess_return = excess_returns.mean()
        downside_std = excess_returns[excess_returns < 0].std()
        return (mean_excess_return / downside_std) * np.sqrt(periods_per_year) if downside_std > 0 else 0

    def run(self):
        """Executes the backtest."""
        signals = self.strategy.generate_signals()
        self.data['signal'] = signals['signal']

        self.data['position'] = self.data['signal'].diff().fillna(0)

        cash = self.initial_capital
        shares = 0
        trade_log = []

        portfolio = pd.DataFrame(index=self.data.index)
        portfolio['holdings'] = 0.0
        portfolio['cash'] = self.initial_capital

        for i, row in self.data.iterrows():
            position = row['position']
            trade_price = row['Close'] * (1 + self.slippage if position > 0 else 1 - self.slippage)

            if position > 0 and cash > 0: # Buy Signal
                shares_to_buy = cash / trade_price
                trade_cost = shares_to_buy * trade_price * (1 + self.commission)
                cash -= trade_cost
                shares += shares_to_buy
                trade_log.append({'date': i, 'type': 'BUY', 'price': trade_price, 'shares': shares_to_buy, 'cost': trade_cost, 'pnl': 0})

            elif position < 0 and shares > 0: # Sell Signal
                trade_value = shares * trade_price * (1 - self.commission)
                pnl = trade_value - (self.initial_capital - cash) # Simple PnL
                cash += trade_value
                trade_log.append({'date': i, 'type': 'SELL', 'price': trade_price, 'shares': shares, 'cost': trade_value, 'pnl': pnl})
                shares = 0

            portfolio.loc[i, 'holdings'] = shares * row['Close']
            portfolio.loc[i, 'cash'] = cash

        portfolio['total'] = portfolio['holdings'] + portfolio['cash']
        self.results = portfolio
        self.trade_log = pd.DataFrame(trade_log).set_index('date')

        return self._calculate_performance_metrics(portfolio)

    def plot(self, filename="backtest_results.png", save_dir="plots"):
        """Plots the equity curve and drawdown and saves it to a file."""
        if self.results is None:
            print("Please run the backtest first.")
            return

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 10), sharex=True, gridspec_kw={'height_ratios': [3, 1]})

        ax1.plot(self.results.index, self.results['total'], label='Equity Curve')
        ax1.set_title('Equity Curve')
        ax1.set_ylabel('Portfolio Value ($)')
        ax1.grid(True)
        ax1.legend()

        ax2.plot(self.results.index, self.results['drawdown'] * -100, label='Drawdown', color='red')
        ax2.fill_between(self.results.index, self.results['drawdown'] * -100, 0, color='red', alpha=0.3)
        ax2.set_title('Drawdown')
        ax2.set_ylabel('Drawdown (%)')
        ax2.set_xlabel('Date')
        ax2.grid(True)

        plt.tight_layout()
        save_plot(fig, filename, save_dir)

    def export_trade_log(self, filename: str = "trade_log.csv"):
        """Exports the trade log to a CSV file."""
        if self.trade_log is not None:
            self.trade_log.to_csv(filename)
            print(f"Trade log saved to {filename}")
        else:
            print("No trades to log.")
