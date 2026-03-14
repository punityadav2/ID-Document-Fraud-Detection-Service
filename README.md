# ID Document Fraud Detection Service - Getting Started

## Quick Start

### 1. Install Dependencies

```bash
# Navigate to project directory
cd task

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 2. Install System Dependencies

#### Ollama (Local LLM)
- Download: https://ollama.ai
- Install and run: `ollama serve`
- Download model: `ollama pull llama2` (one-time, ~4GB)

#### Tesseract OCR
- **Windows:** Download installer from [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract)
- **macOS:** `brew install tesseract`
- **Linux:** `sudo apt-get install tesseract-ocr`

### 3. Configure Environment

Copy `.env.example` to `.env` and update paths if needed:

```bash
# Windows example
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama2
```

### 4. Start Services

**Terminal 1 - Ollama Server:**
```bash
ollama serve
# Keep this running!
```

**Terminal 2 - Flask App:**
```bash
# Activate venv first
venv\Scripts\activate

# Run app
python app.py
```

**Open Browser:**
Visit http://localhost:5000

### 5. Upload and Analyze

1. Click upload area or drag & drop an ID document image
2. Wait for validation and quality check
3. Automatic analysis begins:
   - Metadata extraction
   - Tampering detection (ELA, edges, copy-move)
   - OCR text analysis
   - Risk scoring
4. View detailed report with findings and risk assessment

---

## Project Structure

```
task/
├── app.py                    # Main Flask application
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variables template
├── .env                    # Your local config (not in git)
│
├── app/
│   ├── templates/
│   │   └── index.html      # Web UI
│   ├── static/             # Static files
│
├── modules/                # Analysis modules
│   ├── image_validator.py      # File validation
│   ├── metadata_extractor.py   # EXIF & metadata
│   ├── visual_analyzer.py      # ELA, edge detection, tampering
│   ├── ocr_processor.py        # Tesseract OCR
│   ├── ollama_analyzer.py      # LLM integration
│   ├── report_generator.py     # Report compilation & scoring
│   └── __init__.py
│
├── uploads/                # Uploaded documents (temp)
│
└── Documentation:
    ├── PROJECT_DESIGN_REVIEW.md
    ├── SETUP_GUIDE_FREE_TOOLS.md
    ├── FREE_TOOLS_ARCHITECTURE.md
    └── README.md (this file)
```

---

## API Endpoints

### Upload Document
```
POST /api/upload
Content-Type: multipart/form-data

Response:
{
  "status": "success",
  "file": {
    "name": "image.jpg",
    "size_mb": 2.5,
    "dimensions": "1920x1080",
    "format": "JPEG"
  },
  "quality": {
    "quality_level": "good",
    "brightness": 128.5,
    "contrast": 42.3,
    "sharpness": 8.7
  },
  "file_path": "./uploads/123456_abc123.jpg"
}
```

### Analyze Document
```
POST /api/analyze
Content-Type: application/json

Request:
{
  "file_path": "./uploads/123456_abc123.jpg"
}

Response:
{
  "status": "success",
  "risk_level": "medium",
  "risk_score": 62.5,
  "findings": [
    {
      "category": "tampering",
      "signal": "ela_high_error",
      "severity": "high",
      "reasoning": "High error level: 18.5%"
    }
  ],
  "summary": "Document exhibits MODERATE fraud indicators...",
  "timestamp": "2026-03-14T10:30:00Z"
}
```

### Health Check
```
GET /health

