# AI Soundcheck for Your GPU - Architecture

## Project Overview
MVP web application that analyzes GPU audio recordings to identify potential issues (coil whine, fan problems) using DSP feature extraction + LLM interpretation.

## Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.10+)
- **Database**: SQLite with SQLAlchemy ORM
- **Audio Processing**: librosa + soundfile
- **LLM Integration**: Abstracted client supporting OpenAI/Anthropic (stub for MVP)
- **PDF Generation**: reportlab (for downloadable reports)

### Frontend
- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **Styling**: CSS Modules (keeping it simple for MVP)

## Directory Structure

```
Coilwhinecheck/
├── backend/
│   ├── main.py                 # FastAPI app entry point
│   ├── database.py             # DB connection and session management
│   ├── models.py               # SQLAlchemy ORM models
│   ├── schemas.py              # Pydantic request/response models
│   ├── audio_processing.py     # Feature extraction logic
│   ├── llm_client.py           # LLM integration (OpenAI/Anthropic stub)
│   ├── pdf_generator.py        # PDF report generation
│   ├── requirements.txt        # Python dependencies
│   ├── uploads/                # Local file storage (created at runtime)
│   └── app.db                  # SQLite database (created at runtime)
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx             # Main app component with routing
│   │   ├── main.tsx            # Vite entry point
│   │   ├── pages/
│   │   │   ├── Home.tsx        # Landing + upload page
│   │   │   └── Report.tsx      # Report display page
│   │   ├── components/
│   │   │   ├── AudioUpload.tsx # File upload component
│   │   │   └── RiskBadge.tsx   # Risk level indicator
│   │   ├── services/
│   │   │   └── api.ts          # API client
│   │   └── types/
│   │       └── index.ts        # TypeScript type definitions
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
│
└── README.md                   # Setup and run instructions
```

## Database Schema

### `analysis_reports` Table
```sql
CREATE TABLE analysis_reports (
    id VARCHAR(36) PRIMARY KEY,           -- UUID v4
    created_at DATETIME NOT NULL,
    audio_path VARCHAR(255) NOT NULL,     -- Relative path to uploaded file
    features_json TEXT NOT NULL,          -- JSON blob of extracted features
    diagnosis_summary TEXT,
    detailed_explanation TEXT,
    risk_level VARCHAR(20),               -- Enum: likely_harmless, monitor, seek_support
    confidence FLOAT,                     -- 0.0 to 1.0
    warranty_report_text TEXT,
    user_notes TEXT                       -- Optional context from user
);
```

## API Endpoints

### POST /api/analyze
**Purpose**: Upload audio and get analysis

**Request**:
- `multipart/form-data`
- Fields:
  - `file`: Audio file (WAV, MP3, OGG)
  - `user_notes` (optional): String describing context

**Response** (200):
```json
{
  "report_id": "uuid-string",
  "diagnosis_summary": "This appears to be typical coil whine...",
  "detailed_explanation": "...",
  "risk_level": "likely_harmless",
  "confidence": 0.85,
  "warranty_report_text": "...",
  "features": { /* extracted audio features */ },
  "shareable_url": "/report/uuid-string"
}
```

### GET /api/report/{report_id}
**Purpose**: Retrieve existing report

**Response** (200):
```json
{
  "id": "uuid-string",
  "created_at": "2025-11-17T10:30:00",
  "diagnosis_summary": "...",
  "detailed_explanation": "...",
  "risk_level": "monitor",
  "confidence": 0.72,
  "warranty_report_text": "...",
  "features": { /* extracted audio features */ },
  "user_notes": "Running model on RTX 4090..."
}
```

### GET /api/report/{report_id}/pdf
**Purpose**: Download PDF report

**Response**:
- Content-Type: `application/pdf`
- Attachment with filename `gpu-soundcheck-report-{report_id}.pdf`

## Audio Feature Extraction Pipeline

1. **Load Audio**: Convert to mono, resample to 22050 Hz
2. **Compute Features**:
   - Duration (seconds)
   - Average loudness (RMS in dB)
   - Spectral profile:
     - Low band (0-500 Hz): Fan noise, rumble
     - Mid band (500-2000 Hz): General operation
     - High band (2000-20000 Hz): Coil whine territory
     - Dominant frequency
     - Narrowband tone likelihood (indicates coil whine)
   - Temporal profile:
     - Loudness variance (stability indicator)
     - Number of spikes (clicking/bearing issues)

## LLM Integration Architecture

### Abstraction Layer
The `llm_client.py` module provides a generic interface that can swap between:
- OpenAI (GPT-4, GPT-4 Turbo)
- Anthropic (Claude 3.5 Sonnet)

### Analysis Prompt Structure
```
You are an expert in GPU hardware acoustics. Analyze this audio recording of a GPU under load.

Features extracted:
{features_json}

User context:
{user_notes}

Provide:
1. Brief diagnosis (2-3 sentences)
2. Detailed explanation (1 paragraph)
3. Risk level: likely_harmless | monitor | seek_support
4. Confidence: 0.0 to 1.0
5. Warranty report text (formal paragraph for RMA)
```

## Deployment Considerations (MVP)

### Local Development
- Backend: `uvicorn main:app --reload --host 0.0.0.0 --port 8000`
- Frontend: `npm run dev` (Vite dev server on port 5173)

### Production (Simple VPS)
- Backend: Gunicorn + Uvicorn workers
- Frontend: Build static assets (`npm run build`), serve via Nginx
- Reverse proxy: Nginx handles `/api/*` → backend, `/*` → frontend static files
- File storage: Keep local for MVP, migrate to S3/R2 later
- Database: SQLite is fine for MVP, migrate to PostgreSQL if scaling

## Security & Legal

### MVP Security
- No authentication (anonymous sessions)
- File upload validation:
  - Max size: 50 MB
  - Allowed extensions: .wav, .mp3, .ogg, .m4a
  - MIME type verification
- Rate limiting: Basic IP-based throttling (e.g., 10 uploads/hour)

### Legal Disclaimer
Displayed on report pages:
> "This tool provides informational analysis only and is not a hardware diagnostic or safety guarantee. Always consult your GPU manufacturer or a professional technician for definitive assessment."

## Future Enhancements (Post-MVP)
- User accounts and login
- Audio recording in browser (MediaRecorder API)
- S3/Cloudflare R2 file storage
- PostgreSQL database
- Email delivery of reports
- Comparison view (upload multiple recordings)
- Community noise database (aggregate anonymized patterns)
