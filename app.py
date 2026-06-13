"""
app.py
------
Interactive stock price forecasting dashboard built with Dash + Plotly.
Uses Facebook Prophet for time-series modelling on live data from Yahoo Finance.

Run locally:
    pip install -r requirements.txt
    python app.py
Then open  http://127.0.0.1:8050  in your browser.
"""

import dash
from dash import dcc, html, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

from forecaster import fetch_stock_data, build_and_forecast, get_forecast_summary


# ─────────────────────────────────────────────────────────────────────────────
# App initialisation
# ─────────────────────────────────────────────────────────────────────────────

app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.FLATLY],
    title="Stock Price Forecasting · Prophet + Dash",
)
server = app.server   # expose Flask server for deployment (e.g. Gunicorn)

TEAL = "#009999"

POPULAR_TICKERS = [
    {"label": "Apple (AAPL)",          "value": "AAPL"},
    {"label": "Microsoft (MSFT)",      "value": "MSFT"},
    {"label": "Alphabet / Google (GOOGL)", "value": "GOOGL"},
    {"label": "Amazon (AMZN)",         "value": "AMZN"},
    {"label": "Tesla (TSLA)",          "value": "TSLA"},
    {"label": "NVIDIA (NVDA)",         "value": "NVDA"},
    {"label": "Meta (META)",           "value": "META"},
    {"label": "JP Morgan (JPM)",       "value": "JPM"},
]

PERIOD_OPTIONS = [
    {"label": "1 Year",  "value": "1y"},
    {"label": "2 Years", "value": "2y"},
    {"label": "5 Years", "value": "5y"},
]

FORECAST_OPTIONS = [
    {"label": "30 days",  "value": 30},
    {"label": "60 days",  "value": 60},
    {"label": "90 days",  "value": 90},
    {"label": "180 days", "value": 180},
]


# ─────────────────────────────────────────────────────────────────────────────
# Layout
# ─────────────────────────────────────────────────────────────────────────────

def make_summary_card(label, value_id, color="primary"):
    return dbc.Card(
        dbc.CardBody([
            html.P(label, className="card-title text-muted small mb-1"),
            html.H4(id=value_id, className=f"text-{color} mb-0"),
        ]),
        className="shadow-sm",
    )


