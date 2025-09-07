import streamlit as st
import pandas as pd
import requests
from datetime import datetime

st.set_page_config(page_title="RT-JMIE Dashboard", layout="wide")

st.title("📈 Real‑Time Job Market Insights Engine")

api_url = st.text_input("API URL", "http://localhost:8000")
col1, col2 = st.columns(2)

with col1:
    st.subheader("Jobs")
    q = st.text_input("Search (title/company/desc)")
    skill = st.text_input("Filter by canonical skill (e.g., python, spark)")
    params = {}
    if q: params["q"] = q
    if skill: params["skill"] = skill
    try:
        jobs = requests.get(f"{api_url}/jobs", params=params, timeout=5).json()
    except Exception as e:
        st.error(f"API error: {e}")
        jobs = []
    st.dataframe(pd.DataFrame(jobs))

with col2:
    st.subheader("Trends")
    tskill = st.text_input("Skill for trends (leave blank for all)")
    try:
        tparams = {"limit": 500}
        if tskill: tparams["skill"] = tskill
        trends = requests.get(f"{api_url}/trends", params=tparams, timeout=5).json()
        df = pd.DataFrame(trends)
        if not df.empty:
            df["date"] = pd.to_datetime(df["date"])
            st.line_chart(df.pivot_table(index="date", columns="skill_canonical", values="demand_count", aggfunc="sum").fillna(0))
            st.caption("Tip: Enter a specific skill to focus the chart.")
        else:
            st.info("No trends yet. Ingest sample data first.")
    except Exception as e:
        st.error(f"API error: {e}")

st.subheader("Skills")
try:
    skills = requests.get(f"{api_url}/skills", timeout=5).json()
    st.dataframe(pd.DataFrame(skills))
except Exception as e:
    st.error(f"API error: {e}")
