"""
Adapter to fetch 52-week high stocks by sector.
Uses yfinance to get reliable data for S&P 500 stocks.
"""
import logging
from datetime import datetime, timedelta
from collections import defaultdict
import yfinance as yf
import pandas as pd

logger = logging.getLogger(__name__)

# S&P 500 major stocks by sector (representative sample)
# In production, you'd fetch the full S&P 500 list dynamically
SP500_SAMPLE = {
    'Healthcare': ['JNJ', 'UNH', 'LLY', 'ABBV', 'TMO', 'ABT', 'DHR', 'PFE', 'MRK', 'AMGN'],
    'Financial': ['JPM', 'V', 'MA', 'BAC', 'WFC', 'GS', 'MS', 'BLK', 'C', 'AXP'],
    'Technology': ['AAPL', 'MSFT', 'NVDA', 'AVGO', 'ORCL', 'CSCO', 'ADBE', 'CRM', 'ACN', 'AMD'],
    'Industrials': ['UPS', 'HON', 'UNP', 'CAT', 'RTX', 'BA', 'GE', 'LMT', 'MMM', 'DE'],
    'Energy': ['XOM', 'CVX', 'COP', 'SLB', 'EOG', 'MPC', 'PSX', 'VLO', 'OXY', 'HAL'],
    'Communication Services': ['GOOGL', 'META', 'DIS', 'NFLX', 'CMCSA', 'T', 'VZ', 'TMUS', 'CHTR'],
    'ConsumerCyclical': ['AMZN', 'TSLA', 'HD', 'MCD', 'NKE', 'LOW', 'SBUX', 'TJX', 'BKNG', 'CMG'],
    'Basic Materials': ['LIN', 'APD', 'SHW', 'ECL', 'DD', 'NEM', 'FCX', 'DOW', 'PPG', 'ALB'],
    'Consumer Defensive': ['WMT', 'PG', 'KO', 'PEP', 'COST', 'PM', 'MO', 'CL', 'MDLZ', 'GIS'],
    'Utilities': ['NEE', 'DUK', 'SO', 'D', 'AEP', 'EXC', 'SRE', 'XEL', 'WEC', 'ES'],
    'Real Estate': ['PLD', 'AMT', 'CCI', 'EQIX', 'PSA', 'SPG', 'O', 'WELL', 'DLR', 'AVB']
}


def fetch_52week_highs_by_sector():
    """
    Fetch stocks hitting 52-week highs and count by sector.
    
    Returns:
        dict with keys: 'data', 'timestamp', 'status', 'error'
        data format: list of dicts with 'sector', 'this_week', 'last_week'
    """
    try:
        logger.info("Fetching 52-week high data from yfinance...")
        
        this_week_counts = defaultdict(int)
        last_week_counts = defaultdict(int)
        
        total_stocks = sum(len(tickers) for tickers in SP500_SAMPLE.values())
        processed = 0
        
        for sector, tickers in SP500_SAMPLE.items():
            for ticker in tickers:
                try:
                    processed += 1
                    if processed % 10 == 0:
                        logger.info(f"Processing {processed}/{total_stocks} stocks...")
                    
                    # Fetch 1 year of data
                    stock = yf.Ticker(ticker)
                    hist = stock.history(period="1y")
                    
                    if hist.empty or len(hist) < 7:
                        continue
                    
                    # Get 52-week high
                    high_52week = hist['High'].max()
                    
                    # Check current price (this week)
                    current_price = hist['Close'].iloc[-1]
                    if _is_at_52week_high(current_price, high_52week):
                        this_week_counts[sector] += 1
                    
                    # Check price from 7 days ago (last week)
                    if len(hist) >= 7:
                        price_7days_ago = hist['Close'].iloc[-7]
                        # Recalculate 52-week high as of 7 days ago
                        high_52week_then = hist['High'].iloc[:-7].max() if len(hist) > 7 else high_52week
                        if _is_at_52week_high(price_7days_ago, high_52week_then):
                            last_week_counts[sector] += 1
                    
                except Exception as e:
                    logger.debug(f"Error fetching {ticker}: {str(e)}")
                    continue
        
        # Combine into final format
        sector_data = _combine_sector_data(
            dict(this_week_counts),
            dict(last_week_counts)
        )
        
        logger.info(f"Successfully fetched data for {processed} stocks")
        
        return {
            "data": sector_data,
            "timestamp": datetime.now().isoformat(),
            "status": "success",
            "error": None
        }
        
    except Exception as e:
        logger.error(f"Failed to fetch 52-week highs: {str(e)}")
        return {
            "data": None,
            "timestamp": datetime.now().isoformat(),
            "status": "error",
            "error": f"Failed to fetch data: {str(e)}"
        }


def _is_at_52week_high(price, high_52week, threshold=0.98):
    """
    Check if price is at 52-week high (within threshold).
    
    Args:
        price: Current price
        high_52week: 52-week high price
        threshold: Percentage threshold (0.98 = within 2% of high)
    
    Returns:
        bool: True if at 52-week high
    """
    return price >= (high_52week * threshold)


def _combine_sector_data(this_week, last_week):
    """
    Combine this week and last week data into final format.
    
    Args:
        this_week: dict of sector -> count
        last_week: dict of sector -> count
    
    Returns:
        list of dicts with 'sector', 'this_week', 'last_week'
    """
    # Define sector order (matching the original hardcoded order)
    sector_order = [
        'Healthcare', 'Financial', 'Technology', 'Industrials', 'Energy',
        'Communication Services', 'ConsumerCyclical', 'Basic Materials',
        'Consumer Defensive', 'Utilities', 'Real Estate'
    ]
    
    result = []
    
    # Add sectors in defined order
    for sector in sector_order:
        result.append({
            'sector': sector,
            'this_week': this_week.get(sector, 0),
            'last_week': last_week.get(sector, 0)
        })
    
    return result
