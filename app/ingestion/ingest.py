import argparse
from datetime import datetime
from typing import List, Dict
from sqlmodel import SQLModel, select
from app.common.db import engine, get_session
from app.common.models import Job, Skill, JobSkill
from app.common.utils import load_skill_taxonomy, simple_skill_extractor
from app.ingestion.sources.example_sites import fetch_all

TAX_PATH = "app/ingestion/skills_taxonomy.yaml"

def init_db():
    SQLModel.metadata.create_all(engine)
    print("DB initialized.")

def upsert_skill(session, canonical: str):
    existing = session.exec(select(Skill).where(Skill.canonical == canonical)).first()
    if existing:
        return existing
    s = Skill(name=canonical.title(), canonical=canonical)
    session.add(s)
    session.commit()
    session.refresh(s)
    return s

def insert_job_with_skills(session, job: Job, skills: List[str]):
    session.add(job)
    session.commit()
    session.refresh(job)
    for canon in skills:
        sk = upsert_skill(session, canon)
        js = JobSkill(job_id=job.id, skill_id=sk.id)
        session.add(js)
    session.commit()

def ingest_sample(path: str):
    import json
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            job = Job(**obj)
            taxonomy = load_skill_taxonomy(TAX_PATH)
            skills = simple_skill_extractor(job.description, taxonomy)
            with get_session() as s:
                insert_job_with_skills(s, job, skills)

def ingest_live():
    taxonomy = load_skill_taxonomy(TAX_PATH)
    for item in fetch_all():
        job = Job(
            source=item.source,
            title=item.title,
            company=item.company,
            location=item.location,
            description=item.description,
            url=item.url,
            posted_at=item.posted_at,
            salary_min=item.salary_min,
            salary_max=item.salary_max,
            currency=item.currency,
            role_category=item.role_category,
        )
        skills = simple_skill_extractor(job.description, taxonomy)
        with get_session() as s:
            insert_job_with_skills(s, job, skills)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["init", "sample", "live"], required=True)
    ap.add_argument("--path", default="sample_data/jobs_sample.jsonl")
    ap.add_argument("--interval", type=int, default=900, help="Seconds between polls for live mode.")
    args = ap.parse_args()

    if args.mode == "init":
        init_db()
    elif args.mode == "sample":
        ingest_sample(args.path)
    elif args.mode == "live":
        import time
        init_db()
        while True:
            ingest_live()
            print(f"Ingested at {datetime.utcnow().isoformat()}")
            time.sleep(args.interval)
