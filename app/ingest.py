import pandas as pd
from sqlalchemy.orm import Session
from app.models import Job

def ingest_dataframe(df: pd.DataFrame, db: Session):
    """
    Ingest a pandas DataFrame into the jobs table.
    Accepts common column name variations and commits all rows in one transaction.
    """
    # Map lowercased CSV column names to actual column names
    cols = {c.lower(): c for c in df.columns}
    def get_col(candidates):
        for c in candidates:
            if c in cols:
                return cols[c]
        return None

    title_col = get_col(["title","job_title","jobtitle"])
    company_col = get_col(["company","employer"])
    location_col = get_col(["location","city"])
    desc_col = get_col(["description","job_description","jobdesc","job"])
    salary_col = get_col(["salary","pay","compensation"])

    inserted = 0
    for _, row in df.iterrows():
        title = str(row.get(title_col, ""))[:255] if title_col else ""
        company = str(row.get(company_col, ""))[:255] if company_col else ""
        location = str(row.get(location_col, ""))[:255] if location_col else ""
        description = str(row.get(desc_col, "")) if desc_col else ""
        salary = None
        if salary_col:
            s = row.get(salary_col)
            try:
                salary = float(s) if s not in (None, "", "nan") else None
            except Exception:
                salary = None

        job = Job(
            title=title,
            company=company,
            location=location,
            description=description,
            salary=salary
        )
        db.add(job)
        inserted += 1

    db.commit()
    return inserted