Response:
{
  "status": "healthy",
  "timestamp": "2026-03-14T10:30:00Z",
  "service": "ID Document Fraud Detection"
}
```

---

## Analysis Features

### 1. Image Validation
- ✅ Format detection (JPG, PNG, BMP, GIF, WebP)
- ✅ Size validation (max 10MB)
- ✅ Quality assessment (brightness, contrast, sharpness)
- ✅ Dimension checking

### 2. Metadata Extraction
- EXIF data extraction
- ICC profile analysis
- Compression detection
- Color statistics

### 3. Tampering Detection
- **ELA (Error Level Analysis)** - Re-compression artifacts
- **Edge Detection** - Cut/paste regions
- **Copy-Move Detection** - Harris corner analysis
- **Histogram Analysis** - Color splicing detection
- **Blur Detection** - Laplacian variance
- **Uneven Blur** - Grid-based analysis

### 4. Text Analysis (OCR)
- Text extraction via Tesseract
- Text region mapping
- Alignment consistency
- Font consistency
- Confidence scoring

### 5. Risk Scoring
- Weighted signal analysis
- Critical/Moderate/Minor signals
- 0-100 scale
- Risk level: Low/Medium/High

---

## Troubleshooting

### Ollama Connection Error
```
Error: Cannot connect to Ollama

Solution:
1. Make sure Ollama is running: ollama serve
2. Check: http://localhost:11434/api/tags in browser
3. Verify firewall isn't blocking port 11434
```

### Tesseract Not Found
```
Error: TesseractNotFoundError

Solution:
1. Verify installation: tesseract --version
2. Update path in .env: TESSERACT_PATH
3. On Windows, try default: C:\Program Files\Tesseract-OCR\tesseract.exe
```

### Slow Analysis
```
Problem: Takes >60 seconds per document

Solution:
1. Use faster model: ollama run mistral
2. Reduce image size before upload
3. Check available RAM/CPU
4. Enable GPU if available (CUDA)
```

### Memory Issues
```
Error: Out of memory

Solution:
1. Close other applications
2. Reduce image resolution
3. Use lightweight model: mistral
4. Increase virtual memory/paging file
```

---

## Performance Notes

- **First run:** Loads model into memory (~4GB), takes extra time
- **Subsequent runs:** Faster if model stays in memory
- **CPU Analysis:** 20-40 seconds
- **With GPU:** 10-20 seconds
- **Optimal setting:** i5/i7 CPU, 8GB RAM, SSD

---

## Development Notes

### Adding New Analysis Methods

1. Create module in `modules/`
2. Implement analysis function
3. Add to report generation pipeline
4. Update risk scoring if needed
5. Add to Flask `/analyze` endpoint

Example:
```python
# modules/new_analyzer.py
def analyze_feature(file_path):
    return {
        'signal': 'feature_detected',
        'severity': 'medium',
        'confidence': 0.85
    }
```

### Extending Risk Scoring

Edit `modules/report_generator.py`:
```python
SIGNAL_WEIGHTS = {
    'new_signal': 25,  # Weight in fraud detection
}
```

---

## Cost Breakdown

| Tool | Cost | Usage |
|------|------|-------|
| OpenCV | Free | Image processing |
| Tesseract | Free | OCR |
| Ollama | Free | Local LLM |
| Llama 2 | Free | Model |
| Flask | Free | Web framework |
| **Total** | **$0** | **Everything** |

---

## Next Steps

- [ ] Run the app and test with sample documents
- [ ] Adjust risk scoring thresholds based on testing
- [ ] Add more analysis methods as needed
- [ ] Deploy to production server
- [ ] Integrate with document verification systems

---

## Support & Documentation

- **Design Review:** See [PROJECT_DESIGN_REVIEW.md](PROJECT_DESIGN_REVIEW.md)
- **Setup Guide:** See [SETUP_GUIDE_FREE_TOOLS.md](SETUP_GUIDE_FREE_TOOLS.md)
- **Architecture:** See [FREE_TOOLS_ARCHITECTURE.md](FREE_TOOLS_ARCHITECTURE.md)

---

## License & Attributions

This project uses 100% open-source tools:
- Flask (BSD)
- OpenCV (Apache 2.0)
- Tesseract (Apache 2.0)
- Ollama (MIT)
- Llama 2 (Meta Community License)

All analysis methods are based on established document forensics research.

---

**Developed:** March 2026
**Status:** MVP Complete - Ready for Testing
