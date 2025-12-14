"""
Finviz adapter using requests + BeautifulSoup4.
Scrapes snapshot data with defensive parsing and graceful fallbacks.
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import logging
import time

logger = logging.getLogger(__name__)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

TIMEOUT = 8
MAX_RETRIES = 2


def fetch_snapshot(ticker: str) -> dict:
    """
    Fetch Finviz snapshot data for a ticker.
    
    Args:
        ticker: Stock ticker symbol (e.g., 'SPY')
    
    Returns:
        dict with keys: 'metrics', 'performance', 'timestamp', 'status', 'error'
    """
    # Remove ^ prefix for index symbols (Finviz doesn't use it)
    clean_ticker = ticker.replace('^', '')
    url = f"https://finviz.com/quote.ashx?t={clean_ticker}"
    
    for attempt in range(MAX_RETRIES):
        try:
            logger.info(f"Fetching Finviz data: {clean_ticker} (attempt {attempt + 1})")
            
            response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Parse key metrics table
            metrics = _parse_metrics(soup)
            
            # Parse performance table
            performance = _parse_performance(soup)
            
            if not metrics and not performance:
                return {
                    "metrics": {},
                    "performance": {},
                    "timestamp": datetime.now().isoformat(),
                    "status": "error",
                    "error": "Unable to parse Finviz data - page structure may have changed"
                }
            
            return {
                "metrics": metrics,
                "performance": performance,
                "timestamp": datetime.now().isoformat(),
                "status": "success",
                "error": None
            }
            
        except requests.exceptions.Timeout:
            logger.warning(f"Finviz timeout for {clean_ticker}, attempt {attempt + 1}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(1)
            continue
            
        except Exception as e:
            logger.error(f"Finviz fetch failed for {clean_ticker}: {str(e)}")
            return {
                "metrics": {},
                "performance": {},
                "timestamp": datetime.now().isoformat(),
                "status": "error",
                "error": f"Failed to fetch Finviz data: {str(e)}"
            }
    
    return {
        "metrics": {},
        "performance": {},
        "timestamp": datetime.now().isoformat(),
        "status": "error",
        "error": "Finviz request timed out after retries"
    }


def _parse_metrics(soup: BeautifulSoup) -> dict:
    """Parse key metrics from Finviz snapshot table."""
    metrics = {}
    
    try:
        # Finviz uses a table with class 'snapshot-table2'
        table = soup.find('table', {'class': 'snapshot-table2'})
        if not table:
            return metrics
        
        rows = table.find_all('tr')
        for row in rows:
            cells = row.find_all('td')
            for i in range(0, len(cells), 2):
                if i + 1 < len(cells):
                    key = cells[i].get_text(strip=True)
                    value = cells[i + 1].get_text(strip=True)
                    metrics[key] = value
        
    except Exception as e:
        logger.warning(f"Failed to parse Finviz metrics: {str(e)}")
    
    return metrics


def _parse_performance(soup: BeautifulSoup) -> dict:
    """Parse performance data from Finviz."""
    performance = {}
    
    try:
        # Look for performance table
        table = soup.find('table', {'class': 'snapshot-table2'})
        if not table:
            return performance
        
        # Extract performance metrics (Week, Month, Quarter, Half, Year, YTD)
        perf_labels = ['Week', 'Month', 'Quarter', 'Half', 'Year', 'YTD']
        
        rows = table.find_all('tr')
        for row in rows:
            cells = row.find_all('td')
            for i in range(0, len(cells), 2):
                if i + 1 < len(cells):
                    key = cells[i].get_text(strip=True)
                    value = cells[i + 1].get_text(strip=True)
                    
                    # Check if this is a performance metric
                    if any(label in key for label in ['Perf Week', 'Perf Month', 'Perf Quarter', 
                                                       'Perf Half', 'Perf Year', 'YTD']):
                        # Clean up the key
                        clean_key = key.replace('Perf ', '')
                        performance[clean_key] = value
        
    except Exception as e:
        logger.warning(f"Failed to parse Finviz performance: {str(e)}")
    
    return performance
