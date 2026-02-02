from sqlalchemy.orm import Session
from app.models import Job
from app.embedder_local import get_embedding

def index_jobs(db: Session, limit: int = 100):
    rows = db.query(Job).filter(Job.embedding == None).limit(limit).all()
    count = 0
    for job in rows:
        text = "\n\n".join(filter(None, [job.title, job.description]))
        if not text:
            continue
        job.embedding = get_embedding(text)
        count += 1
    db.commit()
    return count