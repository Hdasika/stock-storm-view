"""
Stock Magic Page
Analyzes stock picks performance before and after pick date.
"""
import pandas as pd
import plotly.graph_objs as go
from plotly.subplots import make_subplots
from dash import dcc, html, callback, Output, Input, State
import dash_bootstrap_components as dbc
from datetime import datetime, timedelta
from pathlib import Path
import logging

from services.cache import get_or_set
from adapters.yahoo_adapter import fetch_timeseries

logger = logging.getLogger(__name__)

# Path to stock picks CSV
PICKS_CSV_PATH = Path(__file__).parent.parent / "data" / "stock_picks.csv"

# Filter date (only picks from this date onwards)
FILTER_START_DATE = datetime(2024, 11, 1)


def load_stock_picks():
    """
    Load stock picks from CSV file.
    
    Returns:
        pd.DataFrame: DataFrame with picks, or empty DataFrame if file not found
    """
    try:
        if not PICKS_CSV_PATH.exists():
            logger.warning(f"Stock picks file not found: {PICKS_CSV_PATH}")
            return pd.DataFrame(columns=['pick_date', 'ticker', 'source', 'notes'])
        
        df = pd.read_csv(PICKS_CSV_PATH)
        df['pick_date'] = pd.to_datetime(df['pick_date'])
        
        # Filter picks from 2024-11-01 onwards
        df = df[df['pick_date'] >= FILTER_START_DATE]
        
        logger.info(f"Loaded {len(df)} stock picks from {PICKS_CSV_PATH}")
        return df
        
    except Exception as e:
        logger.error(f"Error loading stock picks: {str(e)}")
        return pd.DataFrame(columns=['pick_date', 'ticker', 'source', 'notes'])


def get_trading_day_close(ticker, target_date, direction='forward'):
    """
    Get close price for a specific date, handling non-trading days.
    
    Args:
        ticker: Stock ticker
        target_date: Target date
        direction: 'forward' to get next trading day, 'backward' for previous
        
    Returns:
        tuple: (actual_date, close_price, was_shifted)
    """
    try:
        # Fetch data around the target date
        start_date = target_date - timedelta(days=10)
        end_date = target_date + timedelta(days=10)
        
        cache_key = f"yahoo_{ticker}_daily_{start_date.date()}_{end_date.date()}"
        result, _ = get_or_set(
            cache_key,
            lambda: fetch_timeseries(ticker, "1M")  # Use 1M to get recent data
        )
        
        if result['status'] == 'error' or result['data'].empty:
            return None, None, False
        
        df = result['data']
        df['Date'] = pd.to_datetime(df['Date'])
        
        # Try exact date first
        exact_match = df[df['Date'].dt.date == target_date.date()]
        if not exact_match.empty:
            return target_date, float(exact_match.iloc[0]['Close']), False
        
        # Find nearest trading day
        if direction == 'forward':
            future = df[df['Date'] > target_date].sort_values('Date')
            if not future.empty:
                actual_date = future.iloc[0]['Date']
                close_price = float(future.iloc[0]['Close'])
                return actual_date, close_price, True
        else:  # backward
            past = df[df['Date'] < target_date].sort_values('Date', ascending=False)
            if not past.empty:
                actual_date = past.iloc[0]['Date']
                close_price = float(past.iloc[0]['Close'])
                return actual_date, close_price, True
        
        return None, None, False
        
    except Exception as e:
        logger.error(f"Error getting trading day close for {ticker}: {str(e)}")
        return None, None, False


