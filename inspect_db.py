# inspect_db.py
from app.db import engine
import app.models   # registers mappings
from app.models import Document, Job
from sqlalchemy import text

with engine.connect() as conn:
    print("pg tables:", [r[0] for r in conn.execute(text("SELECT tablename FROM pg_tables WHERE schemaname='public'")).fetchall()])
    print("Document mapped columns (sqlalchemy):", list(Document.__table__.c.keys()))
    print("Actual documents columns (pg):", [r[0] for r in conn.execute(text(
        "SELECT column_name FROM information_schema.columns WHERE table_name='documents' ORDER BY ordinal_position"
    )).fetchall()])
    print("Job mapped columns (sqlalchemy):", list(Job.__table__.c.keys()))
