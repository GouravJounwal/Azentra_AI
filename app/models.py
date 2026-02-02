# app/models.py
from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector

from app.db import Base  # use the project's single Base (do NOT redeclare it)
from sqlalchemy.dialects.postgresql import JSONB
import datetime
from sqlalchemy import Column, Integer, String, Text
from app.database import Base

class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    embedding = Column(Vector(384), nullable=True)
    title = Column(String(255), index=True)
    company = Column(String(255), index=True)
    location = Column(String(255), index=True)
    description = Column(Text)
    salary = Column(Float, nullable=True)
    seniority = Column(String(50), nullable=True)

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True)
    source = Column(String, nullable=False)
    reference_id = Column(Integer, nullable=True)
    text = Column(Text, nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())

    entities = relationship("Entity", back_populates="document", cascade="all, delete-orphan")
    keywords = relationship("Keyword", back_populates="document", cascade="all, delete-orphan")

class Entity(Base):
    __tablename__ = "entities"
    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"))
    text = Column(String, nullable=False)
    label = Column(String, nullable=False)
    start_char = Column(Integer)
    end_char = Column(Integer)

    document = relationship("Document", back_populates="entities")

class Keyword(Base):
    __tablename__ = "keywords"
    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"))
    keyword = Column(String, nullable=False)
    lemma = Column(String)
    pos = Column(String)

    document = relationship("Document", back_populates="keywords")
class ImageText(Base):
    __tablename__ = "image_text"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255))
    extracted_text = Column(Text)