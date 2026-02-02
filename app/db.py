# app/db.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
# load environment variables
load_dotenv()

# Default fallback
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://azentra_user:azentra_pass@localhost:5432/azentra_db")

# Create engine
engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)

# Session factory
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)

# Base class for models
Base = declarative_base()
