"""
SQLAlchemy ORM models for the AI GPU Soundcheck application.
"""
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class AnalysisReport(Base):
    """
    Represents a single audio analysis report.

    Stores both the raw audio features extracted via DSP and the
    LLM-generated interpretation/diagnosis.
    """
    __tablename__ = "analysis_reports"

    # Primary identifier (UUID v4)
    id = Column(String(36), primary_key=True, index=True)

    # Timestamp
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # File storage path (relative to uploads directory)
    audio_path = Column(String(255), nullable=False)

    # Extracted audio features (JSON blob)
    features_json = Column(Text, nullable=False)

    # LLM-generated analysis fields
    diagnosis_summary = Column(Text, nullable=True)
    detailed_explanation = Column(Text, nullable=True)

    # Risk level: 'likely_harmless', 'monitor', 'seek_support'
    risk_level = Column(String(20), nullable=True)

    # Confidence score (0.0 to 1.0)
    confidence = Column(Float, nullable=True)

    # Formatted text for warranty/RMA purposes
    warranty_report_text = Column(Text, nullable=True)

    # Optional user-provided context
    user_notes = Column(Text, nullable=True)

    def __repr__(self):
        return f"<AnalysisReport(id={self.id}, created_at={self.created_at}, risk_level={self.risk_level})>"