def calculate_pick_performance(pick_date, ticker, n_days=5):
    """
    Calculate performance metrics for a stock pick.
    
    Args:
        pick_date: Date of the pick
        ticker: Stock ticker
        n_days: Number of trading days before/after to analyze
        
    Returns:
        dict: Performance metrics or None if insufficient data
    """
    try:
        # Get data for a wider window
        start_date = pick_date - timedelta(days=n_days * 2 + 10)
        end_date = pick_date + timedelta(days=n_days * 2 + 10)
        
        cache_key = f"yahoo_{ticker}_daily_{start_date.date()}_{end_date.date()}_n{n_days}"
        result, _ = get_or_set(
            cache_key,
            lambda: fetch_timeseries(ticker, "3M")
        )
        
        if result['status'] == 'error' or result['data'].empty:
            return None
        
        df = result['data']
        df['Date'] = pd.to_datetime(df['Date'])
        df = df.sort_values('Date')
        
        # Get close on pick date (or next trading day)
        pick_actual_date, close_on_pick, pick_shifted = get_trading_day_close(
            ticker, pick_date, 'forward'
        )
        
        if close_on_pick is None:
            return None
        
        # Find the index of pick date in the dataframe
        pick_idx = df[df['Date'] == pick_actual_date].index
        if len(pick_idx) == 0:
            return None
        pick_idx = pick_idx[0]
        
        # Get N trading days before
        before_idx = max(0, pick_idx - n_days)
        if before_idx >= len(df):
            return None
        close_before = float(df.iloc[before_idx]['Close'])
        date_before = df.iloc[before_idx]['Date']
        
        # Get N trading days after
        after_idx = min(len(df) - 1, pick_idx + n_days)
        if after_idx >= len(df):
            return None
        close_after = float(df.iloc[after_idx]['Close'])
        date_after = df.iloc[after_idx]['Date']
        
        # Calculate percent changes
        pct_before_to_pick = ((close_on_pick - close_before) / close_before) * 100
        pct_pick_to_after = ((close_after - close_on_pick) / close_on_pick) * 100
        
        return {
            'ticker': ticker,
            'pick_date': pick_date,
            'pick_actual_date': pick_actual_date,
            'pick_shifted': pick_shifted,
            'date_before': date_before,
            'date_after': date_after,
            'close_before': close_before,
            'close_on_pick': close_on_pick,
            'close_after': close_after,
            'pct_before_to_pick': pct_before_to_pick,
            'pct_pick_to_after': pct_pick_to_after,
            'n_days': n_days,
            'status': 'success'
        }
        
    except Exception as e:
        logger.error(f"Error calculating performance for {ticker}: {str(e)}")
        return {
            'ticker': ticker,
            'pick_date': pick_date,
            'status': 'insufficient_history',
            'error': str(e)
        }


def create_event_aligned_chart(picks_data, n_days=5):
    """Create event-aligned line chart showing normalized prices around pick date."""
    fig = go.Figure()
    
    for pick in picks_data:
        if pick.get('status') != 'success':
            continue
        
        try:
            ticker = pick['ticker']
            pick_date = pick['pick_actual_date']
            
            # Fetch data
            start_date = pick_date - timedelta(days=n_days * 2 + 10)
            end_date = pick_date + timedelta(days=n_days * 2 + 10)
            
            result, _ = get_or_set(
                f"yahoo_{ticker}_event_{start_date.date()}_{end_date.date()}",
                lambda: fetch_timeseries(ticker, "3M")
            )
            
            if result['status'] == 'error':
                continue
            
            df = result['data']
            df['Date'] = pd.to_datetime(df['Date'])
            df = df.sort_values('Date')
            
            # Find pick date index
            pick_idx = df[df['Date'] == pick_date].index
            if len(pick_idx) == 0:
                continue
            pick_idx = pick_idx[0]
            
            # Get window around pick date
            start_idx = max(0, pick_idx - n_days)
            end_idx = min(len(df), pick_idx + n_days + 1)
            
            window_df = df.iloc[start_idx:end_idx].copy()
            
            # Normalize to 100 at pick date
            pick_close = pick['close_on_pick']
            window_df['Normalized'] = (window_df['Close'] / pick_close) * 100
            
            # Create relative day index
            window_df['DaysFromPick'] = range(-(pick_idx - start_idx), 
                                               len(window_df) - (pick_idx - start_idx))
            
            # Add trace
            fig.add_trace(go.Scatter(
                x=window_df['DaysFromPick'],
                y=window_df['Normalized'],
                mode='lines+markers',
                name=f"{ticker} ({pick['pick_date'].strftime('%m/%d')})",
                hovertemplate=f"{ticker}<br>Day: %{{x}}<br>Price: %{{y:.2f}}<extra></extra>"
            ))
            
        except Exception as e:
            logger.error(f"Error creating event chart for {pick.get('ticker')}: {str(e)}")
            continue
    
    # Add vertical line at pick date
    fig.add_vline(x=0, line_dash="dash", line_color="gray", 
                  annotation_text="Pick Date")
    
    fig.update_layout(
        title=f"Event-Aligned Performance (±{n_days} Trading Days)",
        xaxis_title="Trading Days from Pick Date",
        yaxis_title="Normalized Price (100 = Pick Date)",
        hovermode='x unified',
        template='plotly_white',
        height=500,
        legend=dict(
            orientation='v',
            yanchor='top',
            y=1,
            xanchor='left',
            x=1.02
        )
    )
    
    return fig


