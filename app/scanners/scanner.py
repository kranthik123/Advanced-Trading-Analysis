import asyncio
import logging
from typing import List, Dict, Any
from app.data.schwab_client import schwab_client
from app.indicators.ema import EMAIndicator
from app.strategies.ripster import RipsterEMACloudStrategy

logger = logging.getLogger(__name__)

class ScannerEngine:
    def __init__(self):
        self.ema_indicator = EMAIndicator()

    async def _scan_symbol(self, symbol: str) -> Dict[str, Any]:
        try:
            _, intraday_data = await schwab_client.get_stock_data(symbol)
            if intraday_data is None or intraday_data.empty:
                return {"ticker": symbol, "error": "No data"}

            intraday_data = self.ema_indicator.calculate(intraday_data)
            signal_info = RipsterEMACloudStrategy.generate_signal(intraday_data, ticker=symbol)
            return signal_info
        except Exception as e:
            logger.error(f"Error scanning {symbol}: {e}")
            return {"ticker": symbol, "error": str(e)}

    async def scan_watchlist(self, symbols: List[str]) -> List[Dict[str, Any]]:
        tasks = [self._scan_symbol(symbol) for symbol in symbols if symbol]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        valid_results = [res for res in results if not isinstance(res, Exception) and "error" not in res]
        return valid_results

scanner = ScannerEngine()
