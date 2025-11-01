import pandas as pd
import unittest
from src.data_loader import load_data
from src.feature_engineering import prepare_features

class TestFeatureEngineering(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """ Load data once for all tests """
        try:
            cls.df = load_data('AAPL', '2022-01-01', '2023-01-01')
            if cls.df is None or cls.df.empty:
                raise unittest.SkipTest("Data loading returned None or empty dataframe, skipping tests.")
        except Exception as e:
            raise unittest.SkipTest(f"Failed to load data during setup: {e}")

    def test_prepare_features(self):
        """ Test the main feature preparation pipeline """
        featured_df = prepare_features(self.df.copy())

        # Check if the output is a DataFrame
        self.assertIsInstance(featured_df, pd.DataFrame)

        # Check if the DataFrame is not empty after processing
        self.assertFalse(featured_df.empty, "DataFrame is empty after feature engineering.")

        # Check for the existence of key indicator columns
        expected_columns = [
            'ema_8', 'sma_20', 'rsi', 'macd', 'bollinger_hband', 'vwap', 'atr',
            'pattern_flag', 'target'
        ]
        for col in expected_columns:
            self.assertIn(col, featured_df.columns, f"Column '{col}' is missing.")

        # Check that there are no NaN values in the final DataFrame
        self.assertFalse(featured_df.isnull().values.any(), "NaN values found in the featured DataFrame.")

if __name__ == '__main__':
    unittest.main()