def create_before_after_chart(picks_data):
    """Create before vs after bar chart."""
    successful_picks = [p for p in picks_data if p.get('status') == 'success']
    
    if not successful_picks:
        return go.Figure()
    
    tickers = [f"{p['ticker']}\n{p['pick_date'].strftime('%m/%d')}" 
               for p in successful_picks]
    before_pct = [p['pct_before_to_pick'] for p in successful_picks]
    after_pct = [p['pct_pick_to_after'] for p in successful_picks]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=tickers,
        y=before_pct,
        name='Before → Pick',
        marker_color='#FF6B6B',
        text=[f"{v:+.1f}%" for v in before_pct],
        textposition='outside'
    ))
    
    fig.add_trace(go.Bar(
        x=tickers,
        y=after_pct,
        name='Pick → After',
        marker_color='#4ECDC4',
        text=[f"{v:+.1f}%" for v in after_pct],
        textposition='outside'
    ))
    
    fig.update_layout(
        title="Performance Before vs After Pick Date",
        xaxis_title="Stock (Pick Date)",
        yaxis_title="Percent Change (%)",
        barmode='group',
        template='plotly_white',
        height=500,
        hovermode='x unified'
    )
    
    return fig


def get_layout():
    """Return the layout for the stock magic page."""
    # Load picks
    picks_df = load_stock_picks()
    
    if picks_df.empty:
        return [
            dbc.Row([
                dbc.Col([
                    html.H2("🎯 Stock Magic", className="mt-4 mb-4"),
                    dbc.Alert([
                        html.H4("No Stock Picks Found", className="alert-heading"),
                        html.P(f"Please add stock picks to: {PICKS_CSV_PATH}"),
                        html.Hr(),
                        html.P("Format: pick_date,ticker,source,notes", className="mb-0 font-monospace")
                    ], color="warning")
                ])
            ])
        ]
    
    # Get unique tickers for filter
    tickers = sorted(picks_df['ticker'].unique().tolist())
    
    return [
        dbc.Row([
            dbc.Col([
                html.H2("🎯 Stock Magic", className="mt-4 mb-2"),
                html.P(
                    f"Analyze stock pick performance ({len(picks_df)} picks from {FILTER_START_DATE.strftime('%Y-%m-%d')} onwards)",
                    className="text-muted mb-4"
                )
            ])
        ]),
        
        # Controls
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("N-Days Window"),
                                dcc.Dropdown(
                                    id="n-days-dropdown",
                                    options=[
                                        {"label": "1 day", "value": 1},
                                        {"label": "3 days", "value": 3},
                                        {"label": "5 days", "value": 5},
                                        {"label": "10 days", "value": 10},
                                        {"label": "20 days", "value": 20},
                                    ],
                                    value=5,
                                    clearable=False
                                )
                            ], width=12, md=3),
                            
                            dbc.Col([
                                dbc.Label("Filter Tickers"),
                                dcc.Dropdown(
                                    id="ticker-filter",
                                    options=[{"label": t, "value": t} for t in tickers],
                                    value=tickers,  # All selected by default
                                    multi=True,
                                    placeholder="Select tickers..."
                                )
                            ], width=12, md=6),
                            
                            dbc.Col([
                                dbc.Label("Actions"),
                                dbc.Button(
                                    "🔄 Refresh Data",
                                    id="refresh-btn-magic",
                                    color="primary",
                                    className="w-100"
                                )
                            ], width=12, md=3)
                        ])
                    ])
                ], className="mb-4")
            ])
        ]),
        
        # Loading indicator
        dcc.Loading(
            id="loading-magic",
            type="default",
            children=[
                # Summary table
                dbc.Row([
                    dbc.Col([
                        html.H4("📊 Performance Summary", className="mb-3"),
                        html.Div(id="summary-table-magic")
                    ])
                ]),
                
                # Charts
                dbc.Row([
                    dbc.Col([
                        html.H4("📈 Visualizations", className="mt-4 mb-3"),
                        dbc.Tabs([
                            dbc.Tab(
                                dcc.Graph(id="event-chart-magic"),
                                label="Event-Aligned Chart",
                                tab_id="tab-event"
                            ),
                            dbc.Tab(
                                dcc.Graph(id="before-after-chart-magic"),
                                label="Before vs After",
                                tab_id="tab-before-after"
                            ),
                        ], id="chart-tabs", active_tab="tab-event")
                    ])
                ])
            ]
        )
    ]


