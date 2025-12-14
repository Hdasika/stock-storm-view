# Stock Storm View 📈

A production-ready, minimal Dash dashboard for stock market data visualization. Pulls real-time data from **Yahoo Finance** and **Finviz**, deployable to **Heroku Basic** with zero paid add-ons.

---

## What This App Does

Stock Storm View provides a clean, single-page dashboard to track stock/index trends. Enter any ticker (SPY, QQQ, ^GSPC, etc.), select a time range, and view:
- **Yahoo Finance**: Historical price charts with MA(20) and MA(50) overlays
- **Finviz**: Snapshot metrics and performance data (1W/1M/3M/6M/1Y returns)

All data is cached in-memory (15-min TTL by default) to minimize API calls and stay within Heroku Basic's resource limits.

---

## Repo Structure

```
stock_storm_view/
├── app.py                      # Main Dash application + callbacks
├── requirements.txt            # Python dependencies
├── runtime.txt                 # Heroku Python version
├── Procfile                    # Heroku process configuration
├── .gitignore                  # Git ignore patterns
├── services/
│   └── cache.py               # In-memory TTL cache (cachetools)
├── adapters/
│   ├── yahoo_adapter.py       # Yahoo Finance data fetcher
│   └── finviz_adapter.py      # Finviz web scraper
└── README.md                   # This file
```

---

## Local Setup

### Prerequisites
- Python 3.11+ installed
- `pip` and `venv` available

### Installation & Run

```bash
# 1. Clone or navigate to the repo
cd stock_storm_view

# 2. Create virtual environment
python3 -m venv venv

# 3. Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the app
python app.py

# 6. Open browser
# Navigate to: http://localhost:8050
```

### Common Issues

| Issue | Solution |
|-------|----------|
| **Port 8050 already in use** | Change port: `PORT=8051 python app.py` |
| **Module not found** | Ensure venv is activated and deps installed |
| **Yahoo Finance timeout** | Increase `CACHE_TTL_SECONDS` to reduce API calls |
| **Finviz blocked** | See Troubleshooting section below |

---

## Heroku Deployment

