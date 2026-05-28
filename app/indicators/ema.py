import pandas as pd
from app.indicators.base import BaseIndicator

class EMAIndicator(BaseIndicator):
    def __init__(self, periods: list[int] = None):
        self.periods = periods or [5, 8, 9, 12, 34, 50]

    def calculate(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data.copy()
        close_col = 'Close'
        if close_col not in df.columns:
             close_col = next((col for col in df.columns if col.startswith('Close')), 'Close')

        for period in self.periods:
            df[f'EMA{period}'] = df[close_col].ewm(span=period, adjust=False).mean()
        return df
