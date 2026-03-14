from typing import Optional

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logger

logger = setup_logger("orders")

def format_order_response(response: dict) -> str:

    lines = [
        "",
        "=" * 52,
        "  ORDER RESPONSE",
        "=" * 52,
        f"  Order ID    : {response.get('orderId', 'N/A')}",
        f"  Symbol      : {response.get('symbol', 'N/A')}",
        f"  Side        : {response.get('side', 'N/A')}",
        f"  Type        : {response.get('type', 'N/A')}",
        f"  Status      : {response.get('status', 'N/A')}",
        f"  Orig Qty    : {response.get('origQty', 'N/A')}",
        f"  Exec Qty    : {response.get('executedQty', 'N/A')}",
        f"  Avg Price   : {response.get('avgPrice', 'N/A')}",
        f"  Price       : {response.get('price', 'N/A')}",
        f"  Time        : {response.get('updateTime', 'N/A')}",
        "=" * 52,
    ]
    return "\n".join(lines)

def place_market_order(client: BinanceClient,symbol: str,side: str,quantity: float,) -> dict:

    logger.info(f"Placing MARKET order — symbol={symbol}  side={side}  qty={quantity}")
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,}
    try:
        response = client.place_order(**params)
        logger.info(f"Order placed successfully : orderId={response.get('orderId')}")
        logger.debug(f"Full response: {response}")
        return response
    except BinanceAPIError as exc:
        logger.error(f"MARKET order failed — {exc}")
        raise
    except Exception as exc:
        logger.error(f"Unexpected error during MARKET order — {exc}")
        raise


def place_limit_order(client: BinanceClient, symbol: str, side: str, quantity: float, price: float,
                      time_in_force: str = "GTC") -> dict:

    logger.info(f"Placing LIMIT order — symbol={symbol}  side={side}  qty={quantity}  price={price}  tif={time_in_force}")
    
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": time_in_force}
    
    try:
        response = client.place_order(**params)
        logger.info(f"LIMIT order placed successfully — orderId={response.get('orderId')}")
        logger.debug(f"Full response: {response}")
        return response
    except BinanceAPIError as exc:
        logger.error(f"LIMIT order failed — {exc}")
        raise
    except Exception as exc:
        logger.error(f"Unexpected error during LIMIT order — {exc}")
        raise


def place_stop_market_order(client: BinanceClient,symbol: str,side: str,quantity: float,
                            stop_price: float) -> dict:

    logger.info(
        f"Placing STOP_MARKET order — symbol={symbol}  side={side}  qty={quantity}  stopPrice={stop_price}")
    
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP_MARKET",
        "quantity": quantity,
        "stopPrice": stop_price}
    
    try:
        response = client.place_order(**params)
        logger.info(f"STOP_MARKET order placed successfully — orderId={response.get('orderId')}")
        logger.debug(f"Full response: {response}")
        return response
    
    except BinanceAPIError as exc:
        logger.error(f"STOP_MARKET order failed — {exc}")
        raise

    except Exception as exc:
        logger.error(f"Unexpected error during STOP_MARKET order — {exc}")
        raise

def place_order(client: BinanceClient,symbol: str,side: str,order_type: str,quantity: float,
                price: Optional[float] = None) -> dict:

    if order_type == "MARKET":
        return place_market_order(client, symbol, side, quantity)
    elif order_type == "LIMIT":
        return place_limit_order(client, symbol, side, quantity, price)
    elif order_type == "STOP_MARKET":
        return place_stop_market_order(client, symbol, side, quantity, price)
    else:
        raise ValueError(f"Unsupported order type: {order_type}")
