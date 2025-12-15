"""
52 Week Highs by Sector Page
Displays a grouped bar chart comparing this week vs last week sector highs.
Now fetches REAL data from Finviz!
"""
import json
from datetime import datetime
import pandas as pd
import plotly.graph_objs as go
from dash import dcc, html, callback, Output, Input
import dash_bootstrap_components as dbc
import logging

from services.cache import get_or_set
from adapters.sector_highs_adapter import fetch_52week_highs_by_sector

logger = logging.getLogger(__name__)

# Hardcoded fallback data (used if API fails)
FALLBACK_SECTOR_DATA = [
    {"sector": "Healthcare", "this_week": 23, "last_week": 22},
    {"sector": "Financial", "this_week": 21, "last_week": 14},
    {"sector": "Technology", "this_week": 17, "last_week": 6},
    {"sector": "Industrials", "this_week": 9, "last_week": 7},
    {"sector": "Energy", "this_week": 9, "last_week": 3},
    {"sector": "Communication Services", "this_week": 8, "last_week": 3},
    {"sector": "ConsumerCyclical", "this_week": 7, "last_week": 6},
    {"sector": "Basic Materials", "this_week": 7, "last_week": 14},
    {"sector": "Consumer Defensive", "this_week": 6, "last_week": 3},
    {"sector": "Utilities", "this_week": 3, "last_week": 7},
    {"sector": "Real Estate", "this_week": 1, "last_week": 6},
]


def get_sector_data():
    """
    Fetch real sector highs data with caching.
    Falls back to hardcoded data if fetch fails.
    
    Returns:
        tuple: (sector_data, is_cached, error_msg, metadata)
    """
    cache_key = "sector_highs_data"
    
    # Try to get from cache or fetch fresh data
    result, cached = get_or_set(
        cache_key,
        lambda: fetch_52week_highs_by_sector()
    )
    
    if result['status'] == 'error' or not result['data']:
        logger.warning(f"Using fallback data due to: {result.get('error')}")
        return FALLBACK_SECTOR_DATA, False, result.get('error'), None
    
    return result['data'], cached, None, result.get('metadata')


