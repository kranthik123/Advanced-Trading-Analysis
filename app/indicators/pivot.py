import pandas as pd
from typing import Dict, Union

class PivotPoints:
    @staticmethod
    def calculate(prev_day: Union[pd.Series, pd.DataFrame]) -> Dict[str, float]:
        if isinstance(prev_day, pd.DataFrame):
            data = prev_day.iloc[-1]
        else:
            data = prev_day

        high = float(data.get('High', data.get('High_', 0)))
        low = float(data.get('Low', data.get('Low_', 0)))
        close = float(data.get('Close', data.get('Close_', 0)))

        pp = (high + low + close) / 3
        pivots = {
            "R2": pp + (high - low),
            "R1": (2 * pp) - low,
            "PP": pp,
            "S1": (2 * pp) - high,
            "S2": pp - (high - low),
        }
        return pivots
