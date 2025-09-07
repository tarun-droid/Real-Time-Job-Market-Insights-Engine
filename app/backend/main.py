from fastapi import FastAPI, Query
from typing import List, Optional
from sqlmodel import select
from datetime import datetime
from app.common.db import engine, get_session
from app.common.models import SQLModel, Job, Skill, JobSkill, Trend

app = FastAPI(title="RT-JMIE API", version="1.0.0")

@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)

@app.get("/jobs")
def list_jobs(q: Optional[str] = None, skill: Optional[str] = None, limit: int = 50, offset: int = 0):
    with get_session() as s:
        stmt = select(Job)
        if q:
            like = f"%{q}%"
            stmt = stmt.where(Job.title.ilike(like) | Job.company.ilike(like) | Job.description.ilike(like))
        if skill:
            # join through JobSkill/Skill
            from sqlmodel import col
            stmt = stmt.join(JobSkill, JobSkill.job_id == Job.id).join(Skill, JobSkill.skill_id == Skill.id).where(Skill.canonical == skill)
        stmt = stmt.order_by(Job.posted_at.desc()).offset(offset).limit(limit)
        rows = s.exec(stmt).all()
        return rows

@app.get("/skills")
def list_skills():
    with get_session() as s:
        rows = s.exec(select(Skill)).all()
        return rows

@app.get("/trends")
def list_trends(skill: Optional[str] = None, region: Optional[str] = None, limit: int = 200):
    with get_session() as s:
        stmt = select(Trend)
        if skill:
            stmt = stmt.where(Trend.skill_canonical == skill)
        if region:
            stmt = stmt.where(Trend.region == region)
        stmt = stmt.order_by(Trend.date.desc()).limit(limit)
        return s.exec(stmt).all()

@app.get("/health")
def health():
    return {"status": "ok", "time": datetime.utcnow().isoformat()}
