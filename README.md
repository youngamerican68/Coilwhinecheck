# AI Soundcheck for Your GPU

An MVP web application that analyzes GPU audio recordings to identify potential issues like coil whine and fan problems using DSP feature extraction combined with LLM interpretation.

## Overview

Non-technical GPU owners often hear unusual noises (coil whine, fan issues, etc.) when running heavy loads and need objective analysis to:

- Understand if the noise is normal or concerning
- Get structured evidence for warranty/RMA conversations
- Reduce anxiety about expensive hardware

This tool provides:

1. **Audio Analysis**: Upload GPU audio recordings
2. **AI Diagnosis**: Get plain-language explanations and risk assessments
3. **Warranty Reports**: Download formatted reports suitable for RMA tickets

## Technology Stack

### Backend
- **Python 3.10+** with FastAPI
- **SQLite** database (SQLAlchemy ORM)
- **Librosa** for audio processing
- **ReportLab** for PDF generation
- **OpenAI/Anthropic** LLM integration (stub for MVP)

### Frontend
- **React 18** with TypeScript
- **Vite** build tool
- **React Router** for navigation
- **Axios** for API calls

## Project Structure

```
Coilwhinecheck/
├── backend/                    # Python FastAPI backend
│   ├── main.py                # App entry point & API routes
│   ├── models.py              # SQLAlchemy ORM models
│   ├── database.py            # DB connection & session
│   ├── schemas.py             # Pydantic request/response models
│   ├── audio_processing.py    # DSP feature extraction
│   ├── llm_client.py          # LLM integration (stub)
│   ├── pdf_generator.py       # PDF report generation
│   ├── requirements.txt       # Python dependencies
│   └── uploads/               # Audio file storage (created at runtime)
│
├── frontend/                  # React + TypeScript frontend
│   ├── src/
│   │   ├── pages/            # Home & Report pages
│   │   ├── components/       # Reusable UI components
│   │   ├── services/         # API client
│   │   ├── types/            # TypeScript definitions
│   │   ├── App.tsx           # Main app with routing
│   │   └── main.tsx          # Vite entry point
│   ├── package.json
│   └── vite.config.ts
│
└── ARCHITECTURE.md            # Detailed system design
```

## Quick Start

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** and npm
- **Git**

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize database:**
   The database will be automatically created on first run. To manually initialize:
   ```bash
   python -c "from database import init_db; init_db()"
   ```

5. **Run the development server:**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

   The API will be available at `http://localhost:8000`

6. **View API documentation:**
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Run the development server:**
   ```bash
   npm run dev
   ```

   The app will be available at `http://localhost:5173`

### Running Both Services

Open two terminal windows:

**Terminal 1 (Backend):**
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm run dev
```

Then open your browser to `http://localhost:5173`

## API Endpoints

### `POST /api/analyze`
Upload and analyze an audio file.

**Request:**
- `file`: Audio file (WAV, MP3, OGG, M4A, FLAC)
- `user_notes` (optional): Context about GPU/situation

**Response:**
```json
{
  "report_id": "uuid",
  "diagnosis_summary": "...",
  "risk_level": "likely_harmless" | "monitor" | "seek_support",
  "confidence": 0.85,
  "features": { ... },
  "shareable_url": "/report/uuid"
}
```

### `GET /api/report/{report_id}`
Retrieve an existing report.

### `GET /api/report/{report_id}/pdf`
Download PDF version of the report.

## Audio Feature Extraction

The system analyzes uploaded audio and extracts:

### Spectral Features
- **Low band (0-500 Hz)**: Fan noise, rumble
- **Mid band (500-2000 Hz)**: General operation
- **High band (2-20 kHz)**: Coil whine range
- **Dominant frequency**: Primary tone
- **Narrowband tone likelihood**: Indicates single-tone coil whine

### Temporal Features
- **Loudness variance**: Stability over time
- **Acoustic spikes**: Sudden loud events (clicks, pops)

## LLM Integration

### Current Status (MVP)
The `llm_client.py` module contains a **mock implementation** that generates reasonable responses based on feature heuristics. This allows full functionality without API keys.

### Enabling Real LLM Analysis

To use OpenAI or Anthropic:

1. **Install the client library:**
   ```bash
   # For OpenAI
   pip install openai

   # For Anthropic
   pip install anthropic
   ```

2. **Set your API key:**
   ```bash
   # Create .env file in backend/
   echo "OPENAI_API_KEY=sk-..." > .env
   # OR
   echo "ANTHROPIC_API_KEY=sk-ant-..." > .env
   ```

3. **Uncomment the implementation** in `backend/llm_client.py`:
   - For OpenAI: Uncomment `_analyze_with_openai()`
   - For Anthropic: Uncomment `_analyze_with_anthropic()`

4. **Update the `analyze_with_llm()` function** to call the real implementation instead of `_generate_mock_response()`.

## Development

### Backend Development

**Run tests (when implemented):**
```bash
pytest
```

**Database migrations (if using Alembic):**
```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
```

**Check code formatting:**
```bash
black .
flake8 .
```

### Frontend Development

**Type checking:**
```bash
npm run build  # Runs tsc before build
```

**Linting:**
```bash
npm run lint
```

**Production build:**
```bash
npm run build
# Output in dist/
```

## Deployment

### Simple VPS Deployment

1. **Backend (Gunicorn + Uvicorn workers):**
   ```bash
   pip install gunicorn
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```

2. **Frontend (build static files):**
   ```bash
   npm run build
   # Serve dist/ with Nginx or similar
   ```

3. **Nginx reverse proxy example:**
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;

       # Frontend
       location / {
           root /path/to/frontend/dist;
           try_files $uri $uri/ /index.html;
       }

       # Backend API
       location /api {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

### Platform Deployment (Render, Fly.io, etc.)

Both backend and frontend can be deployed to modern PaaS platforms. See their respective documentation for Python (FastAPI) and Node.js (Vite) apps.

## File Upload Limits

- **Maximum file size**: 50 MB
- **Allowed formats**: WAV, MP3, OGG, M4A, FLAC
- **Maximum duration**: 5 minutes (enforced during validation)

## Security Considerations

For MVP:
- No authentication (anonymous sessions)
- Basic file validation (type, size)
- CORS enabled for all origins (restrict in production)

For production:
- Add user authentication
- Implement rate limiting
- Restrict CORS origins
- Add HTTPS
- Move to cloud storage (S3/R2) for uploads
- Switch to PostgreSQL for database

## Future Enhancements

- [ ] User accounts and login
- [ ] Browser-based audio recording (MediaRecorder API)
- [ ] Cloud file storage (S3/Cloudflare R2)
- [ ] PostgreSQL database
- [ ] Email delivery of reports
- [ ] Comparison view (multiple recordings)
- [ ] Community noise database
- [ ] Mobile app

## Legal Disclaimer

This tool provides informational analysis only and is not a hardware diagnostic or safety guarantee. Always consult your GPU manufacturer or a professional technician for definitive assessment.

## License

MIT License - see LICENSE file for details

## Contributing

This is an MVP project. Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues, questions, or feature requests, please open a GitHub issue.

---

**Built with** ❤️ **for GPU enthusiasts and hobbyists**
