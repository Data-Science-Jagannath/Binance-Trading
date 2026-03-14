import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logger

logger = setup_logger("client")

BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    """Raised when Binance returns an error response."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error {code}: {message}")


class BinanceClient:

    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        if not api_key or not api_secret:
            raise ValueError("API key is empty.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        logger.info(f"BinanceClient initialised — base URL: {self.base_url}")

    def _timestamp(self) -> int:
        return int(time.time() * 1000)

    def _sign(self, params: dict) -> str:
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256).hexdigest()
        return signature

    def _request(self,method: str, endpoint: str,params: Optional[Dict[str, Any]] = None,signed: bool = True,) -> dict:
        
        params = params or {}

        if signed:
            params["timestamp"] = self._timestamp()
            params["signature"] = self._sign(params)

        url = f"{self.base_url}{endpoint}"
        logger.debug(f"→ {method} {url}  params={_redact(params)}")

        try:
            if method.upper() == "GET":
                response = self.session.get(url, params=params, timeout=10)
            else:
                response = self.session.post(url, data=params, timeout=10)
        except requests.ConnectionError as exc:
            logger.error(f"Network connection error: {exc}")
            raise
        except requests.Timeout:
            logger.error("Request timed out.")
            raise

        logger.debug(f"HTTP {response.status_code}  body={response.text[:500]}")

        try:
            data = response.json()
        except ValueError:
            logger.error(f"Non-JSON response: {response.text[:200]}")
            response.raise_for_status()
            return {}

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        return data

    def get_server_time(self) -> dict:
        return self._request("GET", "/fapi/v1/time", signed=False)

    def get_exchange_info(self) -> dict:
        return self._request("GET", "/fapi/v1/exchangeInfo", signed=False)

    def get_account(self) -> dict:
        return self._request("GET", "/fapi/v2/account")

    def place_order(self, **kwargs) -> dict:
        return self._request("POST", "/fapi/v1/order", params=kwargs)

    def get_order(self, symbol: str, order_id: int) -> dict:
        return self._request("GET", "/fapi/v1/order", params={"symbol": symbol, "orderId": order_id})

    def cancel_order(self, symbol: str, order_id: int) -> dict:
        return self._request(
            "DELETE",
            "/fapi/v1/order",
            params={"symbol": symbol, "orderId": order_id},)


def _redact(params: dict) -> dict:
    """Return a copy of params with the signature hidden for safe logging."""
    safe = dict(params)
    if "signature" in safe:
        safe["signature"] = "***"
    return safe
