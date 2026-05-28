import asyncio
import logging
import pandas as pd
import aiohttp
import base64
from typing import Optional, Tuple, Dict, Any
from app.config.config import settings
from app.services.cache import cache_service
import json

logger = logging.getLogger(__name__)

class SchwabMarketDataProvider:
    def __init__(self):
        self.api_key = settings.SCHWAB_API_KEY
        self.api_secret = settings.SCHWAB_API_SECRET
        self.redirect_uri = settings.SCHWAB_REDIRECT_URI
        self.base_url = "https://api.schwabapi.com/marketdata/v1"
        self.auth_url = "https://api.schwabapi.com/v1/oauth/token"

        self._access_token = None

    async def get_access_token(self) -> str:
        if self._access_token:
             return self._access_token

        if not self.api_key or not self.api_secret or self.api_key == "your_api_key_here":
            logger.warning("Schwab API credentials are not set. Using mock data mode.")
            return "MOCK_TOKEN"

        auth_string = f"{self.api_key}:{self.api_secret}"
        encoded_auth = base64.b64encode(auth_string.encode()).decode()

        headers = {
            'Authorization': f'Basic {encoded_auth}',
            'Content-Type': 'application/x-www-form-urlencoded'
        }

        data = {
            'grant_type': 'client_credentials'
        }

        try:
             async with aiohttp.ClientSession() as session:
                 async with session.post(self.auth_url, headers=headers, data=data) as response:
                     if response.status != 200:
                         logger.error(f"Failed to fetch OAuth token: HTTP {response.status}")
                         return None
                     token_data = await response.json()
                     self._access_token = token_data.get('access_token')
        except Exception as e:
            logger.error(f"Exception during OAuth token fetch: {e}")

        return self._access_token

    async def _make_request(self, endpoint: str, params: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        token = await self.get_access_token()
        if token == "MOCK_TOKEN":
            logger.info(f"Mocking Schwab API request to {endpoint}")
            return {"candles": [{"datetime": 1716834000000, "open": 100, "high": 105, "low": 95, "close": 102, "volume": 1000}]}

        headers = {}
        if token:
             headers['Authorization'] = f"Bearer {token}"

        url = f"{self.base_url}/{endpoint}"

        try:
            async with aiohttp.ClientSession() as session:
                for attempt in range(settings.SCHWAB_RETRY_ATTEMPTS if hasattr(settings, 'SCHWAB_RETRY_ATTEMPTS') else 3):
                    async with session.get(url, headers=headers, params=params) as response:
                        if response.status == 429:
                            logger.warning(f"Rate limit hit. Retrying in 1s (Attempt {attempt+1})")
                            await asyncio.sleep(1)
                            continue
                        elif response.status == 401:
                             logger.error("Authentication failed. Check API keys.")
                             return None
                        response.raise_for_status()
                        return await response.json()
                logger.error("Max retries exceeded for Schwab API.")
                return None
        except Exception as e:
            logger.error(f"Error fetching data from Schwab API {url}: {e}")
            return None

    def _format_candles(self, data: dict) -> pd.DataFrame:
        if not data or 'candles' not in data:
            return pd.DataFrame()

        df = pd.DataFrame(data['candles'])
        if df.empty:
            return df

        df['datetime'] = pd.to_datetime(df['datetime'], unit='ms')
        df.set_index('datetime', inplace=True)
        df.rename(columns={'open': 'Open', 'high': 'High', 'low': 'Low', 'close': 'Close', 'volume': 'Volume'}, inplace=True)
        return df

    async def get_historical_data(self, symbol: str, periodType: str = "day", period: int = 2, frequencyType: str = "daily", frequency: int = 1) -> Optional[pd.DataFrame]:
        cache_key = f"hist_{symbol}_{periodType}_{period}_{frequencyType}_{frequency}"
        cached_data = await cache_service.get(cache_key)

        if cached_data:
            logger.info(f"Using cached historical data for {symbol}")
            # The data is a JSON string of the dataframe, we parse it
            df = pd.read_json(cached_data)
            if not df.empty:
                df.index = pd.to_datetime(df.index)
            return df

        endpoint = f"pricehistory"
        params = {
            "symbol": symbol,
            "periodType": periodType,
            "period": period,
            "frequencyType": frequencyType,
            "frequency": frequency
        }

        data = await self._make_request(endpoint, params)
        df = self._format_candles(data) if data else None

        if df is not None and not df.empty:
            # Serialize DataFrame using its to_json method
            await cache_service.set(cache_key, df.to_json(), expire=3600)

        return df

    async def get_intraday_data(self, symbol: str, periodType: str = "day", period: int = 10, frequencyType: str = "minute", frequency: int = 15) -> Optional[pd.DataFrame]:
        cache_key = f"intra_{symbol}_{periodType}_{period}_{frequencyType}_{frequency}"
        cached_data = await cache_service.get(cache_key)

        if cached_data:
            logger.info(f"Using cached intraday data for {symbol}")
            df = pd.read_json(cached_data)
            if not df.empty:
                df.index = pd.to_datetime(df.index)
            return df

        df = await self.get_historical_data(symbol, periodType=periodType, period=period, frequencyType=frequencyType, frequency=frequency)

        if df is not None and not df.empty:
            await cache_service.set(cache_key, df.to_json(), expire=900)

        return df


    async def get_stock_data(self, symbol: str) -> Tuple[Optional[pd.Series], Optional[pd.DataFrame]]:
        daily = await self.get_historical_data(symbol)
        intraday = await self.get_intraday_data(symbol)

        if daily is None or daily.empty or intraday is None or intraday.empty:
            return None, None

        return daily.iloc[-2] if len(daily) > 1 else daily.iloc[-1], intraday

schwab_client = SchwabMarketDataProvider()
