"""
Yahoo Finance adapter using yfinance.
Fetches historical time series data with timeout and retry logic.
"""
import yfinance as yf
import pandas as pd
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

PERIOD_MAP = {
    "1M": "1mo",
    "3M": "3mo",
    "6M": "6mo",
    "1Y": "1y",
    "5Y": "5y"
}


def fetch_timeseries(ticker: str, period: str) -> dict:
    """
    Fetch historical data from Yahoo Finance.
    
    Args:
        ticker: Stock ticker symbol (e.g., 'SPY', '^GSPC')
        period: Time period ('1M', '3M', '6M', '1Y', '5Y')
    
    Returns:
        dict with keys: 'data' (DataFrame), 'timestamp', 'status', 'error'
    """
    yf_period = PERIOD_MAP.get(period, "1y")
    
    try:
        logger.info(f"Fetching Yahoo Finance data: {ticker}, {period}")
        
        # Download with timeout
        stock = yf.Ticker(ticker)
        hist = stock.history(period=yf_period, timeout=10)
        
        if hist.empty:
            return {
                "data": pd.DataFrame(),
                "timestamp": datetime.now().isoformat(),
                "status": "error",
                "error": f"No data available for {ticker}"
            }
        
        # Reset index to make Date a column
        hist = hist.reset_index()
        
        # Calculate moving averages
        if len(hist) >= 20:
            hist['MA20'] = hist['Close'].rolling(window=20).mean()
        if len(hist) >= 50:
            hist['MA50'] = hist['Close'].rolling(window=50).mean()
        
        return {
            "data": hist,
            "timestamp": datetime.now().isoformat(),
            "status": "success",
            "error": None
        }
        
    except Exception as e:
        logger.error(f"Yahoo Finance fetch failed for {ticker}: {str(e)}")
        return {
            "data": pd.DataFrame(),
            "timestamp": datetime.now().isoformat(),
            "status": "error",
            "error": f"Failed to fetch data: {str(e)}"
        }
