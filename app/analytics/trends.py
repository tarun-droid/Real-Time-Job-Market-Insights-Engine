import argparse
from collections import Counter, defaultdict
from datetime import datetime
from dateutil.parser import isoparse
import pandas as pd
from sqlmodel import select
from app.common.db import get_session
from app.common.models import Job, Skill, JobSkill, Trend
from statsmodels.tsa.arima.model import ARIMA

def recompute_trends():
    with get_session() as s:
        # Join JobSkill -> Skill -> Job
        q = s.exec(select(JobSkill, Skill, Job).join(Skill, JobSkill.skill_id == Skill.id).join(Job, JobSkill.job_id == Job.id)).all()
        rows = []
        for js, sk, j in q:
            rows.append({
                "date": pd.to_datetime(j.posted_at).date(),
                "skill": sk.canonical,
                "region": (j.location or "Unknown").split(",")[-1].strip()
            })
        if not rows:
            print("No data yet.")
            return
        df = pd.DataFrame(rows)
        # daily counts per skill-region
        grp = df.groupby(["date", "skill", "region"]).size().reset_index(name="count")

        # Clear old trends
        s.exec(select(Trend))  # fetch to ensure table exists
        s.query(Trend).delete()
        s.commit()

        # Insert trends + forecast next 7 days with simple ARIMA
        for (skill, region), sub in grp.groupby(["skill", "region"]):
            sub = sub.sort_values("date")
            # Minimal ARIMA; robust fallback if too short
            forecast_val = None
            if len(sub) >= 5:
                try:
                    model = ARIMA(sub["count"], order=(1,1,1))
                    model_fit = model.fit()
                    fc = model_fit.forecast(steps=1)
                    forecast_val = float(fc.iloc[0])
                except Exception:
                    forecast_val = None
            for _, r in sub.iterrows():
                t = Trend(skill_canonical=skill, region=region, date=pd.Timestamp(r["date"]), demand_count=int(r["count"]), forecast_count=forecast_val)
                s.add(t)
        s.commit()
        print("Trends recomputed.")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--recompute", action="store_true")
    args = ap.parse_args()
    if args.recompute:
        recompute_trends()
