#!/usr/bin/env python3
"""
Parse Google Sheets momentum data and create stock picks CSV.
"""
import pandas as pd
import requests
from datetime import datetime

# Google Sheets export URL
SHEET_URL = "https://docs.google.com/spreadsheets/d/1xjbe9SF0HsxwY_Uy3NC2tT92BqK0nhArUaYU16Q0p9M/export?format=csv&gid=648407346"

print("Fetching data from Google Sheets...")
response = requests.get(SHEET_URL)
response.raise_for_status()

# Save raw CSV
with open('momentum_raw.csv', 'w') as f:
    f.write(response.text)

# Read the CSV
df = pd.read_csv('momentum_raw.csv', header=None)

print(f"Data shape: {df.shape}")
print(f"First few columns (dates): {df.iloc[0, :5].tolist()}")

# First row is dates, subsequent rows are tickers
dates_row = df.iloc[0]
ticker_rows = df.iloc[1:]

# Parse into pick_date, ticker format
picks = []

for col_idx in range(len(dates_row)):
    date_str = dates_row[col_idx]
    
    try:
        # Parse date (format: MM/DD/YYYY)
        pick_date = datetime.strptime(date_str, '%m/%d/%Y')
        
        # Get all tickers for this date (from all rows in this column)
        tickers_for_date = ticker_rows.iloc[:, col_idx].dropna().unique()
        
        for ticker in tickers_for_date:
            if ticker and str(ticker).strip():  # Skip empty
                picks.append({
                    'pick_date': pick_date.strftime('%Y-%m-%d'),
                    'ticker': str(ticker).strip(),
                    'source': 'momentum50',
                    'notes': f'Stockbee Momentum 50'
                })
    except Exception as e:
        print(f"Skipping column {col_idx}: {e}")
        continue

# Create DataFrame
picks_df = pd.DataFrame(picks)

# Remove duplicates (same ticker on same date)
picks_df = picks_df.drop_duplicates(subset=['pick_date', 'ticker'])

# Sort by date
picks_df = picks_df.sort_values('pick_date')

print(f"\nTotal picks: {len(picks_df)}")
print(f"Date range: {picks_df['pick_date'].min()} to {picks_df['pick_date'].max()}")
print(f"Unique tickers: {picks_df['ticker'].nunique()}")

# Save to CSV
output_file = 'data/stock_picks.csv'
picks_df.to_csv(output_file, index=False)
print(f"\nSaved to: {output_file}")

# Show sample
print("\nSample picks:")
print(picks_df.head(20))