def create_sector_chart(data, is_cached=False, error_msg=None):
    """Create the grouped bar chart for sector highs."""
    df = pd.DataFrame(data)
    
    fig = go.Figure()
    
    # Add This Week bars
    fig.add_trace(go.Bar(
        x=df['sector'],
        y=df['this_week'],
        name='This Week',
        marker_color='#2E86DE',
        text=df['this_week'],
        textposition='outside'
    ))
    
    # Add Last Week bars
    fig.add_trace(go.Bar(
        x=df['sector'],
        y=df['last_week'],
        name='Last Week',
        marker_color='#FF6B6B',
        text=df['last_week'],
        textposition='outside'
    ))
    
    # Add subtitle indicating data source
    subtitle = "Real-time data from Finviz"
    if is_cached:
        subtitle += " (Cached)"
    if error_msg:
        subtitle = "Using fallback data (Finviz unavailable)"
    
    fig.update_layout(
        title={
            'text': f'52 Week Highs by Sector<br><sub>{subtitle}</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title='',
        yaxis_title='Count',
        barmode='group',
        template='plotly_white',
        height=600,
        xaxis=dict(
            tickangle=-45,
            tickfont=dict(size=11)
        ),
        legend=dict(
            orientation='h',
            yanchor='top',
            y=-0.2,
            xanchor='center',
            x=0.5
        ),
        margin=dict(b=150, t=100)
    )
    
    return fig


def get_layout():
    """Return the layout for the sector highs page."""
    # Fetch real data
    sector_data, is_cached, error_msg, metadata = get_sector_data()
    
    # Create status badge
    if error_msg:
        status_badge = dbc.Badge("⚠️ Using Fallback Data", color="warning", className="mb-3")
    elif is_cached:
        status_badge = dbc.Badge("📦 Cached Data", color="info", className="mb-3")
    else:
        status_badge = dbc.Badge("✅ Live Data", color="success", className="mb-3")
    
    # Create stock info section
    stock_info_section = []
    if metadata:
        total_processed = metadata.get('total_stocks_processed', 0)
        stocks_list = metadata.get('stocks_processed', [])
        stocks_this_week = metadata.get('stocks_at_high_this_week', {})
        stocks_last_week = metadata.get('stocks_at_high_last_week', {})
        
        # Summary badges
        stock_info_section.append(
            dbc.Row([
                dbc.Col([
                    dbc.Alert([
                        html.H5("📊 Data Coverage", className="alert-heading"),
                        html.Hr(),
                        html.P([
                            html.Strong("Total Stocks Analyzed: "),
                            html.Span(f"{total_processed} stocks", className="badge bg-primary ms-2")
                        ], className="mb-2"),
                        html.P([
                            html.Strong("Source: "),
                            "S&P 500 via yfinance"
                        ], className="mb-2"),
                        html.P([
                            html.Strong("Stocks at 52-Week High This Week: "),
                            html.Span(f"{metadata.get('total_at_high_this_week', 0)}", 
                                     className="badge bg-success ms-2")
                        ], className="mb-0"),
                    ], color="light", className="mb-3")
                ])
            ])
        )
        
        # Collapsible section for all stocks
        stock_info_section.append(
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.H5([
                                html.I(className="bi bi-list-check me-2"),
                                f"All {total_processed} Stocks Analyzed"
                            ], className="mb-0"),
                        ]),
                        dbc.Collapse(
                            dbc.CardBody([
                                html.P(f"Complete list of {total_processed} stocks checked for 52-week highs:", 
                                      className="text-muted mb-3"),
                                html.Div([
                                    dbc.Badge(ticker, color="secondary", className="me-2 mb-2")
                                    for ticker in stocks_list
                                ], style={"maxHeight": "300px", "overflowY": "auto"})
                            ]),
                            id="collapse-all-stocks",
                            is_open=False,
                        ),
                    ], className="mb-3")
                ])
            ])
        )
        
        # Add button to toggle collapse
        stock_info_section.insert(1, 
            dbc.Row([
                dbc.Col([
                    dbc.Button(
                        [html.I(className="bi bi-chevron-down me-2"), 
                         f"Show All {total_processed} Stocks Analyzed"],
                        id="btn-toggle-stocks",
                        color="info",
                        size="sm",
                        outline=True,
                        className="mb-3"
                    )
                ])
            ])
        )
        
        # Stocks at highs by sector
        if stocks_this_week:
            stock_info_section.append(
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader([
                                html.H5([
                                    html.I(className="bi bi-graph-up-arrow me-2"),
                                    "Stocks at 52-Week Highs This Week (by Sector)"
                                ], className="mb-0")
                            ]),
                            dbc.CardBody([
                                html.Div([
                                    html.Div([
                                        html.H6(sector, className="text-primary mb-2"),
                                        html.Div([
                                            dbc.Badge(ticker, color="success", className="me-2 mb-2")
                                            for ticker in tickers
                                        ], className="mb-3")
                                    ]) for sector, tickers in sorted(stocks_this_week.items())
                                ])
                            ])
                        ], className="mb-3")
                    ])
                ])
            )
    
    return [
        # Hidden divs to store data for download
        html.Div(id='sector-data-store', style={'display': 'none'}, 
                 children=json.dumps(sector_data)),
        html.Div(id='metadata-store', style={'display': 'none'},
                 children=json.dumps(metadata) if metadata else "{}"),
        
        # Download components
        dcc.Download(id="download-json"),
        dcc.Download(id="download-html"),
        
        dbc.Row([
            dbc.Col([
                html.H2("52 Week Highs by Sector", className="mt-4 mb-2"),
                html.Div([
                    status_badge,
                    html.P(
                        "Comparison of stocks hitting 52-week highs by sector",
                        className="text-muted mb-3"
                    )
                ])
            ], width=8),
            dbc.Col([
                html.Div([
                    html.Label("Export Data:", className="fw-bold mb-2"),
                    dbc.ButtonGroup([
                        dbc.Button(
                            [html.I(className="bi bi-download me-2"), "JSON"],
                            id="btn-download-json",
                            color="primary",
                            size="sm",
                            outline=True
                        ),
                        dbc.Button(
                            [html.I(className="bi bi-file-earmark-code me-2"), "HTML"],
                            id="btn-download-html",
                            color="primary",
                            size="sm",
                            outline=True
                        ),
                    ], className="w-100")
                ], className="mt-4")
            ], width=4)
        ]),
        
        # Stock information section
        *stock_info_section,
        
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        dcc.Graph(
                            id='sector-chart',
                            figure=create_sector_chart(sector_data, is_cached, error_msg),
                            config={'displayModeBar': False}
                        )
                    ])
                ])
            ])
        ])
    ]


# Callback to toggle stock list
@callback(
    [Output("collapse-all-stocks", "is_open"),
     Output("btn-toggle-stocks", "children")],
    Input("btn-toggle-stocks", "n_clicks"),
    prevent_initial_call=True
)
def toggle_stocks_list(n_clicks):
    """Toggle the visibility of the all stocks list."""
    if n_clicks and n_clicks % 2 == 1:
        return True, [html.I(className="bi bi-chevron-up me-2"), "Hide Stock List"]
    return False, [html.I(className="bi bi-chevron-down me-2"), "Show All Stocks Analyzed"]



