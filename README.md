# 📈 Stock Storm View

A production-ready Dash application for analyzing stock market data with real-time insights and momentum tracking.

## 🚀 Features

### 1. **Dashboard** (Home Page)
- Real-time stock price charts from Yahoo Finance
- Finviz snapshot integration
- Multiple timeframe analysis (1M, 3M, 6M, 1Y, 5Y)
- Interactive Plotly charts

### 2. **52 Week Highs by Sector**
- Tracks S&P 500 stocks hitting 52-week highs
- Sector-by-sector breakdown
- Week-over-week comparison
- Parallel processing for fast data fetching (503 stocks in <1 minute)
- Downloadable reports (JSON & HTML)
- Complete transparency: see all 503 stocks analyzed

### 3. **🎯 Stock Magic** (Momentum Analysis)
- Analyzes stock picks from Stockbee Momentum 50
- Performance tracking before/after pick date
- Event-aligned charts (normalized to pick date)
- Before vs After comparison
- Configurable N-days window (1, 3, 5, 10, 20 days)
- Ticker filtering
- Auto-syncs with Google Sheets

## 📊 Data Sources

- **Yahoo Finance** (yfinance): Historical prices, 52-week highs
- **Finviz**: Market snapshots
- **Stockbee Momentum 50**: Google Sheets integration for stock picks

## 🛠️ Tech Stack

- **Framework**: Dash + Dash Bootstrap Components
- **Data**: pandas, yfinance
- **Charts**: Plotly
- **Caching**: TTL cache (15-minute expiry)
- **Deployment**: Heroku-ready

## 📁 Project Structure

```
stock_storm_view/
├── app.py                      # Main application
├── pages/
│   ├── sector_highs.py        # 52-week highs page
│   └── stock_magic.py         # Momentum analysis page
├── adapters/
│   ├── yahoo_adapter.py       # Yahoo Finance integration
│   ├── finviz_adapter.py      # Finviz integration
│   └── sector_highs_adapter.py # S&P 500 sector analysis
├── services/
│   └── cache.py               # TTL caching service
├── data/
│   ├── stock_list/
│   │   └── sp500.csv          # S&P 500 stock list
│   ├── stock_picks.csv        # Momentum picks (auto-updated)
│   └── sector_cache.json      # Sector info cache
├── parse_momentum_sheet.py    # Google Sheets parser
└── requirements.txt           # Python dependencies
```

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd stock_storm_view

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running Locally

```bash
# Activate virtual environment
source .venv/bin/activate

# Run the app
python3 app.py

# Visit in browser
http://localhost:8050
```

### Updating Stock Picks

The Stock Magic page uses data from the Stockbee Momentum 50 Google Sheet. To update:

```bash
# Run the parser script
python3 parse_momentum_sheet.py

# This will:
# 1. Fetch latest data from Google Sheets
# 2. Filter to November 2025 onwards
# 3. Keep picks at least 10 days old (for analysis)
# 4. Update data/stock_picks.csv
```

## 📊 Stock Magic Usage

### Understanding the Analysis

**Pick Date**: Date when stock was added to momentum list  
**N-Days Window**: Trading days before/after to analyze  
**Before→Pick**: Performance leading up to pick  
**Pick→After**: Performance after pick (follow-through)

### Controls

- **N-Days Window**: Select 1, 3, 5, 10, or 20 trading days
- **Ticker Filter**: Filter to specific stocks
- **Refresh**: Reload data from CSV

### Charts

1. **Event-Aligned Chart**
   - All stocks normalized to 100 at pick date
   - Shows ±N trading days around pick
   - Compare momentum patterns

2. **Before vs After Chart**
   - Red bars: Performance before pick
   - Blue bars: Performance after pick
   - Evaluate timing effectiveness

## 🎯 52 Week Highs Features

### Data Coverage
- **503 S&P 500 stocks** analyzed
- Parallel processing (20 workers)
- Sector caching (30-day expiry)
- Page data caching (15-minute TTL)

### Downloads
- **JSON**: Structured data with metadata
- **HTML**: Standalone report with charts

