# app/main.py
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
import pandas as pd
from .db import SessionLocal, engine, Base
# import models so SQLAlchemy registers them on Base BEFORE create_all
import app.models  # noqa: F401
from app.models import Job, Document, Entity, Keyword
from .ingest import ingest_dataframe
import spacy
from .nlp import extract_from_text
import traceback
from fastapi.responses import JSONResponse
from app.embedder_local import get_embedding
import pgvector
from fastapi import UploadFile, File, APIRouter
import shutil
from ocr_service import extract_text_from_image
from database import SessionLocal, ImageText

app = FastAPI(title="Azentra - Job Insights API")
nlp = spacy.load("en_core_web_sm")

# create tables if not present (models already imported above)
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        # use sqlalchemy.text to satisfy SQLAlchemy 2.0 expectations
        db.execute(text("SELECT 1"))
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))

@app.post("/ingest")
async def ingest_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a CSV file")
    contents = await file.read()
    df = pd.read_csv(pd.io.common.BytesIO(contents))
    inserted = ingest_dataframe(df, db)
    return {"status": "ok", "inserted": inserted, "rows": len(df)}

@app.get("/jobs")
def list_jobs(limit: int = 50, db: Session = Depends(get_db)):
    rows = db.query(Job).limit(limit).all()
    return [{"id": r.id, "title": r.title, "company": r.company, "location": r.location} for r in rows]

@app.post("/nlp/")
def process_text(payload: dict):
    text = payload["text"]
    doc = nlp(text)
    return {
        "tokens": [token.text for token in doc],
        "pos": [token.pos_ for token in doc],
        "entities": [(ent.text, ent.label_) for ent in doc.ents]
    }

@app.post("/process-jobs/")
def process_jobs(batch: int = 100, offset: int = 0, db: Session = Depends(get_db)):
    """
    Process Job rows, extract entities and keywords, and store into documents/entities/keywords tables.
    - batch: how many Job rows to process in one call
    - offset: DB offset (for pagination)
    """
    # fetch jobs (adjust filters as you'd like — here we do simple pagination)
    jobs = db.query(Job).order_by(Job.id).offset(offset).limit(batch).all()
    if not jobs:
        return {"processed": 0, "message": "no jobs found for the given offset/batch"}

    processed = 0
    for job in jobs:
        # choose which text to analyze. adjust based on your Job columns:
        parts = []
        if getattr(job, "title", None):
            parts.append(job.title)
        if getattr(job, "description", None):
            parts.append(job.description)
        if getattr(job, "body", None):
            parts.append(job.body)
        text = "\n\n".join(parts).strip()
        if not text:
            continue

        # create Document row
        doc_obj = Document(source="jobs_table", reference_id=job.id, text=text)
        db.add(doc_obj)
        db.flush()  # get doc_obj.id

        # extract with spaCy helper
        extracted = extract_from_text(text)

        for ent in extracted.get("entities", []):
            db.add(Entity(
                document_id=doc_obj.id,
                text=ent.get("text"),
                label=ent.get("label"),
                start_char=ent.get("start_char"),
                end_char=ent.get("end_char")
            ))

        for kw in extracted.get("keywords", []):
            db.add(Keyword(
                document_id=doc_obj.id,
                keyword=kw.get("keyword"),
                lemma=kw.get("lemma"),
                pos=str(kw.get("pos"))
            ))

        processed += 1

    db.commit()
    return {"processed": processed, "batch": batch, "offset": offset}

@app.post("/index-jobs/")
def index_jobs_endpoint(db: Session = Depends(get_db)):
    from app.embeddings import index_jobs
    count = index_jobs(db)
    return {"indexed": count}

@app.get("/search-jobs/")
def search_jobs(q: str, k: int = 5, db: Session = Depends(get_db)):
    """
    Semantic search over jobs using pgvector.
    Uses an ARRAY[...]::vector literal for the query embedding to avoid bind/cast issues.
    """
    # 1) get embedding as Python list
    q_emb_list = get_embedding(q)

    # 2) build a safe numeric literal list (embedding produced locally -> safe to inline)
    vals = ",".join(str(float(x)) for x in q_emb_list)

    # 3) inject the literal ARRAY[..]::vector into SQL (k remains bound)
    sql = text(f"""
        SELECT id, title, company, location, description,
               embedding <-> (ARRAY[{vals}]::vector) AS distance
        FROM jobs
        WHERE embedding IS NOT NULL
        ORDER BY embedding <-> (ARRAY[{vals}]::vector)
        LIMIT :k;
    """)

    rows = db.execute(sql, {"k": k}).fetchall()

    results = []
    for r in rows:
        results.append({
            "id": r.id,
            "title": r.title,
            "company": r.company,
            "location": r.location,
            "description": r.description,
            "distance": float(r.distance) if r.distance is not None else None,
        })

    return {"query": q, "results": results}



router = APIRouter()

@router.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):

    temp_path = f"temp_images/{file.filename}"
    
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    text = extract_text_from_image(temp_path)

    db = SessionLocal()
    db_obj = ImageText(filename=file.filename, extracted_text=text)
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)

    return {
        "status": "success",
        "file": file.filename,
        "extracted_text": text
    }