app.layout = dbc.Container([

    # ── Header ────────────────────────────────────────────────────────────
    dbc.Row(dbc.Col(html.Div([
        html.H2("📈 Stock Price Forecasting", className="mb-1",
                style={"color": TEAL, "fontWeight": "bold"}),
        html.P("Time-series modelling with Facebook Prophet · Live data via Yahoo Finance",
               className="text-muted"),
        html.Hr(),
    ])), className="mt-4"),

    # ── Controls ──────────────────────────────────────────────────────────
    dbc.Row([
        dbc.Col([
            dbc.Label("Stock Ticker", className="fw-semibold"),
            dcc.Dropdown(
                id="ticker-dropdown",
                options=POPULAR_TICKERS,
                value="AAPL",
                placeholder="Select or type a ticker…",
                clearable=False,
                style={"fontSize": "14px"},
            ),
        ], md=3),
        dbc.Col([
            dbc.Label("Custom Ticker (optional)", className="fw-semibold"),
            dbc.Input(
                id="custom-ticker-input",
                placeholder="e.g. BARC.L, LLOY.L, VOD.L",
                type="text",
                style={"fontSize": "14px"},
            ),
        ], md=3),
        dbc.Col([
            dbc.Label("Historical Data", className="fw-semibold"),
            dcc.Dropdown(
                id="period-dropdown",
                options=PERIOD_OPTIONS,
                value="2y",
                clearable=False,
                style={"fontSize": "14px"},
            ),
        ], md=2),
        dbc.Col([
            dbc.Label("Forecast Horizon", className="fw-semibold"),
            dcc.Dropdown(
                id="forecast-dropdown",
                options=FORECAST_OPTIONS,
                value=90,
                clearable=False,
                style={"fontSize": "14px"},
            ),
        ], md=2),
        dbc.Col([
            dbc.Label(" ", className="fw-semibold d-block"),
            dbc.Button(
                "Run Forecast",
                id="run-btn",
                color="primary",
                className="w-100",
                style={"backgroundColor": TEAL, "borderColor": TEAL},
            ),
        ], md=2),
    ], className="mb-4"),

    # ── Status / error message ────────────────────────────────────────────
    dbc.Row(dbc.Col(html.Div(id="status-msg"))),

    # ── Summary cards ─────────────────────────────────────────────────────
    dbc.Row([
        dbc.Col(make_summary_card("Last Closing Price",       "card-last"),    md=2),
        dbc.Col(make_summary_card("Forecast Price (end)",     "card-forecast"), md=2),
        dbc.Col(make_summary_card("Expected Change",          "card-change",  color="success"), md=2),
        dbc.Col(make_summary_card("95% CI Lower",             "card-low",     color="secondary"), md=2),
        dbc.Col(make_summary_card("95% CI Upper",             "card-high",    color="secondary"), md=2),
    ], className="mb-4 g-3"),

    # ── Main forecast chart ───────────────────────────────────────────────
    dbc.Row(dbc.Col(
        dbc.Card([
            dbc.CardHeader("Forecast: Historical Prices + Prophet Projection",
                           className="fw-semibold"),
            dbc.CardBody(dcc.Graph(id="forecast-chart", style={"height": "420px"})),
        ], className="shadow-sm"),
    ), className="mb-4"),

    # ── Decomposition charts ──────────────────────────────────────────────
    dbc.Row([
        dbc.Col(
            dbc.Card([
                dbc.CardHeader("Trend Component", className="fw-semibold"),
                dbc.CardBody(dcc.Graph(id="trend-chart", style={"height": "250px"})),
            ], className="shadow-sm"),
            md=6,
        ),
        dbc.Col(
            dbc.Card([
                dbc.CardHeader("Weekly Seasonality", className="fw-semibold"),
                dbc.CardBody(dcc.Graph(id="weekly-chart", style={"height": "250px"})),
            ], className="shadow-sm"),
            md=6,
        ),
    ], className="mb-4"),

    # ── Methodology note ─────────────────────────────────────────────────
    dbc.Row(dbc.Col(
        dbc.Alert([
            html.Strong("Methodology: "),
            "This dashboard uses Facebook Prophet, an additive regression model designed for "
            "business time-series with trend breaks, multiple seasonalities, and missing data. "
            "Predictions are probabilistic — shaded areas represent 95 % uncertainty intervals. "
            "Past performance does not guarantee future results. This tool is for educational "
            "and portfolio demonstration purposes only."
        ], color="light", className="border text-muted small"),
    ), className="mb-4"),

    # ── Hidden store for forecast data ───────────────────────────────────
    dcc.Store(id="forecast-store"),
    dcc.Loading(id="loading", type="circle", children=html.Div(id="loading-output")),

], fluid=True)


# ─────────────────────────────────────────────────────────────────────────────
# Callbacks
# ─────────────────────────────────────────────────────────────────────────────

@app.callback(
    Output("forecast-store", "data"),
    Output("status-msg", "children"),
    Output("loading-output", "children"),
    Input("run-btn", "n_clicks"),
    State("ticker-dropdown",    "value"),
    State("custom-ticker-input","value"),
    State("period-dropdown",    "value"),
    State("forecast-dropdown",  "value"),
    prevent_initial_call=True,
)
def run_forecast(n_clicks, selected_ticker, custom_ticker, period, forecast_days):
    """Fetch data, run Prophet, and cache result in dcc.Store."""
    ticker = (custom_ticker.strip().upper() if custom_ticker else selected_ticker)

    try:
        df = fetch_stock_data(ticker, period=period)
        _, forecast = build_and_forecast(df, forecast_days=int(forecast_days))
        summary = get_forecast_summary(df, forecast)

        # Serialise to JSON for the Store
        payload = {
            "ticker":   ticker,
            "df":       df.to_json(date_format="iso", orient="split"),
            "forecast": forecast[["ds", "yhat", "yhat_lower", "yhat_upper",
                                   "trend", "weekly", "yearly"]].to_json(
                                       date_format="iso", orient="split"),
            "summary":  summary,
        }
        return payload, None, ""

    except Exception as exc:
        alert = dbc.Alert(f"⚠️ Error: {exc}", color="danger", dismissable=True)
        return None, alert, ""


