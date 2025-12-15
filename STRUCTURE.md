# 📁 Repository Structure

## Essential Files

```
stock_storm_view/
├── 📄 app.py                          # Main Dash application
├── 📄 parse_momentum_sheet.py         # Google Sheets data parser
├── 📄 requirements.txt                # Python dependencies
├── 📄 runtime.txt                     # Python version for Heroku
├── 📄 README.md                       # Main documentation
├── 📄 HEROKU_DEPLOYMENT.md            # Deployment guide
│
├── 📁 pages/                          # Dash pages
│   ├── __init__.py
│   ├── sector_highs.py               # 52-week highs analysis
│   └── stock_magic.py                # Momentum picks analysis
│
├── 📁 adapters/                       # Data source integrations
│   ├── yahoo_adapter.py              # Yahoo Finance API
│   ├── finviz_adapter.py             # Finviz scraper
│   └── sector_highs_adapter.py       # S&P 500 sector analysis
│
├── 📁 services/                       # Utility services
│   └── cache.py                      # TTL caching
│
└── 📁 data/                           # Data files
    ├── stock_picks.csv               # Momentum picks (auto-updated)
    └── stock_list/
        ├── sp500.csv                 # S&P 500 list (503 stocks)
        ├── nasdaq_us_stocks_list.csv # NASDAQ stocks
        ├── nyse_us_stocks_list.csv   # NYSE stocks
        └── sector_cache.json         # Cached sector info
```

## Quick Commands

### Run Locally
```bash
source .venv/bin/activate
python3 app.py
# Visit: http://localhost:8050
```

### Update Stock Picks
```bash
python3 parse_momentum_sheet.py
```

### Deploy to Heroku
```bash
git push heroku main
```

## Key Features by Page

### 🏠 Dashboard
- Real-time stock charts
- Finviz snapshots
- Multiple timeframes

### 📊 52 Week Highs by Sector
- 503 S&P 500 stocks analyzed
- Sector breakdown
- JSON/HTML downloads
- Full transparency

### 🎯 Stock Magic
- Momentum pick analysis
- Before/After performance
- Event-aligned charts
- Google Sheets integration

## Data Flow

```
Google Sheets (Stockbee Momentum 50)
    ↓
parse_momentum_sheet.py
    ↓
data/stock_picks.csv
    ↓
Stock Magic Page
    ↓
Yahoo Finance API
    ↓
Performance Analysis
```

## Caching Strategy

1. **Sector Cache** (30 days)
   - File: `data/stock_list/sector_cache.json`
   - Reduces API calls for sector info

2. **Page Data Cache** (15 minutes)
   - In-memory TTL cache
   - Fast subsequent page loads

3. **Yahoo Finance Cache** (15 minutes)
   - Per-ticker, per-timeframe
   - Automatic expiry

## Performance

- **First Load**: ~1 minute (503 stocks)
- **Cached Load**: <5 seconds
- **Stock Magic**: 10-30 seconds (100 picks)

## Maintenance

### Weekly
- Run `parse_momentum_sheet.py` to update picks

### Monthly
- Review and clean old logs
- Check cache sizes

### As Needed
- Update S&P 500 list if composition changes
- Adjust cache TTL if needed

---

**All essential files are in place. Ready for development and deployment!** ✅
