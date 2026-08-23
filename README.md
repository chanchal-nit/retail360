# Retail360 — Retail Intelligence Platform

An end-to-end retail intelligence platform built on the Rossmann Store Sales dataset, combining SQL, Python, machine learning, Flask, and Tableau into one working application.

**Live modules:** Sales Dashboard · Demand Forecaster · Customer Segments · SQL Explorer

---

## Overview

Rossmann's dataset is store-level daily sales data across 1,115 European drugstores. Retail360 turns that raw data into four decision-support tools a retail analytics team would actually use:

1. **Sales Dashboard** — live KPIs and trend charts queried directly from SQL, plus an embedded interactive Tableau workbook
2. **Demand Forecaster** — a Random Forest model predicting daily sales from operating conditions
3. **Customer Segments** — KMeans clustering grouping all 1,115 stores into five behavioral segments
4. **SQL Explorer** — a safe, read-only query interface into the underlying database

## Architecture

- **Data layer:** SQLite (`retail360.db`), built by joining Rossmann's `train.csv` and `store.csv` on `Store`
- **ML layer:** scikit-learn (KMeans, RandomForestRegressor), trained in Google Colab, exported via `joblib`
- **App layer:** Flask, serving four routes with Jinja template inheritance (`base.html` + page blocks)
- **Visualization layer:** Chart.js for in-app interactive charts, Tableau Desktop/Public for the standalone BI workbook
- **Design system:** a custom "shelf-tag" visual identity (warehouse/retail-signage inspired), not a default template

## Key decisions & trade-offs

**Store ID excluded from the forecasting model.** `Store` was the 2nd-most predictive raw feature, but it's an arbitrary label with no real business meaning — a model leaning on it is partly memorizing which store number sells well, not learning transferable patterns. Excluding it cost roughly 6 points of R² (0.88 → 0.80) but means the model would actually generalize to a store it's never seen, which a real production forecaster needs to do.

**Time-based train/test split, not random.** Trained only on data before 2015-06-19, tested on the following six weeks — a stricter, more realistic simulation of forecasting the near future than a random split would give.

**Redundant features quietly distort clustering.** `Promo2` (a 0/1 flag) and the one-hot encoded `PromoInterval_NoPromo2` column carried identical information. Keeping both double-weighted that one signal in the clustering distance calculation. Removing the duplicate measurably improved silhouette score.

**K=5 chosen over K=6 for segmentation**, despite K=6 scoring higher on silhouette score. K=6 isolated a real but impractically small 9-store niche segment (all StoreType b, tightest competition distance) — statistically valid, but too small to be an actionable dashboard segment. K=5 keeps every segment sizable and explainable.

**SQL Explorer restricted to SELECT statements only.** User-submitted queries are checked before execution to prevent accidental or malicious data modification — a small but real safety consideration for any tool that runs user-provided SQL.

## Model performance

**Demand Forecaster (Random Forest, Store excluded):**
- R² = 0.8044
- RMSE = €1,346
- Error rate ≈ 19.2% of average daily sales

**Customer Segments (KMeans, K=5):**
- Silhouette score = 0.352
- Segments: Q1 Seasonal Promo Stores, Q2/Q3 Seasonal Promo Stores, No-Promo/Nearby Competition, No-Promo/Distant Competition, Niche Close-Competition Stores

## Tech stack

Python · pandas · scikit-learn · Flask · SQLite · Tableau Desktop · Chart.js · Jinja2

## Running locally

```bash
git clone <your-repo-url>
cd Retail360
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Visit `http://127.0.0.1:5001` (port 5001 is used instead of Flask's default 5000, which conflicts with macOS AirPlay Receiver)

**Note:** Not currently deployed live — the trained Random Forest model exceeds free-tier hosting memory limits (512MB). Runs locally without issue. A live deployment is planned once a paid hosting tier is in use.

## Dataset

[Rossmann Store Sales](https://www.kaggle.com/c/rossmann-store-sales), Kaggle — 1,115 stores, ~1M daily sales records, 2013–2015.

---

Built by Chanchal Kumari — 2nd year Production & Industrial Engineering, NIT Jamshedpur