@app.callback(
    Output("card-last",     "children"),
    Output("card-forecast", "children"),
    Output("card-change",   "children"),
    Output("card-low",      "children"),
    Output("card-high",     "children"),
    Input("forecast-store", "data"),
)
def update_cards(store):
    if not store:
        return ("—",) * 5
    s = store["summary"]
    ticker = store["ticker"]
    change_str = f"{'+' if s['pct_change'] >= 0 else ''}{s['pct_change']}%"
    return (
        f"£{s['last_price']:,.2f}" if ".L" in ticker else f"${s['last_price']:,.2f}",
        f"£{s['forecast_price']:,.2f}" if ".L" in ticker else f"${s['forecast_price']:,.2f}",
        change_str,
        f"{s['forecast_low']:,.2f}",
        f"{s['forecast_high']:,.2f}",
    )


@app.callback(
    Output("forecast-chart", "figure"),
    Input("forecast-store", "data"),
)
def update_forecast_chart(store):
    if not store:
        return _empty_fig("Run a forecast to see results")

    df       = pd.read_json(store["df"],       orient="split")
    forecast = pd.read_json(store["forecast"], orient="split")
    ticker   = store["ticker"]
    hist_end = df["ds"].max()

    fig = go.Figure()

    # Uncertainty ribbon
    fig.add_trace(go.Scatter(
        x=pd.concat([forecast["ds"], forecast["ds"][::-1]]),
        y=pd.concat([forecast["yhat_upper"], forecast["yhat_lower"][::-1]]),
        fill="toself",
        fillcolor="rgba(0,153,153,0.15)",
        line=dict(color="rgba(0,0,0,0)"),
        name="95% CI",
        hoverinfo="skip",
    ))

    # Prophet forecast line
    fig.add_trace(go.Scatter(
        x=forecast["ds"], y=forecast["yhat"],
        mode="lines",
        line=dict(color=TEAL, width=2),
        name="Forecast (Prophet)",
    ))

    # Actual closing prices
    fig.add_trace(go.Scatter(
        x=df["ds"], y=df["y"],
        mode="lines",
        line=dict(color="#2D2F31", width=1.5),
        name=f"{ticker} Closing Price",
    ))

    # Vertical split between history and forecast
    fig.add_vline(
        x=hist_end.timestamp() * 1000,
        line_dash="dot", line_color="grey", line_width=1.5,
    )
    fig.add_annotation(
        x=hist_end, y=1, yref="paper",
        text="→ Forecast", showarrow=False,
        font=dict(color="grey", size=11),
        xanchor="left",
    )

    fig.update_layout(
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=40, r=20, t=40, b=40),
        yaxis_title="Price (USD)",
        xaxis_title="Date",
        hovermode="x unified",
    )
    return fig


@app.callback(
    Output("trend-chart",  "figure"),
    Output("weekly-chart", "figure"),
    Input("forecast-store", "data"),
)
def update_component_charts(store):
    if not store:
        empty = _empty_fig("")
        return empty, empty

    forecast = pd.read_json(store["forecast"], orient="split")

    # ── Trend ──
    fig_trend = go.Figure(go.Scatter(
        x=forecast["ds"], y=forecast["trend"],
        mode="lines", line=dict(color=TEAL, width=2),
        name="Trend",
    ))
    fig_trend.update_layout(
        template="plotly_white", margin=dict(l=30, r=10, t=20, b=30),
        yaxis_title="Trend", xaxis_title="Date",
    )

    # ── Weekly seasonality ──
    # Prophet's weekly component repeats; show one representative week
    forecast["dow"] = pd.to_datetime(forecast["ds"]).dt.dayofweek
    weekly_avg = forecast.groupby("dow")["weekly"].mean().reset_index()
    day_names  = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    weekly_avg["day"] = weekly_avg["dow"].map(lambda d: day_names[d])

    fig_weekly = go.Figure(go.Bar(
        x=weekly_avg["day"], y=weekly_avg["weekly"],
        marker_color=TEAL, name="Weekly Effect",
    ))
    fig_weekly.update_layout(
        template="plotly_white", margin=dict(l=30, r=10, t=20, b=30),
        yaxis_title="Seasonal Effect", xaxis_title="Day of Week",
    )

    return fig_trend, fig_weekly


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _empty_fig(msg: str) -> go.Figure:
    fig = go.Figure()
    fig.update_layout(
        template="plotly_white",
        annotations=[dict(text=msg, xref="paper", yref="paper",
                          x=0.5, y=0.5, showarrow=False,
                          font=dict(size=14, color="grey"))],
        margin=dict(l=20, r=20, t=20, b=20),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8050)
