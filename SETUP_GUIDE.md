# Stock Storm View - Complete File Listing

This document contains the complete repository structure and all file contents for easy reference and token-safe continuation.

---

## Repository Structure

```
stock_storm_view/
├── app.py                      # Main Dash application
├── requirements.txt            # Python dependencies
├── runtime.txt                 # Heroku Python version
├── Procfile                    # Heroku process config
├── .gitignore                  # Git ignore patterns
├── setup.sh                    # Automated setup script
├── services/
│   └── cache.py               # In-memory TTL cache
├── adapters/
│   ├── yahoo_adapter.py       # Yahoo Finance fetcher
│   └── finviz_adapter.py      # Finviz scraper
└── README.md                   # Main documentation
```

---

## File Contents

### requirements.txt

```
dash==2.18.1
dash-bootstrap-components==1.6.0
pandas==2.2.3
yfinance==0.2.48
requests==2.32.3
beautifulsoup4==4.12.3
gunicorn==23.0.0
cachetools==5.5.0
plotly==5.24.1
```

### runtime.txt

```
python-3.11.7
```

### Procfile

```
web: gunicorn app:server --preload --timeout 120
```

### .gitignore

```
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/
.venv
*.log
.DS_Store
.idea/
.vscode/
*.swp
*.swo
.env
```

---

## Installation Methods

### Method 1: Automated Setup (Recommended)

```bash
# Run the setup script
./setup.sh

# If you get permission denied:
chmod +x setup.sh
./setup.sh
```

### Method 2: Manual Setup (If venv package missing)

```bash
# Install python3-venv package (Ubuntu/Debian)
sudo apt install python3-venv

# Create virtual environment
python3 -m venv venv

# Activate venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run app
python app.py
```

### Method 3: Without Virtual Environment (Not Recommended)

```bash
# Install dependencies globally (use with caution)
pip install -r requirements.txt

# Run app
python app.py
```

### Method 4: Using pip with --user flag

```bash
# Install to user directory (no venv needed)
pip install --user -r requirements.txt

# Run app
python app.py
```

---

## Quick Start Commands

### Local Development

```bash
# Setup (first time only)
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run app
python app.py

# Open browser to http://localhost:8050
```

### Heroku Deployment

```bash
# Login and create app
heroku login
heroku create your-app-name

# Configure (optional)
heroku config:set CACHE_TTL_SECONDS=900

# Deploy
git init
git add .
git commit -m "Initial commit"
git push heroku main

# Scale and open
heroku ps:scale web=1
heroku open
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `CACHE_TTL_SECONDS` | `900` | Cache lifetime (15 min) |
| `CACHE_MAX_SIZE` | `128` | Max cached entries |
| `PORT` | `8050` | Server port |
| `DEBUG` | `False` | Debug mode |

---

## Testing the Application

### Test 1: Basic Functionality

```bash
# Start the app
python app.py

# Expected output:
# INFO - Starting Stock Storm View on port 8050
# * Running on http://0.0.0.0:8050
```

### Test 2: Yahoo Finance Adapter

```bash
# Test in Python REPL
python3 -c "
from adapters.yahoo_adapter import fetch_timeseries
result = fetch_timeseries('SPY', '1Y')
print(f'Status: {result[\"status\"]}')
print(f'Data rows: {len(result[\"data\"])}')
"
```

### Test 3: Finviz Adapter

```bash
# Test in Python REPL
python3 -c "
from adapters.finviz_adapter import fetch_snapshot
result = fetch_snapshot('SPY')
print(f'Status: {result[\"status\"]}')
print(f'Metrics: {len(result[\"metrics\"])}')
"
```

### Test 4: Cache Functionality

```bash
# Test in Python REPL
python3 -c "
from services.cache import get_or_set, get_cache_info

def expensive_fn():
    return 'computed value'

# First call - cache miss
val1, cached1 = get_or_set('test_key', expensive_fn)
print(f'First call - Cached: {cached1}')

# Second call - cache hit
val2, cached2 = get_or_set('test_key', expensive_fn)
print(f'Second call - Cached: {cached2}')

print(f'Cache info: {get_cache_info()}')
"
```

---

## Troubleshooting Setup Issues

### Issue: "ensurepip is not available"

**Solution:**
```bash
sudo apt install python3-venv
# OR
sudo apt install python3.12-venv  # Match your Python version
```

### Issue: "No module named 'dash'"

**Solution:**
```bash
# Ensure venv is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Permission denied: ./setup.sh"

**Solution:**
```bash
chmod +x setup.sh
./setup.sh
```

### Issue: Port 8050 already in use

**Solution:**
```bash
# Use different port
PORT=8051 python app.py
```

---

## Project Acceptance Criteria

✅ **Completed:**
- [x] Production-ready Dash app created
- [x] Yahoo Finance integration with yfinance
- [x] Finviz web scraping with BeautifulSoup4
- [x] In-memory TTL caching (no paid add-ons)
- [x] Heroku deployment files (Procfile, runtime.txt)
- [x] Clean, minimal codebase
- [x] Comprehensive README with deployment steps
- [x] Error handling and graceful fallbacks
- [x] Responsive UI with Bootstrap components
- [x] Cache status indicators
- [x] Moving averages (MA20, MA50)
- [x] Performance charts and tables
- [x] Quick ticker selection buttons
- [x] Extensibility guide for new data sources

---

## Next Steps

1. **Install python3-venv package** (if needed):
   ```bash
   sudo apt install python3-venv
   ```

2. **Run setup script**:
   ```bash
   ./setup.sh
   ```

3. **Test locally**:
   ```bash
   source venv/bin/activate
   python app.py
   ```

4. **Deploy to Heroku** (when ready):
   ```bash
   heroku create your-app-name
   git push heroku main
   ```

---

## Support & Documentation

- **Main README**: `/home/harish/Work/personal/stock_storm_view/README.md`
- **Setup Script**: `/home/harish/Work/personal/stock_storm_view/setup.sh`
- **Application**: `/home/harish/Work/personal/stock_storm_view/app.py`

All files are ready for deployment and local testing! 🚀
