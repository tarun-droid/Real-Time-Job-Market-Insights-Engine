from sqlmodel import SQLModel, create_engine, Session
from pathlib import Path

DB_PATH = Path("rtjmie.db")
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)

def get_session():
    return Session(engine)
