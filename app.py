"""
Stock Storm View - Minimal Dash Dashboard
Production-ready app for Heroku Basic deployment.
"""
import os
import logging
from datetime import datetime

import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import plotly.graph_objs as go

from services.cache import get_or_set, get_cache_info
from adapters.yahoo_adapter import fetch_timeseries
from adapters.finviz_adapter import fetch_snapshot
from pages import sector_highs, stock_magic

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Dash app
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True,
    title="Stock Storm View"
)

# Expose server for gunicorn
server = app.server

# Default tickers
DEFAULT_TICKER = "SPY"
QUICK_TICKERS = ["SPY", "QQQ", "DIA", "IWM", "^GSPC"]
PERIODS = ["1M", "3M", "6M", "1Y", "5Y"]

# App layout
app.layout = dbc.Container([
    dcc.Location(id='url', refresh=False),
    
    # Navigation Bar
    dbc.Row([
        dbc.Col([
            dbc.Nav([
                dbc.NavItem(dbc.NavLink("Dashboard", href="/", id="nav-dashboard", active=True)),
                dbc.NavItem(dbc.NavLink("52 Week Highs by Sector", href="/sector-highs", id="nav-sector-highs")),
                dbc.NavItem(dbc.NavLink("🎯 Stock Magic", href="/stock-magic", id="nav-stock-magic")),
            ], pills=True, className="mb-3 mt-3")
        ])
    ]),
    
    dbc.Row([
        dbc.Col([
            html.H1("📈 Stock Storm View", className="text-center mb-4"),
            html.P("Real-time market data from Yahoo Finance & Finviz", 
                   className="text-center text-muted mb-4", id="page-subtitle")
        ])
    ]),
    
    # Page content (will be replaced based on URL)
    html.Div(id='page-content', children=[]),
    
    # Footer
    dbc.Row([
        dbc.Col([
            html.Hr(),
            html.P(
                f"Cache: {get_cache_info()['ttl_seconds']}s TTL | "
                f"Max {get_cache_info()['max_size']} entries",
                className="text-center text-muted small"
            )
        ])
    ])
], fluid=True)


# Routing callback
@app.callback(
    [Output('page-content', 'children'),
     Output('page-subtitle', 'children')],
    Input('url', 'pathname')
)
def display_page(pathname):
    """Route to different pages based on URL."""
    if pathname == '/sector-highs':
        return sector_highs.get_layout(), "52 Week Highs by Sector Analysis"
    elif pathname == '/stock-magic':
        return stock_magic.get_layout(), "Stock Pick Performance Analysis"
    else:
        # Default dashboard content
        return get_dashboard_layout(), "Real-time market data from Yahoo Finance & Finviz"


# Navigation active state callback
@app.callback(
    [Output('nav-dashboard', 'active'),
     Output('nav-sector-highs', 'active'),
     Output('nav-stock-magic', 'active')],
    Input('url', 'pathname')
)
def update_nav_active(pathname):
    """Update navigation active state based on current page."""
    if pathname == '/sector-highs':
        return False, True, False
    elif pathname == '/stock-magic':
        return False, False, True
    return True, False, False


