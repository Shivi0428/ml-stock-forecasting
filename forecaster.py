"""
forecaster.py
-------------
Core forecasting logic: fetches historical stock data via yfinance,
fits a Facebook Prophet time-series model, and returns forecast results.

Demonstrates:
  - Time-series pre-processing (tz-stripping, resampling)
  - Prophet model configuration (trend + seasonality priors)
  - Uncertainty quantification (95 % credible intervals)
  - Trend / seasonality decomposition
"""

import pandas as pd
import yfinance as yf
from prophet import Prophet


# ── 1. Data acquisition ───────────────────────────────────────────────────────

def fetch_stock_data(ticker: str, period: str = "2y") -> pd.DataFrame:
    """
    Download adjusted close prices for *ticker* over *period*.

    Parameters
    ----------
    ticker : str   Yahoo Finance symbol, e.g. "AAPL", "MSFT", "TSLA"
    period : str   yfinance period string: "1y", "2y", "5y", "max"

    Returns
    -------
    pd.DataFrame with columns ["ds", "y"] ready for Prophet.
    """
    stock = yf.Ticker(ticker)
    raw = stock.history(period=period)

    if raw.empty:
        raise ValueError(f"No data returned for ticker '{ticker}'. Check the symbol.")

    df = raw.reset_index()[["Date", "Close"]].rename(columns={"Date": "ds", "Close": "y"})

    # Prophet requires timezone-naive datetimes
    df["ds"] = pd.to_datetime(df["ds"]).dt.tz_localize(None)

    # Drop any NaN rows (e.g. public holidays with no trade)
    df = df.dropna().reset_index(drop=True)
    return df


# ── 2. Model training & forecasting ──────────────────────────────────────────

def build_and_forecast(
    df: pd.DataFrame,
    forecast_days: int = 90,
    changepoint_prior: float = 0.05,
) -> tuple[Prophet, pd.DataFrame]:
    """
    Fit a Prophet model on historical data and project forward.

    Parameters
    ----------
    df              : DataFrame with ["ds", "y"] columns (output of fetch_stock_data)
    forecast_days   : Number of calendar days to forecast ahead
    changepoint_prior : Controls trend flexibility (higher = more flexible, more risk of overfit)

    Returns
    -------
    (model, forecast)  where forecast contains yhat, yhat_lower, yhat_upper, trend, etc.
    """
    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False,          # daily noise isn't meaningful for closing prices
        changepoint_prior_scale=changepoint_prior,
        interval_width=0.95,              # 95 % uncertainty intervals
        seasonality_mode="multiplicative",  # better for trending financial series
    )

    model.fit(df)

    # Build a future dataframe (history + forecast horizon)
    future = model.make_future_dataframe(periods=forecast_days)
    forecast = model.predict(future)

    return model, forecast


# ── 3. Summary helpers ────────────────────────────────────────────────────────

def get_forecast_summary(df: pd.DataFrame, forecast: pd.DataFrame) -> dict:
    """Return key metrics for the dashboard summary cards."""
    last_actual = df["y"].iloc[-1]
    end_forecast = forecast["yhat"].iloc[-1]
    pct_change = ((end_forecast - last_actual) / last_actual) * 100

    return {
        "last_price": round(last_actual, 2),
        "forecast_price": round(end_forecast, 2),
        "pct_change": round(pct_change, 2),
        "forecast_low": round(forecast["yhat_lower"].iloc[-1], 2),
        "forecast_high": round(forecast["yhat_upper"].iloc[-1], 2),
    }
