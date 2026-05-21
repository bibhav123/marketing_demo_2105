# Agentic Campaign Optimization Engine

A Streamlit workshop app that demonstrates how an AI-style agent can monitor marketing campaigns, detect underperforming segments, rewrite ad creative, and recommend budget reallocation.

## Project Structure

- `app.py` - Main Streamlit application.
- `src/data_generation.py` - Dummy marketing data generator and Excel export logic.
- `src/agent_logic.py` - Agent decision logic for anomaly detection, creative recommendations, and budget allocation.
- `data/marketing_campaigns.xlsx` - Generated campaign dataset (created when running the app).
- `requirements.txt` - Python dependencies.

## Getting Started

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Run the Streamlit app:

```bash
streamlit run app.py
```

## Features

- Interactive campaign dashboard with Plotly charts.
- Anomaly detection highlighting poor CPA and low CTR segments.
- Simulated AI agent creative optimizer with ad copy variants.
- Budget reallocation engine with projected conversion gains.

## Notes

The data generator intentionally creates 2-3 underperforming audience segments so the agent has clear worst performers to fix.
