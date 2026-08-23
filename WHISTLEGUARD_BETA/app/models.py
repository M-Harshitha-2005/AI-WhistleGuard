from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float, Table
from sqlalchemy.orm import relationship
from .database import Base

class Case(Base):
    __tablename__ = "cases"
    id = Column(Integer, primary_key=True)
    case_id = Column(String(32), unique=True, index=True, nullable=False)
    title = Column(String(255), default="Anonymous complaint")
    status = Column(String(50), default="Submitted")
    reporter_token_hash = Column(String(128), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    complaint = relationship("Complaint", back_populates="case", uselist=False, cascade="all, delete-orphan")
    evidence = relationship("Evidence", back_populates="case", cascade="all, delete-orphan")
    claims = relationship("Claim", back_populates="case", cascade="all, delete-orphan")
    events = relationship("TimelineEvent", back_populates="case", cascade="all, delete-orphan")
    messages = relationship("Message", back_populates="case", cascade="all, delete-orphan")
    analyses = relationship("Analysis", back_populates="case", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="case", cascade="all, delete-orphan")

class Complaint(Base):
    __tablename__ = "complaints"
    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    original_text = Column(Text, nullable=False)
    redacted_text = Column(Text, nullable=False)
    pii_found = Column(Text, default="")
    case = relationship("Case", back_populates="complaint")

class Evidence(Base):
    __tablename__ = "evidence"
    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    media_type = Column(String(40), nullable=False)
    storage_path = Column(Text, nullable=False)
    extracted_text = Column(Text, default="")
    analysis_summary = Column(Text, default="")
    confidence = Column(Float, default=0.0)
    sha256 = Column(String(64), default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    case = relationship("Case", back_populates="evidence")

class Claim(Base):
    __tablename__ = "claims"
    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    text = Column(Text, nullable=False)
    claim_type = Column(String(40), default="Reported allegation")
    status = Column(String(40), default="Unverified")
    confidence = Column(Float, default=0.0)
    case = relationship("Case", back_populates="claims")
    evidence_links = relationship("ClaimEvidence", back_populates="claim", cascade="all, delete-orphan")

class TimelineEvent(Base):
    __tablename__ = "timeline_events"
    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    event_date = Column(String(80), default="Unspecified")
    description = Column(Text, nullable=False)
    source = Column(String(255), default="Complaint")
    case = relationship("Case", back_populates="events")

class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    sender = Column(String(30), nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    case = relationship("Case", back_populates="messages")

class Analysis(Base):
    __tablename__ = "analyses"
    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    category = Column(String(50), nullable=False)
    result = Column(Text, nullable=False)
    structured_json = Column(Text, default="")
    confidence = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    case = relationship("Case", back_populates="analyses")


class ClaimEvidence(Base):
    __tablename__ = "claim_evidence"
    id = Column(Integer, primary_key=True)
    claim_id = Column(Integer, ForeignKey("claims.id"), nullable=False)
    evidence_id = Column(Integer, ForeignKey("evidence.id"), nullable=False)
    relation = Column(String(30), default="INCONCLUSIVE")
    confidence = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    claim = relationship("Claim", back_populates="evidence_links")
    evidence = relationship("Evidence")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=False)
    action = Column(String(80), nullable=False)
    detail = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    case = relationship("Case", back_populates="audit_logs")
