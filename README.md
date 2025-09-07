# RT-JMIE — Real‑Time Job Market Insights Engine

A unique, production-style portfolio project showcasing end‑to‑end data science and data engineering:
continuous ingestion → NLP skill extraction → trend analytics/forecasting → FastAPI backend → Streamlit dashboard.

>
## Quick Start (Local)

1) Create a Python 3.10+ venv and install:
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

2) Initialize DB and load sample data:
```bash
python app/ingestion/ingest.py --mode init
python app/ingestion/ingest.py --mode sample   # loads sample_data/jobs_sample.jsonl
python app/analytics/trends.py --recompute
```

3) Run backend (FastAPI):
```bash
uvicorn app.backend.main:app --reload --port 8000
```

4) Run dashboard (Streamlit) in a second terminal:
```bash
streamlit run app/dashboard/app.py --server.port 8501
```

- API docs at: http://localhost:8000/docs
- Dashboard at: http://localhost:8501

## Optional: Real Scraping (Bring Your Own Sources)

Update `app/ingestion/sources/example_sites.py` to add real sources (APIs or HTML).
Then run:
```bash
python app/ingestion/ingest.py --mode live --interval 900
```
This will poll sources every 15 minutes, run NLP, and update trends nightly.

## Tech Stack
- **Python** (FastAPI, Streamlit, SQLModel/SQLite, spaCy, scikit-learn, statsmodels)
- **NLP**: NER-based skill extraction with spaCy + fallback regex/taxonomy
- **Analytics**: rolling trend metrics + ARIMA forecasting
- **Serving**: FastAPI backend with filterable endpoints for jobs, skills, trends
- **UI**: Streamlit dashboard with interactive filters & charts

## Structure
```
app/
  backend/          # FastAPI app
  ingestion/        # ingestion & NLP skill extraction
    sources/        # connectors for job sources (extend here)
  analytics/        # trend metrics & forecasting
  dashboard/        # Streamlit
  common/           # shared utilities
sample_data/
```
