from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterable, Dict, Any, Optional
import requests
from bs4 import BeautifulSoup

@dataclass
class JobItem:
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

def mock_generator() -> Iterable[JobItem]:
    # Example mock; replace with real scraping/APIs
    now = datetime.now(timezone.utc)
    items = [
        JobItem(
            source="mockboard",
            title="Data Scientist (NLP)",
            company="Acme AI",
            location="Bengaluru, IN",
            description="Looking for NLP experience with Transformers, Python, Spark, and AWS.",
            url="https://example.com/jobs/1",
            posted_at=now,
            salary_min=1800000,
            salary_max=3000000,
            currency="INR",
            role_category="Data Science"
        ),
        JobItem(
            source="mockboard",
            title="Machine Learning Engineer",
            company="HyperScale",
            location="Remote",
            description="Experience with PyTorch, MLOps (MLflow), Docker, and Kubernetes.",
            url="https://example.com/jobs/2",
            posted_at=now,
            salary_min=None,
            salary_max=None,
            currency=None,
            role_category="ML Engineering"
        ),
    ]
    for it in items:
        yield it

def fetch_all() -> Iterable[JobItem]:
    # Extend: yield from multiple connectors
    yield from mock_generator()
