#!/bin/bash
# Monitor the Dash app logs in real-time
# This will show you what happens when you refresh the browser

echo "=========================================="
echo "MONITORING DASH APP LOGS"
echo "=========================================="
echo ""
echo "App is running on: http://localhost:8050/sector-highs"
echo ""
echo "Instructions:"
echo "1. Keep this terminal open"
echo "2. Refresh your browser at http://localhost:8050/sector-highs"
echo "3. Watch the logs below to see the API calls"
echo ""
echo "Looking for patterns like:"
echo "  - 'Loaded X tickers from CSV'"
echo "  - 'Using cached sector information'"
echo "  - 'Processing X stocks in parallel'"
echo "  - 'Processed 50/503 stocks...'"
echo ""
echo "=========================================="
echo "LOGS START HERE:"
echo "=========================================="
echo ""

# Find the app process
APP_PID=$(ps aux | grep "python3 app.py" | grep -v grep | awk '{print $2}')

if [ -z "$APP_PID" ]; then
    echo "ERROR: App is not running!"
    exit 1
fi

echo "Monitoring process $APP_PID..."
echo ""

# Try to read from the process's stdout/stderr
# This might not work if the process is in a different terminal
# Alternative: we'll restart the app with logging to a file

echo "Note: If you don't see logs appearing, the app might need to be restarted with logging enabled."
echo ""
echo "To see logs, you can:"
echo "1. Check the terminal where you ran 'python3 app.py'"
echo "2. Or restart the app with: .venv/bin/python3 app.py 2>&1 | tee app.log"
echo ""
echo "Waiting for activity... (refresh your browser now)"
echo ""

# Monitor system logs for Python activity
journalctl -f --since "1 minute ago" | grep -i "python\|dash\|sector" &
JOURNAL_PID=$!

# Wait for user to press Ctrl+C
trap "kill $JOURNAL_PID 2>/dev/null; exit" INT TERM

wait