def get_dashboard_layout():
    """Return the dashboard page layout."""
    return [
        # Controls
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Ticker Symbol"),
                                dbc.Input(
                                    id="ticker-input",
                                    type="text",
                                    value=DEFAULT_TICKER,
                                    placeholder="Enter ticker (e.g., SPY)",
                                    className="mb-2"
                                )
                            ], width=12, md=4),
                            
                            dbc.Col([
                                dbc.Label("Time Period"),
                                dcc.Dropdown(
                                    id="period-dropdown",
                                    options=[{"label": p, "value": p} for p in PERIODS],
                                    value="1Y",
                                    clearable=False,
                                    className="mb-2"
                                )
                            ], width=12, md=3),
                            
                            dbc.Col([
                                dbc.Label("Quick Select"),
                                dbc.ButtonGroup([
                                    dbc.Button(t, id=f"btn-{t}", size="sm", outline=True, color="primary")
                                    for t in QUICK_TICKERS
                                ], className="d-flex flex-wrap")
                            ], width=12, md=5)
                        ]),
                        
                        dbc.Row([
                            dbc.Col([
                                dbc.Button(
                                    "🔄 Refresh Data",
                                    id="refresh-btn",
                                    color="success",
                                    className="mt-3 w-100"
                                )
                            ], width=12, md=3)
                        ])
                    ])
                ], className="mb-4")
            ])
        ]),
        
        # Status row
        dbc.Row([
            dbc.Col([
                html.Div(id="status-display", className="mb-3")
            ])
        ]),
        
        # Data panels
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader(html.H5("📊 Yahoo Finance - Price Chart")),
                    dbc.CardBody([
                        dcc.Loading(
                            id="loading-yahoo",
                            type="default",
                            children=html.Div(id="yahoo-chart")
                        )
                    ])
                ], className="mb-4")
            ], width=12)
        ]),
        
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader(html.H5("📋 Finviz - Snapshot & Performance")),
                    dbc.CardBody([
                        dcc.Loading(
                            id="loading-finviz",
                            type="default",
                            children=html.Div(id="finviz-snapshot")
                        )
                    ])
                ], className="mb-4")
            ], width=12)
        ]),
    ]


# Callbacks for quick ticker buttons
for ticker in QUICK_TICKERS:
    @app.callback(
        Output("ticker-input", "value", allow_duplicate=True),
        Input(f"btn-{ticker}", "n_clicks"),
        prevent_initial_call=True
    )
    def set_ticker(n_clicks, t=ticker):
        if n_clicks:
            return t
        return dash.no_update


@app.callback(
    [Output("yahoo-chart", "children"),
     Output("finviz-snapshot", "children"),
     Output("status-display", "children")],
    [Input("refresh-btn", "n_clicks"),
     Input("ticker-input", "value"),
     Input("period-dropdown", "value")],
    prevent_initial_call=False
)
def update_dashboard(n_clicks, ticker, period):
    """Main callback to update all dashboard components."""
    if not ticker:
        ticker = DEFAULT_TICKER
    
    ticker = ticker.upper().strip()
    
    # Fetch Yahoo Finance data
    yahoo_key = f"yahoo_{ticker}_{period}"
    yahoo_result, yahoo_cached = get_or_set(
        yahoo_key,
        lambda: fetch_timeseries(ticker, period)
    )
    
    # Fetch Finviz data
    finviz_key = f"finviz_{ticker}"
    finviz_result, finviz_cached = get_or_set(
        finviz_key,
        lambda: fetch_snapshot(ticker)
    )
    
    # Build Yahoo chart
    yahoo_chart = _build_yahoo_chart(yahoo_result, ticker, period)
    
    # Build Finviz snapshot
    finviz_display = _build_finviz_snapshot(finviz_result, ticker)
    
    # Build status display
    status = _build_status(yahoo_result, yahoo_cached, finviz_result, finviz_cached)
    
    return yahoo_chart, finviz_display, status


def _build_yahoo_chart(result: dict, ticker: str, period: str):
    """Build Yahoo Finance chart component."""
    if result['status'] == 'error':
        return dbc.Alert(
            f"⚠️ {result['error']}",
            color="warning"
        )
    
    df = result['data']
    
    if df.empty:
        return dbc.Alert("No data available", color="info")
    
    # Create figure
    fig = go.Figure()
    
    # Add close price
    fig.add_trace(go.Scatter(
        x=df['Date'],
        y=df['Close'],
        mode='lines',
        name='Close',
        line=dict(color='#2E86DE', width=2)
    ))
    
    # Add MA20 if available
    if 'MA20' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['Date'],
            y=df['MA20'],
            mode='lines',
            name='MA(20)',
            line=dict(color='#FF6B6B', width=1, dash='dash')
        ))
    
    # Add MA50 if available
    if 'MA50' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['Date'],
            y=df['MA50'],
            mode='lines',
            name='MA(50)',
            line=dict(color='#4ECDC4', width=1, dash='dot')
        ))
    
    fig.update_layout(
        title=f"{ticker} - {period} Price Chart",
        xaxis_title="Date",
        yaxis_title="Price (USD)",
        hovermode='x unified',
        template='plotly_white',
        height=500
    )
    
    return dcc.Graph(figure=fig)


