"""
Adapter to fetch 52-week high stocks by sector.
Uses yfinance to get reliable data for S&P 500 stocks.
Optimized with parallel processing and caching for efficient API usage.
"""
import logging
import csv
import json
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import lru_cache
import yfinance as yf
import pandas as pd

logger = logging.getLogger(__name__)

# Path to S&P 500 stock list CSV
SP500_CSV_PATH = Path(__file__).parent.parent / "data" / "stock_list" / "sp500.csv"


# Cache file for sector mappings
SECTOR_CACHE_PATH = Path(__file__).parent.parent / "data" / "stock_list" / "sector_cache.json"
CACHE_EXPIRY_DAYS = 30  # Refresh sector info monthly


def load_sp500_stocks():
    """
    Load S&P 500 stocks from CSV file and organize by sector.
    Uses caching to avoid repeated API calls for sector information.
    
    Returns:
        dict: Dictionary mapping sector names to lists of ticker symbols
    """
    try:
        if not SP500_CSV_PATH.exists():
            logger.warning(f"S&P 500 CSV file not found at {SP500_CSV_PATH}, using fallback sample")
            return _get_fallback_sample()
        
        # Read tickers from CSV
        tickers = []
        with open(SP500_CSV_PATH, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                ticker = row.get('Ticker', '').strip()
                if ticker:
                    tickers.append(ticker)
        
        logger.info(f"Loaded {len(tickers)} tickers from CSV")
        
        # Try to load from cache first
        sector_map = _load_sector_cache()
        
        # Find tickers that need sector lookup
        tickers_to_fetch = [t for t in tickers if t not in sector_map]
        
        if tickers_to_fetch:
            logger.info(f"Fetching sector info for {len(tickers_to_fetch)} tickers (using parallel requests)...")
            new_sectors = _fetch_sectors_parallel(tickers_to_fetch)
            sector_map.update(new_sectors)
            _save_sector_cache(sector_map)
        else:
            logger.info("Using cached sector information for all tickers")
        
        # Organize by sector
        sector_stocks = defaultdict(list)
        for ticker in tickers:
            sector = sector_map.get(ticker, 'Unknown')
            sector = _normalize_sector_name(sector)
            sector_stocks[sector].append(ticker)
        
        # Remove Unknown sector if empty
        if not sector_stocks.get('Unknown'):
            sector_stocks.pop('Unknown', None)
        
        logger.info(f"Organized stocks into {len(sector_stocks)} sectors")
        return dict(sector_stocks)
        
    except Exception as e:
        logger.error(f"Error loading S&P 500 stocks: {str(e)}")
        return _get_fallback_sample()


def _load_sector_cache():
    """Load sector mappings from cache file."""
    try:
        if SECTOR_CACHE_PATH.exists():
            with open(SECTOR_CACHE_PATH, 'r') as f:
                cache_data = json.load(f)
                
            # Check if cache is expired
            cache_date = datetime.fromisoformat(cache_data.get('timestamp', '2000-01-01'))
            if (datetime.now() - cache_date).days < CACHE_EXPIRY_DAYS:
                logger.info(f"Loaded sector cache from {cache_date.date()}")
                return cache_data.get('sectors', {})
            else:
                logger.info("Sector cache expired, will refresh")
    except Exception as e:
        logger.warning(f"Could not load sector cache: {str(e)}")
    
    return {}


def _save_sector_cache(sector_map):
    """Save sector mappings to cache file."""
    try:
        SECTOR_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        cache_data = {
            'timestamp': datetime.now().isoformat(),
            'sectors': sector_map
        }
        with open(SECTOR_CACHE_PATH, 'w') as f:
            json.dump(cache_data, f, indent=2)
        logger.info(f"Saved sector cache with {len(sector_map)} tickers")
    except Exception as e:
        logger.warning(f"Could not save sector cache: {str(e)}")


def _fetch_sectors_parallel(tickers, max_workers=10):
    """
    Fetch sector information for multiple tickers in parallel.
    
    Args:
        tickers: List of ticker symbols
        max_workers: Maximum number of parallel threads
        
    Returns:
        dict: Mapping of ticker to sector
    """
    sector_map = {}
    
    def fetch_single_sector(ticker):
        """Fetch sector for a single ticker."""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            return ticker, info.get('sector', 'Unknown')
        except Exception as e:
            logger.debug(f"Could not fetch sector for {ticker}: {str(e)}")
            return ticker, 'Unknown'
    
    # Use ThreadPoolExecutor for parallel API calls
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_ticker = {executor.submit(fetch_single_sector, ticker): ticker 
                           for ticker in tickers}
        
        # Process completed tasks
        completed = 0
        for future in as_completed(future_to_ticker):
            ticker, sector = future.result()
            sector_map[ticker] = sector
            completed += 1
            
            if completed % 50 == 0:
                logger.info(f"Fetched sector info for {completed}/{len(tickers)} tickers...")
    
    logger.info(f"Completed fetching sectors for {len(sector_map)} tickers")
    return sector_map



def _normalize_sector_name(sector):
    """Normalize sector names to match expected format."""
    sector_mapping = {
        'Healthcare': 'Healthcare',
        'Financial Services': 'Financial',
        'Financials': 'Financial',
        'Technology': 'Technology',
        'Industrials': 'Industrials',
        'Energy': 'Energy',
        'Communication Services': 'Communication Services',
        'Consumer Cyclical': 'ConsumerCyclical',
        'Consumer Discretionary': 'ConsumerCyclical',
        'Basic Materials': 'Basic Materials',
        'Consumer Defensive': 'Consumer Defensive',
        'Consumer Staples': 'Consumer Defensive',
        'Utilities': 'Utilities',
        'Real Estate': 'Real Estate'
    }
    return sector_mapping.get(sector, sector)


def _get_fallback_sample():
    """Return fallback sample if CSV loading fails."""
    return {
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
    Uses parallel processing for efficient API calls.
    
    Returns:
        dict with keys: 'data', 'timestamp', 'status', 'error'
        data format: list of dicts with 'sector', 'this_week', 'last_week'
    """
    try:
        logger.info("Fetching 52-week high data from yfinance...")
        
        # Load S&P 500 stocks from CSV
        sp500_stocks = load_sp500_stocks()
        
        # Flatten to list of (ticker, sector) tuples
        ticker_sector_pairs = []
        for sector, tickers in sp500_stocks.items():
            for ticker in tickers:
                ticker_sector_pairs.append((ticker, sector))
        
        total_stocks = len(ticker_sector_pairs)
        logger.info(f"Processing {total_stocks} stocks in parallel...")
        
        # Fetch data in parallel
        results = _fetch_52week_data_parallel(ticker_sector_pairs, max_workers=20)
        
        # Count by sector and collect stock details
        this_week_counts = defaultdict(int)
        last_week_counts = defaultdict(int)
        stocks_at_high_this_week = defaultdict(list)
        stocks_at_high_last_week = defaultdict(list)
        all_stocks_processed = []
        
        for ticker, sector, is_high_this_week, is_high_last_week in results:
            all_stocks_processed.append(ticker)
            if is_high_this_week:
                this_week_counts[sector] += 1
                stocks_at_high_this_week[sector].append(ticker)
            if is_high_last_week:
                last_week_counts[sector] += 1
                stocks_at_high_last_week[sector].append(ticker)
        
        # Combine into final format
        sector_data = _combine_sector_data(
            dict(this_week_counts),
            dict(last_week_counts)
        )
        
        logger.info(f"Successfully fetched data for {len(results)} stocks")
        
        return {
            "data": sector_data,
            "timestamp": datetime.now().isoformat(),
            "status": "success",
            "error": None,
            "metadata": {
                "total_stocks_processed": len(all_stocks_processed),
                "stocks_processed": sorted(all_stocks_processed),
                "stocks_at_high_this_week": dict(stocks_at_high_this_week),
                "stocks_at_high_last_week": dict(stocks_at_high_last_week),
                "total_at_high_this_week": sum(this_week_counts.values()),
                "total_at_high_last_week": sum(last_week_counts.values())
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to fetch 52-week highs: {str(e)}")
        return {
            "data": None,
            "timestamp": datetime.now().isoformat(),
            "status": "error",
            "error": f"Failed to fetch data: {str(e)}",
            "metadata": None
        }


def _fetch_52week_data_parallel(ticker_sector_pairs, max_workers=20):
    """
    Fetch 52-week high data for multiple stocks in parallel.
    
    Args:
        ticker_sector_pairs: List of (ticker, sector) tuples
        max_workers: Maximum number of parallel threads
        
    Returns:
        list: List of (ticker, sector, is_high_this_week, is_high_last_week) tuples
    """
    results = []
    
    def fetch_single_stock(ticker, sector):
        """Fetch 52-week high data for a single stock."""
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="1y")
            
            if hist.empty or len(hist) < 7:
                return ticker, sector, False, False
            
            # Get 52-week high
            high_52week = hist['High'].max()
            
            # Check current price (this week)
            current_price = hist['Close'].iloc[-1]
            is_high_this_week = _is_at_52week_high(current_price, high_52week)
            
            # Check price from 7 days ago (last week)
            is_high_last_week = False
            if len(hist) >= 7:
                price_7days_ago = hist['Close'].iloc[-7]
                # Recalculate 52-week high as of 7 days ago
                high_52week_then = hist['High'].iloc[:-7].max() if len(hist) > 7 else high_52week
                is_high_last_week = _is_at_52week_high(price_7days_ago, high_52week_then)
            
            return ticker, sector, is_high_this_week, is_high_last_week
            
        except Exception as e:
            logger.debug(f"Error fetching {ticker}: {str(e)}")
            return ticker, sector, False, False
    
    # Use ThreadPoolExecutor for parallel API calls
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_ticker = {
            executor.submit(fetch_single_stock, ticker, sector): (ticker, sector)
            for ticker, sector in ticker_sector_pairs
        }
        
        # Process completed tasks
        completed = 0
        for future in as_completed(future_to_ticker):
            result = future.result()
            results.append(result)
            completed += 1
            
            if completed % 50 == 0:
                logger.info(f"Processed {completed}/{len(ticker_sector_pairs)} stocks...")
    
    logger.info(f"Completed processing {len(results)} stocks")
    return results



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
