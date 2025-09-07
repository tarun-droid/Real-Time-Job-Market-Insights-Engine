from typing import Optional, List
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship

class Job(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    source: str
    title: str
    company: str
    location: str
    description: str
    url: str
    posted_at: datetime
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    currency: Optional[str] = None
    role_category: Optional[str] = None

    skills: List["JobSkill"] = Relationship(back_populates="job")

class Skill(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    canonical: str

    jobs: List["JobSkill"] = Relationship(back_populates="skill")

class JobSkill(SQLModel, table=True):
    job_id: int = Field(foreign_key="job.id", primary_key=True)
    skill_id: int = Field(foreign_key="skill.id", primary_key=True)

    job: Job = Relationship(back_populates="skills")
    skill: Skill = Relationship(back_populates="jobs")

class Trend(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    skill_canonical: str
    region: Optional[str] = None
    date: datetime
    demand_count: int
    forecast_count: Optional[float] = None
