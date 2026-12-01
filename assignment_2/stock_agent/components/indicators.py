import pandas as pd


def calculate_sma(closes: pd.Series, window: int) -> float:
    """Calculate the latest Simple Moving Average for a given window."""
    if len(closes) < window:
        raise ValueError(f"Need at least {window} data points to compute {window}-day SMA.")
    return float(closes.rolling(window=window).mean().iloc[-1])


def calculate_rsi(closes: pd.Series, period: int = 14) -> float:
    """Calculate the latest Relative Strength Index (14-day Wilder smoothing)."""
    if len(closes) < period + 1:
        raise ValueError(f"Need at least {period + 1} data points to compute {period}-day RSI.")

    delta = closes.diff()
    gains = delta.clip(lower=0.0)
    losses = -delta.clip(upper=0.0)

    avg_gain = gains.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()
    avg_loss = losses.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()

    latest_loss = float(avg_loss.iloc[-1])
    latest_gain = float(avg_gain.iloc[-1])

    if latest_loss == 0.0:
        return 100.0 if latest_gain > 0.0 else 50.0

    rs = latest_gain / latest_loss
    rsi = 100.0 - (100.0 / (1.0 + rs))
    return float(rsi)


def compute_all_indicators(df: pd.DataFrame) -> dict:
    """Compute price summary, 10-day SMA, 20-day SMA, and 14-day RSI from OHLCV history."""
    closes = df["Close"].dropna().astype(float)
    if len(closes) < 20:
        raise ValueError(f"Insufficient trading days ({len(closes)}) for 20-day indicator calculation.")

    current_price = float(closes.iloc[-1])
    prev_close = float(closes.iloc[-2])
    daily_change = current_price - prev_close
    daily_change_pct = (daily_change / prev_close) * 100.0 if prev_close else 0.0

    sma_10 = calculate_sma(closes, window=10)
    sma_20 = calculate_sma(closes, window=20)
    rsi_14 = calculate_rsi(closes, period=14)

    return {
        "current_price": round(current_price, 2),
        "prev_close": round(prev_close, 2),
        "daily_change": round(daily_change, 2),
        "daily_change_pct": round(daily_change_pct, 2),
        "high_60d": round(float(df["High"].max()), 2),
        "low_60d": round(float(df["Low"].min()), 2),
        "sma_10": round(sma_10, 2),
        "sma_20": round(sma_20, 2),
        "rsi_14": round(rsi_14, 2),
        "trading_days": int(len(closes)),
    }
