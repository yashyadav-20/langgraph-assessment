from datetime import datetime, timezone
import yfinance as yf
import pandas as pd
from components.state import StockAgentState
from components.indicators import compute_all_indicators


def fetch_stock_data(state: StockAgentState) -> StockAgentState:
    """Validate ticker and fetch 60 days of historical stock data using yfinance."""
    raw_ticker = (state.get("ticker") or "").strip().upper()
    if not raw_ticker or not raw_ticker.replace(".", "").replace("-", "").isalnum():
        state["error"] = f"Invalid ticker symbol provided: '{state.get('ticker', '')}'."
        return state

    state["ticker"] = raw_ticker

    try:
        stock = yf.Ticker(raw_ticker)
        hist = stock.history(period="60d")

        if hist is None or hist.empty:
            state["error"] = (
                f"No historical market data found for ticker '{raw_ticker}'. "
                "Verify that the symbol is valid and listed."
            )
            return state

        if len(hist) < 20:
            state["error"] = (
                f"Insufficient trading history for '{raw_ticker}' ({len(hist)} days returned; "
                "at least 20 trading days are required)."
            )
            return state

        company_name = raw_ticker
        currency = "USD"
        try:
            info = stock.fast_info
            if getattr(info, "currency", None):
                currency = info.currency
        except Exception:
            pass

        try:
            full_info = stock.info
            if isinstance(full_info, dict):
                company_name = full_info.get("shortName") or full_info.get("longName") or raw_ticker
                currency = full_info.get("currency") or currency
        except Exception:
            pass

        records = hist.reset_index().to_dict(orient="records")
        state["company_name"] = company_name
        state["currency"] = currency
        state["historical_data"] = records
        state["error"] = None

    except Exception as exc:
        state["error"] = f"Network or API error while fetching data for '{raw_ticker}': {str(exc)}"

    return state


def calculate_indicators(state: StockAgentState) -> StockAgentState:
    """Compute 10-day SMA, 20-day SMA, and 14-day RSI from fetched historical records."""
    if state.get("error"):
        return state

    try:
        df = pd.DataFrame(state["historical_data"])
        state["indicators"] = compute_all_indicators(df)
    except Exception as exc:
        state["error"] = f"Failed to calculate technical indicators: {str(exc)}"

    return state


def generate_recommendation(state: StockAgentState) -> StockAgentState:
    """Determine BUY, HOLD, or SELL signal based on SMA crossover and 14-day RSI rules."""
    if state.get("error"):
        return state

    ind = state["indicators"]
    price = ind["current_price"]
    sma_10 = ind["sma_10"]
    sma_20 = ind["sma_20"]
    rsi_14 = ind["rsi_14"]

    reasons = []

    if sma_10 > sma_20:
        reasons.append(f"Bullish trend: 10-day SMA ({sma_10}) is above 20-day SMA ({sma_20}).")
    elif sma_10 < sma_20:
        reasons.append(f"Bearish trend: 10-day SMA ({sma_10}) is below 20-day SMA ({sma_20}).")
    else:
        reasons.append(f"Neutral trend: 10-day SMA equals 20-day SMA ({sma_10}).")

    if price > sma_10:
        reasons.append(f"Price momentum: Current price ({price}) is trading above 10-day SMA ({sma_10}).")
    else:
        reasons.append(f"Price weakness: Current price ({price}) is trading below 10-day SMA ({sma_10}).")

    if rsi_14 < 30:
        reasons.append(f"Oversold condition: 14-day RSI is {rsi_14} (< 30), indicating potential upward rebound.")
    elif rsi_14 > 70:
        reasons.append(f"Overbought condition: 14-day RSI is {rsi_14} (> 70), indicating elevated pullback risk.")
    else:
        reasons.append(f"Neutral RSI zone: 14-day RSI is {rsi_14} (between 30 and 70).")

    if rsi_14 < 30 and sma_10 >= sma_20:
        signal = "BUY"
        reasons.append("Decision Rule: Oversold RSI with supportive moving-average alignment triggers BUY.")
    elif sma_10 > sma_20 and price > sma_10 and rsi_14 < 70:
        signal = "BUY"
        reasons.append("Decision Rule: Bullish SMA crossover with price above 10-day SMA and non-overbought RSI triggers BUY.")
    elif rsi_14 > 70 and sma_10 <= sma_20:
        signal = "SELL"
        reasons.append("Decision Rule: Overbought RSI with bearish/flat moving-average alignment triggers SELL.")
    elif sma_10 < sma_20 and price < sma_10 and rsi_14 > 30:
        signal = "SELL"
        reasons.append("Decision Rule: Bearish SMA crossover with price below 10-day SMA triggers SELL.")
    else:
        signal = "HOLD"
        reasons.append("Decision Rule: Mixed trend and momentum signals warrant HOLD until confirmation.")

    state["recommendation"] = signal
    state["reasoning"] = reasons
    return state


def format_report(state: StockAgentState) -> StockAgentState:
    """Format the final stock analysis report or error summary."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    ticker = state.get("ticker", "UNKNOWN")

    if state.get("error"):
        state["report"] = "\n".join([
            "=" * 64,
            f"STOCK ANALYSIS REPORT - {ticker} (ERROR)",
            "=" * 64,
            f"Generated : {timestamp}",
            "Status    : FAILED",
            f"Details   : {state['error']}",
            "=" * 64,
        ])
        return state

    ind = state["indicators"]
    currency = state.get("currency", "USD")
    company = state.get("company_name", ticker)
    sign = "+" if ind["daily_change"] >= 0 else ""

    lines = [
        "=" * 64,
        f"STOCK MARKET ANALYSIS REPORT: {company} ({ticker})",
        "=" * 64,
        f"Generated          : {timestamp}",
        f"Lookback Window    : 60 calendar days ({ind['trading_days']} trading days)",
        "",
        "PRICE SUMMARY",
        f"  - Current Price  : {ind['current_price']:.2f} {currency} ({sign}{ind['daily_change']:.2f} / {sign}{ind['daily_change_pct']:.2f}%)",
        f"  - 60-Day Range   : {ind['low_60d']:.2f} - {ind['high_60d']:.2f} {currency}",
        "",
        "TECHNICAL INDICATORS",
        f"  - 10-Day SMA     : {ind['sma_10']:.2f} {currency}",
        f"  - 20-Day SMA     : {ind['sma_20']:.2f} {currency}",
        f"  - 14-Day RSI     : {ind['rsi_14']:.2f}",
        "",
        f"RECOMMENDATION     : {state['recommendation']}",
        "",
        "ANALYSIS & RATIONALE",
    ]
    for r in state.get("reasoning", []):
        lines.append(f"  - {r}")
    lines.append("=" * 64)

    state["report"] = "\n".join(lines)
    return state
