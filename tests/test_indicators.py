import unittest
import pandas as pd
from app.indicators.ema import EMAIndicator
from app.indicators.pivot import PivotPoints

class TestIndicators(unittest.TestCase):
    def setUp(self):
        self.data = pd.DataFrame({
            'Close': [10, 11, 12, 13, 14, 15, 16, 17, 18, 19],
            'High': [11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
            'Low': [9, 10, 11, 12, 13, 14, 15, 16, 17, 18],
            'Open': [10, 11, 12, 13, 14, 15, 16, 17, 18, 19]
        })

    def test_ema_calculation(self):
        engine = EMAIndicator(periods=[5, 8])
        result = engine.calculate(self.data)

        self.assertIn('EMA5', result.columns)
        self.assertIn('EMA8', result.columns)
        self.assertAlmostEqual(result['EMA5'].iloc[1], 10.333333, places=4)

    def test_pivot_points(self):
        prev_day = self.data.iloc[-1]
        pivots = PivotPoints.calculate(prev_day)

        self.assertAlmostEqual(pivots['PP'], 19.0)
        self.assertAlmostEqual(pivots['R1'], 20.0)
        self.assertAlmostEqual(pivots['S1'], 18.0)

if __name__ == '__main__':
    unittest.main()
