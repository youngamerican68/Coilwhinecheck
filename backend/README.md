# Backend - AI GPU Soundcheck

FastAPI backend for audio analysis and LLM-powered diagnosis.

## Setup

### 1. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment (Optional)

Create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env` to add your LLM API keys (when ready):

```
OPENAI_API_KEY=sk-...
# OR
ANTHROPIC_API_KEY=sk-ant-...
```

### 4. Initialize Database

The database will be created automatically on first run. To manually initialize:

```bash
python -c "from database import init_db; init_db()"
```

### 5. Run Development Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Or run directly:

```bash
python main.py
```

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Project Structure

```
backend/
├── main.py                 # FastAPI app & routes
├── database.py             # DB connection & session
├── models.py               # SQLAlchemy ORM models
├── schemas.py              # Pydantic models
├── audio_processing.py     # DSP feature extraction
├── llm_client.py           # LLM integration
├── pdf_generator.py        # PDF reports
├── requirements.txt        # Dependencies
└── uploads/                # File storage (gitignored)
```

## Testing Audio Analysis

### Using curl

```bash
curl -X POST "http://localhost:8000/api/analyze" \
  -F "file=@path/to/audio.wav" \
  -F "user_notes=RTX 4090 under load"
```

### Using Python

```python
import requests

with open('audio.wav', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/analyze',
        files={'file': f},
        data={'user_notes': 'RTX 4090 running LLM inference'}
    )

print(response.json())
```

## Enabling Real LLM Integration

The default implementation uses mock responses. To enable real LLM analysis:

1. **Install the client:**
   ```bash
   pip install openai  # or anthropic
   ```

2. **Set API key in `.env`:**
   ```
   OPENAI_API_KEY=sk-...
   ```

3. **Uncomment implementation in `llm_client.py`:**
   - Find `_analyze_with_openai()` or `_analyze_with_anthropic()`
   - Uncomment the implementation
   - Update `analyze_with_llm()` to use it instead of mock

## Database

- **Type**: SQLite (file-based)
- **Location**: `./app.db`
- **ORM**: SQLAlchemy

To inspect the database:

```bash
sqlite3 app.db
.tables
.schema analysis_reports
SELECT * FROM analysis_reports;
```

## Production Deployment

```bash
# Install Gunicorn
pip install gunicorn

# Run with multiple workers
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Audio Processing Details

### Supported Formats
- WAV, MP3, OGG, M4A, FLAC

### Features Extracted
- **Duration** (seconds)
- **Average loudness** (RMS in dB)
- **Spectral profile**:
  - Low band (0-500 Hz): Fan noise
  - Mid band (500-2000 Hz): General operation
  - High band (2-20 kHz): Coil whine range
  - Dominant frequency
  - Narrowband tone likelihood
- **Temporal profile**:
  - Loudness variance (stability)
  - Acoustic spikes (clicks/pops)

## Troubleshooting

### Import Errors

Make sure virtual environment is activated and dependencies are installed:

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Database Errors

Delete and recreate the database:

```bash
rm app.db
python -c "from database import init_db; init_db()"
```

### Audio Processing Errors

Ensure librosa and soundfile are properly installed:

```bash
pip install --upgrade librosa soundfile
```

On some systems, you may need system dependencies:

```bash
# Ubuntu/Debian
sudo apt-get install libsndfile1

# macOS
brew install libsndfile
```