def _build_finviz_snapshot(result: dict, ticker: str):
    """Build Finviz snapshot component."""
    if result['status'] == 'error':
        return dbc.Alert(
            [
                html.H5("⚠️ Finviz Data Unavailable"),
                html.P(result['error']),
                html.P("This may be due to rate limiting or page structure changes.", 
                       className="small text-muted")
            ],
            color="warning"
        )
    
    metrics = result.get('metrics', {})
    performance = result.get('performance', {})
    
    if not metrics and not performance:
        return dbc.Alert("No Finviz data available", color="info")
    
    components = []
    
    # Key metrics table
    if metrics:
        metric_rows = []
        for key, value in list(metrics.items())[:10]:  # Show first 10 metrics
            metric_rows.append(html.Tr([
                html.Td(key, className="fw-bold"),
                html.Td(value)
            ]))
        
        components.append(html.Div([
            html.H6("Key Metrics", className="mb-3"),
            dbc.Table([
                html.Tbody(metric_rows)
            ], bordered=True, hover=True, size="sm", className="mb-4")
        ]))
    
    # Performance table
    if performance:
        perf_rows = []
        perf_values = []
        
        for key, value in performance.items():
            perf_rows.append(html.Tr([
                html.Td(key, className="fw-bold"),
                html.Td(value, className=_get_perf_class(value))
            ]))
            
            # Extract numeric value for chart
            try:
                numeric_val = float(value.replace('%', '').replace('+', ''))
                perf_values.append({'period': key, 'return': numeric_val})
            except:
                pass
        
        components.append(html.Div([
            html.H6("Performance", className="mb-3"),
            dbc.Table([
                html.Tbody(perf_rows)
            ], bordered=True, hover=True, size="sm", className="mb-4")
        ]))
        
        # Performance bar chart
        if perf_values:
            fig = go.Figure(data=[
                go.Bar(
                    x=[p['period'] for p in perf_values],
                    y=[p['return'] for p in perf_values],
                    marker_color=['green' if p['return'] >= 0 else 'red' for p in perf_values]
                )
            ])
            
            fig.update_layout(
                title=f"{ticker} - Performance Returns (%)",
                xaxis_title="Period",
                yaxis_title="Return (%)",
                template='plotly_white',
                height=300,
                showlegend=False
            )
            
            components.append(dcc.Graph(figure=fig))
    
    return html.Div(components) if components else dbc.Alert("No data to display", color="info")


def _get_perf_class(value: str) -> str:
    """Get CSS class based on performance value."""
    try:
        numeric = float(value.replace('%', '').replace('+', ''))
        if numeric > 0:
            return "text-success"
        elif numeric < 0:
            return "text-danger"
    except:
        pass
    return ""


def _build_status(yahoo_result: dict, yahoo_cached: bool, 
                  finviz_result: dict, finviz_cached: bool):
    """Build status display component."""
    yahoo_time = yahoo_result.get('timestamp', 'N/A')
    finviz_time = finviz_result.get('timestamp', 'N/A')
    
    # Format timestamps
    try:
        yahoo_dt = datetime.fromisoformat(yahoo_time)
        yahoo_display = yahoo_dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        yahoo_display = yahoo_time
    
    try:
        finviz_dt = datetime.fromisoformat(finviz_time)
        finviz_display = finviz_dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        finviz_display = finviz_time
    
    return dbc.Alert([
        html.Div([
            html.Strong("Yahoo Finance: "),
            f"Updated at {yahoo_display} ",
            dbc.Badge("CACHED" if yahoo_cached else "FRESH", 
                     color="info" if yahoo_cached else "success",
                     className="ms-2")
        ], className="mb-2"),
        html.Div([
            html.Strong("Finviz: "),
            f"Updated at {finviz_display} ",
            dbc.Badge("CACHED" if finviz_cached else "FRESH",
                     color="info" if finviz_cached else "success",
                     className="ms-2")
        ])
    ], color="light", className="mb-3")


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8050))
    debug = os.getenv("DEBUG", "False").lower() == "true"
    
    logger.info(f"Starting Stock Storm View on port {port}")
    app.run_server(debug=debug, host="0.0.0.0", port=port)
