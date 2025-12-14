"""
52 Week Highs by Sector Page
Displays a grouped bar chart comparing this week vs last week sector highs.
Now fetches REAL data from Finviz!
"""
import pandas as pd
import plotly.graph_objs as go
from dash import dcc, html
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
    """
    cache_key = "sector_highs_data"
    
    # Try to get from cache or fetch fresh data
    result, cached = get_or_set(
        cache_key,
        lambda: fetch_52week_highs_by_sector()
    )
    
    if result['status'] == 'error' or not result['data']:
        logger.warning(f"Using fallback data due to: {result.get('error')}")
        return FALLBACK_SECTOR_DATA, False, result.get('error')
    
    return result['data'], cached, None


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
    sector_data, is_cached, error_msg = get_sector_data()
    
    # Create status badge
    if error_msg:
        status_badge = dbc.Badge("⚠️ Using Fallback Data", color="warning", className="mb-3")
    elif is_cached:
        status_badge = dbc.Badge("📦 Cached Data", color="info", className="mb-3")
    else:
        status_badge = dbc.Badge("✅ Live Data", color="success", className="mb-3")
    
    return [
        dbc.Row([
            dbc.Col([
                html.H2("52 Week Highs by Sector", className="mt-4 mb-2"),
                html.Div([
                    status_badge,
                    html.P(
                        "Comparison of stocks hitting 52-week highs by sector",
                        className="text-muted mb-4"
                    )
                ])
            ])
        ]),
        
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        dcc.Graph(
                            figure=create_sector_chart(sector_data, is_cached, error_msg),
                            config={'displayModeBar': False}
                        )
                    ])
                ])
            ])
        ])
    ]