# Callback to update all outputs
@callback(
    [Output("summary-table-magic", "children"),
     Output("event-chart-magic", "figure"),
     Output("before-after-chart-magic", "figure")],
    [Input("refresh-btn-magic", "n_clicks"),
     Input("n-days-dropdown", "value"),
     Input("ticker-filter", "value")],
    prevent_initial_call=False
)
def update_magic_page(n_clicks, n_days, selected_tickers):
    """Update all components on the page."""
    # Load picks
    picks_df = load_stock_picks()
    
    if picks_df.empty or not selected_tickers:
        empty_fig = go.Figure()
        empty_fig.update_layout(
            title="No data to display",
            template='plotly_white'
        )
        return dbc.Alert("No picks to display", color="info"), empty_fig, empty_fig
    
    # Filter by selected tickers
    picks_df = picks_df[picks_df['ticker'].isin(selected_tickers)]
    
    # Calculate performance for each pick
    picks_data = []
    for _, row in picks_df.iterrows():
        perf = calculate_pick_performance(row['pick_date'], row['ticker'], n_days)
        if perf:
            perf['source'] = row['source']
            perf['notes'] = row['notes']
            picks_data.append(perf)
    
    # Create summary table
    table_rows = []
    for pick in picks_data:
        if pick.get('status') == 'success':
            # Determine row color based on performance
            after_perf = pick['pct_pick_to_after']
            row_class = "table-success" if after_perf > 0 else "table-danger" if after_perf < 0 else ""
            
            shift_indicator = " ⚠️" if pick.get('pick_shifted') else ""
            
            table_rows.append(html.Tr([
                html.Td(pick['pick_date'].strftime('%Y-%m-%d')),
                html.Td(pick['ticker'], className="fw-bold"),
                html.Td(f"${pick['close_before']:.2f}"),
                html.Td(f"${pick['close_on_pick']:.2f}{shift_indicator}"),
                html.Td(f"${pick['close_after']:.2f}"),
                html.Td(f"{pick['pct_before_to_pick']:+.2f}%", 
                       className="text-success" if pick['pct_before_to_pick'] > 0 else "text-danger"),
                html.Td(f"{pick['pct_pick_to_after']:+.2f}%",
                       className="text-success" if pick['pct_pick_to_after'] > 0 else "text-danger"),
                html.Td(pick.get('notes', '')),
            ], className=row_class))
        else:
            table_rows.append(html.Tr([
                html.Td(pick['pick_date'].strftime('%Y-%m-%d')),
                html.Td(pick['ticker'], className="fw-bold"),
                html.Td("—", colSpan=5, className="text-center text-muted"),
                html.Td("Insufficient history", className="text-warning"),
            ]))
    
    summary_table = dbc.Table([
        html.Thead(html.Tr([
            html.Th("Pick Date"),
            html.Th("Ticker"),
            html.Th(f"Close -{n_days}d"),
            html.Th("Close (Pick)"),
            html.Th(f"Close +{n_days}d"),
            html.Th("% Before→Pick"),
            html.Th("% Pick→After"),
            html.Th("Notes"),
        ])),
        html.Tbody(table_rows)
    ], bordered=True, hover=True, responsive=True, striped=True, className="mb-4")
    
    # Create charts
    event_chart = create_event_aligned_chart(picks_data, n_days)
    before_after_chart = create_before_after_chart(picks_data)
    
    return summary_table, event_chart, before_after_chart
