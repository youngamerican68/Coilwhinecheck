"""
Pydantic schemas for request/response validation.

These models define the shape of data coming in and going out of the API.
"""
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime


# --- Audio Feature Schemas ---

class SpectralProfile(BaseModel):
    """Frequency-domain characteristics of the audio."""
    low_band_energy: float = Field(..., description="Energy in 0-500 Hz (fan noise, rumble)")
    mid_band_energy: float = Field(..., description="Energy in 500-2000 Hz")
    high_band_energy: float = Field(..., description="Energy in 2000-20000 Hz (coil whine range)")
    dominant_frequency_hz: float = Field(..., description="Primary frequency component")
    narrowband_tone_likelihood: float = Field(..., ge=0.0, le=1.0, description="Probability of single-tone coil whine")


class TemporalProfile(BaseModel):
    """Time-domain characteristics of the audio."""
    loudness_variance: float = Field(..., description="Stability of volume over time")
    num_spikes: int = Field(..., description="Count of sudden loud events (clicks/pops)")


class AudioFeatures(BaseModel):
    """Complete set of extracted audio features."""
    duration_seconds: float
    avg_loudness_db: float
    spectral_profile: SpectralProfile
    temporal_profile: TemporalProfile


# --- LLM Analysis Schemas ---

RiskLevel = Literal["likely_harmless", "monitor", "seek_support"]


class LLMAnalysisResult(BaseModel):
    """
    Structured output from LLM analysis.

    This is what the LLM returns after interpreting the audio features.
    """
    diagnosis_summary: str = Field(..., description="2-3 sentence plain-language diagnosis")
    detailed_explanation: str = Field(..., description="1 paragraph technical explanation")
    risk_level: RiskLevel = Field(..., description="Categorization of urgency")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Model confidence in assessment")
    warranty_report_text: str = Field(..., description="Formal paragraph suitable for RMA/support ticket")


# --- API Request/Response Schemas ---

class AnalyzeRequest(BaseModel):
    """Request body for audio analysis (used with multipart form data)."""
    user_notes: Optional[str] = Field(None, description="User-provided context about their GPU/situation")


class AnalyzeResponse(BaseModel):
    """Response from POST /api/analyze."""
    report_id: str
    diagnosis_summary: str
    detailed_explanation: str
    risk_level: RiskLevel
    confidence: float
    warranty_report_text: str
    features: AudioFeatures
    shareable_url: str

    class Config:
        json_schema_extra = {
            "example": {
                "report_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "diagnosis_summary": "This appears to be typical coil whine from the GPU's power delivery system.",
                "detailed_explanation": "The audio shows a sustained high-frequency tone around 6.2 kHz...",
                "risk_level": "likely_harmless",
                "confidence": 0.88,
                "warranty_report_text": "Technical assessment indicates...",
                "features": {},
                "shareable_url": "/report/a1b2c3d4-e5f6-7890-abcd-ef1234567890"
            }
        }


class ReportResponse(BaseModel):
    """Response from GET /api/report/{id}."""
    id: str
    created_at: datetime
    diagnosis_summary: str
    detailed_explanation: str
    risk_level: RiskLevel
    confidence: float
    warranty_report_text: str
    features: AudioFeatures
    user_notes: Optional[str] = None

    class Config:
        from_attributes = True  # Allows creating from ORM models