### Prerequisites
- Heroku account (free tier works)
- [Heroku CLI](https://devcenter.heroku.com/articles/heroku-cli) installed

### Deployment Steps

```bash
# 1. Login to Heroku
heroku login

# 2. Create a new Heroku app
heroku create your-app-name
# Example: heroku create stock-storm-view-demo

# 3. (Optional) Configure cache TTL
heroku config:set CACHE_TTL_SECONDS=900

# 4. Initialize git (if not already done)
git init
git add .
git commit -m "Initial commit"

# 5. Deploy to Heroku
git push heroku main
# If your branch is 'master': git push heroku master

# 6. Scale the web dyno
heroku ps:scale web=1

# 7. View logs (optional, useful for debugging)
heroku logs --tail

# 8. Open the app in browser
heroku open
```

### Post-Deployment

- **Monitor logs**: `heroku logs --tail`
- **Restart dyno**: `heroku restart`
- **Check dyno status**: `heroku ps`

---

## How Caching Works

### Overview
The app uses **in-memory TTL caching** (via `cachetools`) to reduce redundant API calls:
- **Cache key**: `(source, ticker, period)` → e.g., `yahoo_SPY_1Y`, `finviz_QQQ`
- **TTL**: Configurable via `CACHE_TTL_SECONDS` (default: 900s / 15 min)
- **Max size**: 128 entries (configurable via `CACHE_MAX_SIZE`)

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `CACHE_TTL_SECONDS` | `900` | Cache entry lifetime (seconds) |
| `CACHE_MAX_SIZE` | `128` | Maximum cached entries |
| `PORT` | `8050` | Server port (Heroku sets this automatically) |
| `DEBUG` | `False` | Enable Dash debug mode (local dev only) |

### Setting Variables

**Local:**
```bash
export CACHE_TTL_SECONDS=1800
python app.py
```

**Heroku:**
```bash
heroku config:set CACHE_TTL_SECONDS=1800
```

### Important Notes
- **Dyno restarts clear cache** (expected behavior on Heroku)
- Cache is **per-dyno** (not shared across multiple dynos)
- UI shows "CACHED" or "FRESH" badge for each data source

---

## Adding a New Data Source Adapter

Follow these steps to integrate a new data provider (e.g., Alpha Vantage, Polygon.io):

### 1. Create Adapter File
```bash
touch adapters/new_source_adapter.py
```

### 2. Implement Fetch Function
```python
# adapters/new_source_adapter.py
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def fetch_data(ticker: str, **kwargs) -> dict:
    """
    Fetch data from new source.
    
    Returns:
        dict with keys: 'data', 'timestamp', 'status', 'error'
    """
    try:
        # Your API call here
        result = your_api_call(ticker)
        
        return {
            "data": result,
            "timestamp": datetime.now().isoformat(),
            "status": "success",
            "error": None
        }
    except Exception as e:
        logger.error(f"Fetch failed: {str(e)}")
        return {
            "data": None,
            "timestamp": datetime.now().isoformat(),
            "status": "error",
            "error": str(e)
        }
```

### 3. Import in `app.py`
```python
from adapters.new_source_adapter import fetch_data as fetch_new_source
```

### 4. Add to Dashboard Callback
```python
# In update_dashboard callback
new_source_key = f"newsource_{ticker}"
new_result, new_cached = get_or_set(
    new_source_key,
    lambda: fetch_new_source(ticker)
)
```

### 5. Create UI Component
```python
def _build_new_source_display(result: dict):
    if result['status'] == 'error':
        return dbc.Alert(result['error'], color="warning")
    # Build your UI here
    return html.Div([...])
```

### 6. Update Layout
Add a new card/panel in `app.layout` and wire it to the callback output.

---

## Troubleshooting

### Finviz Blocked / HTML Changed

**Symptoms:**
- "Unable to parse Finviz data" warning
- Empty Finviz panel

**Solutions:**
1. **Check if Finviz changed their HTML structure:**
   - Inspect `adapters/finviz_adapter.py`
   - Update CSS selectors in `_parse_metrics()` and `_parse_performance()`

2. **Update User-Agent header:**
   ```python
   # In finviz_adapter.py
   HEADERS = {
       'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) ...'
   }
   ```

3. **Increase timeout/retries:**
   ```python
   TIMEOUT = 10
   MAX_RETRIES = 3
   ```

4. **Test locally:**
   ```bash
   python -c "from adapters.finviz_adapter import fetch_snapshot; print(fetch_snapshot('SPY'))"
   ```

### Yahoo Finance Rate Limits

**Symptoms:**
- Frequent "Failed to fetch data" errors
- Slow chart loading

**Solutions:**
1. **Increase cache TTL:**
   ```bash
   heroku config:set CACHE_TTL_SECONDS=1800  # 30 min
   ```

2. **Reduce concurrent requests:**
   - Avoid rapid ticker changes
   - Use quick-select buttons instead of typing

### Dyno Restarts / Cache Loss

**Expected Behavior:**
- Heroku restarts dynos ~daily (or on deploy)
- In-memory cache is wiped on restart
- First request after restart will be slower (cache miss)

**Not a bug** - this is inherent to in-memory caching on ephemeral dynos.

### App Not Loading on Heroku

**Checklist:**
1. **Check logs:** `heroku logs --tail`
2. **Verify dyno is running:** `heroku ps`
3. **Ensure `Procfile` is correct:**
   ```
   web: gunicorn app:server --preload --timeout 120
   ```
4. **Check `runtime.txt`:**
   ```
   python-3.11.7
   ```
5. **Verify dependencies installed:**
   ```bash
   heroku run pip list
   ```

### Local Development Issues

| Issue | Fix |
|-------|-----|
| **Import errors** | Activate venv: `source venv/bin/activate` |
| **Dash not updating** | Hard refresh browser (Ctrl+Shift+R) |
| **Port conflict** | `PORT=8051 python app.py` |
| **Slow startup** | Normal on first run (downloads data) |

---

## Performance Tips

1. **Increase cache TTL** for less volatile tickers (e.g., indices)
2. **Limit period to 1Y or less** for faster Yahoo Finance queries
3. **Use quick-select buttons** to leverage cached data
4. **Monitor Heroku metrics**: `heroku logs --tail | grep "Cache"`

---

## Tech Stack

- **Framework**: Dash 2.18 + Dash Bootstrap Components
- **Data Sources**: yfinance, requests + BeautifulSoup4
- **Caching**: cachetools (in-memory TTL)
- **Deployment**: Gunicorn on Heroku Basic
- **Python**: 3.11.7

---

## License

MIT License - feel free to modify and extend!

---

## Support

For issues or questions:
1. Check logs: `heroku logs --tail` (Heroku) or terminal output (local)
2. Review Troubleshooting section above
3. Inspect adapter code for API-specific issues

**Happy trading! 📊🚀**
