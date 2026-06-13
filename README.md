# 📈 Stock Market Forecasting — Prophet + Dash

An interactive machine learning dashboard that fetches live stock market data, fits a **Facebook Prophet** time-series model, and visualises the forecast with uncertainty intervals and trend decomposition.

Built as a portfolio project demonstrating applied ML, data engineering, and interactive data visualisation skills.

---

## 🖥️ Live Demo

Run locally:

```bash
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:8050** in your browser.

---

## 📐 Architecture

```
┌─────────────────────┐     ┌──────────────────────┐     ┌──────────────────────┐
│   Yahoo Finance API │────▶│   forecaster.py       │────▶│   app.py (Dash UI)   │
│   (yfinance)        │     │   - fetch_stock_data  │     │   - Dropdown controls│
│   AAPL / MSFT / etc │     │   - build_and_forecast│     │   - Forecast chart   │
└─────────────────────┘     │   - get_summary       │     │   - Trend component  │
                            └──────────────────────┘     │   - Weekly seasonality│
                                                         └──────────────────────┘
```

---

## 🔬 Methodology

### Data Acquisition
- Historical daily closing prices downloaded via [`yfinance`](https://pypi.org/project/yfinance/)
- Supports any Yahoo Finance symbol (US equities, UK stocks: `BARC.L`, ETFs, etc.)
- Configurable lookback: 1, 2, or 5 years

### Time-Series Model: Facebook Prophet
[Prophet](https://facebook.github.io/prophet/) decomposes a time series into:

| Component | Description |
|-----------|-------------|
| **Trend** | Non-linear growth using piecewise linear segments (changepoints) |
| **Yearly seasonality** | Annual cyclical patterns (Fourier series) |
| **Weekly seasonality** | Day-of-week effects (markets closed weekends) |
| **Uncertainty** | 95 % credible intervals via Monte Carlo sampling |

**Model configuration choices:**
- `seasonality_mode = "multiplicative"` — better for financial series where volatility grows with price
- `changepoint_prior_scale = 0.05` — modest flexibility to avoid over-fitting short-term noise
- `interval_width = 0.95` — 95 % confidence bands for the forecast horizon

### Forecast Horizon
- Configurable: 30, 60, 90, or 180 calendar days
- Uncertainty intervals widen as horizon increases (as expected for financial data)

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Data ingestion | `yfinance` |
| Time-series preprocessing | `pandas` |
| ML / forecasting | `prophet` (by Meta / Facebook) |
| Visualisation | `plotly` |
| Dashboard framework | `dash` + `dash-bootstrap-components` |
| Deployment-ready | `gunicorn` (WSGI server) |

---

## 📁 Project Structure

```
ml-stock-forecasting/
├── app.py              # Dash application — layout, callbacks, chart builders
├── forecaster.py       # Prophet model — data fetch, training, forecasting
├── requirements.txt    # Python dependencies
├── .gitignore
└── README.md
```

---

## 💡 Key Learning Points

This project demonstrates concepts applicable to:

- **MSc Data Engineering / AI modules**: end-to-end ML pipeline from raw data to interactive output
- **Software Systems Engineering**: clean separation of concerns (data layer vs. presentation layer)
- **Time-series analysis**: trend decomposition, seasonality modelling, uncertainty quantification
- **Responsible AI**: forecast limitations clearly communicated to users (educational use disclaimer)

---

## ⚠️ Disclaimer

This dashboard is for **educational and portfolio purposes only**. It does not constitute financial advice. Past stock performance does not guarantee future results.

---

## 👩‍💻 Author

**Savita Panwar**  
MSc Computer Science | Microsoft Azure Data Engineering Associate | Google Cloud Certified  
[linkedin.com/in/shivi-p-5773781a7](https://linkedin.com/in/shivi-p-5773781a7) · savitapanwar0428@gmail.com
