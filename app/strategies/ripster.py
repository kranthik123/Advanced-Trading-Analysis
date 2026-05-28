import pandas as pd
from typing import Dict, Any

class RipsterEMACloudStrategy:
    @staticmethod
    def generate_signal(data: pd.DataFrame, ticker: str = "UNKNOWN") -> Dict[str, Any]:
        latest = data.iloc[-1]

        close_col = 'Close'
        if close_col not in data.columns:
            close_col = next((col for col in data.columns if col.startswith('Close')), 'Close')

        price = latest[close_col]

        is_bullish_bias = price > latest['EMA34'] and price > latest['EMA50']
        is_bearish_bias = price < latest['EMA34'] and price < latest['EMA50']
        is_long_confirmation = latest['EMA5'] > latest['EMA12']
        is_short_confirmation = latest['EMA5'] < latest['EMA12']

        signal = "⚪️ HOLD/NEUTRAL"
        reason = "Price is in a consolidation or conflicting signal zone."
        stop_level = "No trade recommended."

        if is_bullish_bias and is_long_confirmation:
            signal = "🟢 LONG"
            reason = "Bullish bias confirmed by price over 34/50 cloud and 5/12 EMA cross."
            stop_level = f"Primary stop is 34/50 cloud ({latest['EMA34']:.2f}-{latest['EMA50']:.2f})."
        elif is_bearish_bias and is_short_confirmation:
            signal = "🔴 SHORT"
            reason = "Bearish bias confirmed by price under 34/50 cloud and 5/12 EMA cross."
            stop_level = f"Primary stop is 34/50 cloud ({latest['EMA34']:.2f}-{latest['EMA50']:.2f})."

        return {
            "ticker": ticker,
            "signal": signal,
            "reason": reason,
            "stop_loss": stop_level,
            "current_price": price
        }
