"""
FastAPI main application for AI GPU Soundcheck.

This is the entry point for the backend API server.
"""
import os
import uuid
import json
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import shutil

from database import init_db, get_db
from models import AnalysisReport
from schemas import AnalyzeResponse, ReportResponse, AudioFeatures
from audio_processing import extract_audio_features, validate_audio_file
from llm_client import analyze_with_llm
from pdf_generator import generate_pdf_report


# Initialize FastAPI app
app = FastAPI(
    title="AI Soundcheck for Your GPU",
    description="Analyze GPU audio to identify coil whine, fan issues, and other acoustic anomalies",
    version="1.0.0"
)

# CORS middleware to allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure uploads directory exists
UPLOADS_DIR = Path("./uploads")
UPLOADS_DIR.mkdir(exist_ok=True)

# Allowed audio file extensions
ALLOWED_EXTENSIONS = {".wav", ".mp3", ".ogg", ".m4a", ".flac"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


@app.on_event("startup")
async def startup_event():
    """Initialize database on application startup."""
    init_db()
    print("✓ FastAPI server started successfully")


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "AI Soundcheck for Your GPU",
        "version": "1.0.0"
    }


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_audio(
    file: UploadFile = File(..., description="Audio file (WAV, MP3, OGG, M4A, FLAC)"),
    user_notes: Optional[str] = Form(None, description="Optional context about GPU/situation"),
    db: Session = Depends(get_db)
):
    """
    Upload and analyze GPU audio.

    This endpoint:
    1. Validates and saves the uploaded audio file
    2. Extracts DSP features (loudness, frequencies, etc.)
    3. Calls LLM to interpret features
    4. Saves analysis report to database
    5. Returns structured results

    Args:
        file: Uploaded audio file
        user_notes: Optional user-provided context
        db: Database session (injected)

    Returns:
        AnalyzeResponse: Complete analysis with diagnosis and features

    Raises:
        HTTPException: If file is invalid, too large, or processing fails
    """
    # --- Validation ---
    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Check file size (read content to check)
    file_content = await file.read()
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE / 1024 / 1024:.0f} MB"
        )

    # --- Save file ---
    report_id = str(uuid.uuid4())
    file_path = UPLOADS_DIR / f"{report_id}{file_ext}"

    try:
        with open(file_path, "wb") as f:
            f.write(file_content)

        # Validate it's actually a readable audio file
        if not validate_audio_file(str(file_path)):
            file_path.unlink()  # Delete invalid file
            raise HTTPException(
                status_code=400,
                detail="File appears to be corrupted or not a valid audio file"
            )

    except Exception as e:
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    # --- Audio processing ---
    try:
        features = extract_audio_features(str(file_path))
    except Exception as e:
        file_path.unlink()  # Clean up
        raise HTTPException(status_code=500, detail=f"Audio processing failed: {str(e)}")

    # --- LLM analysis ---
    try:
        llm_result = await analyze_with_llm(features, user_notes)
    except Exception as e:
        # Don't delete file if LLM fails - we can retry later
        raise HTTPException(status_code=500, detail=f"LLM analysis failed: {str(e)}")

    # --- Save to database ---
    try:
        report = AnalysisReport(
            id=report_id,
            audio_path=str(file_path.relative_to(Path.cwd())),
            features_json=features.model_dump_json(),
            diagnosis_summary=llm_result.diagnosis_summary,
            detailed_explanation=llm_result.detailed_explanation,
            risk_level=llm_result.risk_level,
            confidence=llm_result.confidence,
            warranty_report_text=llm_result.warranty_report_text,
            user_notes=user_notes
        )
        db.add(report)
        db.commit()
        db.refresh(report)

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    # --- Build response ---
    return AnalyzeResponse(
        report_id=report.id,
        diagnosis_summary=report.diagnosis_summary,
        detailed_explanation=report.detailed_explanation,
        risk_level=report.risk_level,
        confidence=report.confidence,
        warranty_report_text=report.warranty_report_text,
        features=features,
        shareable_url=f"/report/{report.id}"
    )


@app.get("/api/report/{report_id}", response_model=ReportResponse)
async def get_report(report_id: str, db: Session = Depends(get_db)):
    """
    Retrieve an existing analysis report by ID.

    Args:
        report_id: UUID of the report
        db: Database session (injected)

    Returns:
        ReportResponse: Full report data

    Raises:
        HTTPException: If report not found
    """
    report = db.query(AnalysisReport).filter(AnalysisReport.id == report_id).first()

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    # Parse features from JSON
    try:
        features = AudioFeatures(**json.loads(report.features_json))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse features: {str(e)}")

    return ReportResponse(
        id=report.id,
        created_at=report.created_at,
        diagnosis_summary=report.diagnosis_summary,
        detailed_explanation=report.detailed_explanation,
        risk_level=report.risk_level,
        confidence=report.confidence,
        warranty_report_text=report.warranty_report_text,
        features=features,
        user_notes=report.user_notes
    )


@app.get("/api/report/{report_id}/pdf")
async def download_pdf_report(report_id: str, db: Session = Depends(get_db)):
    """
    Download a PDF version of the analysis report.

    Args:
        report_id: UUID of the report
        db: Database session (injected)

    Returns:
        StreamingResponse: PDF file download

    Raises:
        HTTPException: If report not found or PDF generation fails
    """
    report = db.query(AnalysisReport).filter(AnalysisReport.id == report_id).first()

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    try:
        pdf_buffer = generate_pdf_report(report)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=gpu-soundcheck-report-{report_id}.pdf"
        }
    )


# --- For local development ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