### Transparency
- See all 503 stocks analyzed
- View stocks at highs by sector
- Expandable stock lists

## ⚙️ Configuration

### Cache Settings

Edit `services/cache.py`:
```python
DEFAULT_TTL = 900  # 15 minutes
MAX_SIZE = 128     # Max cache entries
```

### Stock Picks Filter

Edit `pages/stock_magic.py`:
```python
FILTER_START_DATE = datetime(2025, 11, 1)  # Start date for picks
```

### Sector Cache

Edit `adapters/sector_highs_adapter.py`:
```python
SECTOR_CACHE_DAYS = 30  # Days before sector cache expires
```

## 🚀 Deployment (Heroku)

### Prerequisites
- Heroku account
- Heroku CLI installed

### Deploy

```bash
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Deploy
git push heroku main

# Open app
heroku open
```

### Environment Variables

No environment variables required - all data sources are public.

## 📝 Key Files

### `parse_momentum_sheet.py`
Fetches and parses Stockbee Momentum 50 data from Google Sheets.

**Usage:**
```bash
python3 parse_momentum_sheet.py
```

**Output:** Updates `data/stock_picks.csv` with latest picks

### `data/stock_picks.csv`
Format:
```csv
pick_date,ticker,source,notes
2025-12-04,SMX,momentum50,Stockbee Momentum 50
```

### `data/stock_list/sp500.csv`
Complete S&P 500 stock list with company info.

## 🔧 Troubleshooting

### "No data showing on Stock Magic"
- Ensure picks are at least 10 days old (run `parse_momentum_sheet.py`)
- Check `data/stock_picks.csv` has valid dates
- Verify dates are not in the future

### "Rate limited by Yahoo Finance"
- Reduce number of picks in CSV (limit to 100)
- Increase cache TTL
- Wait a few minutes between refreshes

### "52 Week Highs taking too long"
- Check cache is working (look for "Cache HIT" in logs)
- Sector cache should reduce API calls
- First load takes ~1 minute, subsequent loads <5 seconds

## 📊 Performance

- **52 Week Highs**: <1 minute first load, <5s cached
- **Stock Magic**: ~10-30s depending on picks
- **Dashboard**: <2s per ticker

## 🎨 Customization

### Add New Page

1. Create `pages/your_page.py`
2. Add `get_layout()` function
3. Update `app.py`:
   ```python
   from pages import your_page
   
   # Add to navigation
   dbc.NavItem(dbc.NavLink("Your Page", href="/your-page"))
   
   # Add routing
   if pathname == '/your-page':
       return your_page.get_layout(), "Your Page Title"
   ```

### Modify Charts

Charts use Plotly. Edit in respective page files:
```python
fig = go.Figure()
fig.add_trace(go.Scatter(...))
fig.update_layout(...)
```

## 📚 Dependencies

Key packages:
- `dash` - Web framework
- `dash-bootstrap-components` - UI components
- `plotly` - Interactive charts
- `pandas` - Data manipulation
- `yfinance` - Yahoo Finance API
- `beautifulsoup4` - Finviz scraping
- `cachetools` - TTL caching

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Test locally
5. Submit pull request

## 📄 License

MIT License - feel free to use for personal or commercial projects.

## 🔗 Links

- **Stockbee Momentum 50**: [Google Sheet](https://docs.google.com/spreadsheets/d/1xjbe9SF0HsxwY_Uy3NC2tT92BqK0nhArUaYU16Q0p9M/edit?gid=648407346)
- **Yahoo Finance**: [yfinance docs](https://pypi.org/project/yfinance/)
- **Dash**: [plotly.com/dash](https://plotly.com/dash/)

## 💡 Tips

1. **Cache Management**: Clear cache by restarting app
2. **Data Updates**: Run `parse_momentum_sheet.py` weekly
3. **Performance**: Keep picks under 100 for best performance
4. **Monitoring**: Check `app.log` for errors

## 🎯 Roadmap

- [ ] Add more momentum indicators
- [ ] Export to Excel
- [ ] Email alerts for new picks
- [ ] Backtesting framework
- [ ] Portfolio tracking

---

**Built with ❤️ for stock market analysis**
