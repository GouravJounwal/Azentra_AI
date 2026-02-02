# migrate_add_columns.py
from sqlalchemy import text
from app.db import engine

with engine.connect() as conn:
    cols = [r[0] for r in conn.execute(text(
        "SELECT column_name FROM information_schema.columns WHERE table_name='documents' ORDER BY ordinal_position"
    )).fetchall()]
    print("existing document columns:", cols)

    if "source" not in cols:
        print("Adding column: source")
        conn.execute(text("ALTER TABLE documents ADD COLUMN source VARCHAR;"))

    if "reference_id" not in cols:
        print("Adding column: reference_id")
        conn.execute(text("ALTER TABLE documents ADD COLUMN reference_id INTEGER;"))

    if "created_at" not in cols:
        print("Adding column: created_at")
        conn.execute(text("ALTER TABLE documents ADD COLUMN created_at TIMESTAMP WITH TIME ZONE DEFAULT now();"))

    conn.commit()
    print("Migration complete. Re-run inspect_db.py to verify.")