# Callback for JSON download
@callback(
    Output("download-json", "data"),
    Input("btn-download-json", "n_clicks"),
    Input("sector-data-store", "children"),
    prevent_initial_call=True
)
def download_json(n_clicks, data_json):
    """Download sector data as JSON."""
    if n_clicks:
        data = json.loads(data_json)
        
        # Create comprehensive JSON with metadata
        export_data = {
            "exported_at": datetime.now().isoformat(),
            "data_source": "S&P 500 via yfinance",
            "total_stocks_analyzed": 503,
            "sectors": data,
            "summary": {
                "total_this_week": sum(item['this_week'] for item in data),
                "total_last_week": sum(item['last_week'] for item in data),
                "net_change": sum(item['this_week'] - item['last_week'] for item in data)
            }
        }
        
        filename = f"sector_highs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        return dict(
            content=json.dumps(export_data, indent=2),
            filename=filename
        )


# Callback for HTML download
@callback(
    Output("download-html", "data"),
    Input("btn-download-html", "n_clicks"),
    Input("sector-data-store", "children"),
    prevent_initial_call=True
)
def download_html(n_clicks, data_json):
    """Download sector data as HTML page."""
    if n_clicks:
        data = json.loads(data_json)
        
        # Calculate totals
        total_this_week = sum(item['this_week'] for item in data)
        total_last_week = sum(item['last_week'] for item in data)
        net_change = total_this_week - total_last_week
        
        # Generate HTML table rows
        table_rows = ""
        for item in data:
            change = item['this_week'] - item['last_week']
            change_class = "text-success" if change > 0 else "text-danger" if change < 0 else ""
            change_str = f"+{change}" if change > 0 else str(change)
            
            table_rows += f"""
                <tr>
                    <td>{item['sector']}</td>
                    <td class="text-center">{item['this_week']}</td>
                    <td class="text-center">{item['last_week']}</td>
                    <td class="text-center {change_class}"><strong>{change_str}</strong></td>
                </tr>
            """
        
        # Create HTML document
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>52 Week Highs by Sector - {datetime.now().strftime('%Y-%m-%d')}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            padding: 2rem;
            background-color: #f8f9fa;
        }}
        .container {{
            max-width: 900px;
            background: white;
            padding: 2rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .header {{
            border-bottom: 3px solid #007bff;
            padding-bottom: 1rem;
            margin-bottom: 2rem;
        }}
        .summary-card {{
            background: #e7f3ff;
            padding: 1rem;
            border-radius: 6px;
            margin-bottom: 2rem;
        }}
        table {{
            margin-top: 1rem;
        }}
        .footer {{
            margin-top: 2rem;
            padding-top: 1rem;
            border-top: 1px solid #dee2e6;
            font-size: 0.875rem;
            color: #6c757d;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 52 Week Highs by Sector</h1>
            <p class="text-muted mb-0">S&P 500 Analysis - {datetime.now().strftime('%B %d, %Y at %H:%M')}</p>
        </div>
        
        <div class="summary-card">
            <h5>Summary</h5>
            <div class="row">
                <div class="col-md-4">
                    <strong>This Week:</strong> {total_this_week} stocks
                </div>
                <div class="col-md-4">
                    <strong>Last Week:</strong> {total_last_week} stocks
                </div>
                <div class="col-md-4">
                    <strong>Net Change:</strong> <span class="{'text-success' if net_change > 0 else 'text-danger' if net_change < 0 else ''}">{net_change:+d}</span>
                </div>
            </div>
        </div>
        
        <table class="table table-striped table-hover">
            <thead class="table-dark">
                <tr>
                    <th>Sector</th>
                    <th class="text-center">This Week</th>
                    <th class="text-center">Last Week</th>
                    <th class="text-center">Change</th>
                </tr>
            </thead>
            <tbody>
                {table_rows}
            </tbody>
            <tfoot class="table-secondary">
                <tr>
                    <th>TOTAL</th>
                    <th class="text-center">{total_this_week}</th>
                    <th class="text-center">{total_last_week}</th>
                    <th class="text-center {'text-success' if net_change > 0 else 'text-danger' if net_change < 0 else ''}"><strong>{net_change:+d}</strong></th>
                </tr>
            </tfoot>
        </table>
        
        <div class="footer">
            <p><strong>Data Source:</strong> S&P 500 stocks via yfinance</p>
            <p><strong>Total Stocks Analyzed:</strong> 503</p>
            <p><strong>Methodology:</strong> Stocks within 2% of their 52-week high are counted</p>
            <p class="mb-0"><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
    </div>
</body>
</html>
        """
        
        filename = f"sector_highs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        
        return dict(
            content=html_content,
            filename=filename
        )

