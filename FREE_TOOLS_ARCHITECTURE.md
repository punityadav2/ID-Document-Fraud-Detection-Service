# ID Document Fraud Detection - Free Tools Architecture

## System Flow Diagram

```
┌────────────────────────────────────────────────────────────────┐
│                      USER INTERFACE (Web)                      │
│                   (HTML/CSS/Javascript)                         │
│              http://localhost:5000                             │
└────────────────────┬─────────────────────────────────────────┘
                     │
                     ▼ (Upload Image)
┌────────────────────────────────────────────────────────────────┐
│                    FLASK WEB SERVER                             │
│                   (Local: Port 5000)                           │
│  - Route: POST /analyze                                        │
│  - Route: GET /report                                          │
│  - Route: GET /health                                          │
└──────┬──────────────────────────────┬───────────────────┬──────┘
       │                              │                   │
       ▼                              ▼                   ▼
┌──────────────────┐    ┌──────────────────────┐   ┌──────────────┐
│  Image Upload    │    │  Validation Module   │   │ Error Handler│
│  & Storage       │    │  - Format check      │   │              │
│                  │    │  - Size check        │   │              │
│  Module:         │    │  - Quality check     │   │              │
│  - Flask-upload  │    │                      │   │              │
│                  │    │  Libs:               │   │              │
│                  │    │  - PIL/Pillow        │   │              │
└────────┬─────────┘    │  - OpenCV            │   └──────────────┘
         │              │                      │
         └──────────────┤ Returns: OK/ERROR    │
                        └──────────┬───────────┘
                                   │ (Valid)
                                   ▼
                    ┌──────────────────────────┐
                    │  IMAGE ANALYSIS MODULE   │
                    │     (Multi-threaded)     │
                    └───┬───────────┬──────┬───┘
                        │           │      │
┌───────────────────────┴─┐  ┌──────┴─┐ ┌─┴──────┐
│  PHASE 1: Metadata    │  │ PHASE 2:│ │PHASE 3:│
│  Extraction           │  │  Visual │ │ Forgery│
│                       │  │ Analysis│ │ Score  │
│  - EXIF data          │  │         │ │ Calc   │
│  - ICC profiles       │  │ - ELA   │ │        │
│  - Color info         │  │ - Edges │ │        │
│  - Compression type   │  │ - Histo │ │        │
│                       │  │ - Blur  │ │        │
│  Libs:                │  │         │ │        │
│  - PIL/Pillow         │  │ Libs:   │ │ Libs:  │
│  - piexif             │  │ - OpenCV│ │ - Calc │
│                       │  │ - NumPy │ │ - Algo │
└───────────┬───────────┘  │ - SciPy │ │        │
            │              │         │ │        │
            │              └────┬────┘ └────┬───┘
            └──────────────────┬───────────┬┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │  OCR TEXT ANALYSIS   │
                    │   (Tesseract-OCR)    │
                    │                      │
                    │  - Extract text      │
                    │  - Verify alignment  │
                    │  - Check consistency │
                    │  - Font analysis     │
                    │                      │
                    │  Libs:               │
                    │  - pytesseract       │
                    │  - Tesseract binary  │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │  LLM ANALYSIS (AI)   │
                    │  Ollama + Llama 2    │
                    │  (Local: Port 11434) │
                    │                      │
                    │  Sends structured    │
                    │  prompt with:        │
                    │  - Image features    │
                    │  - Metadata info     │
                    │  - Extracted text    │
                    │  - Visual findings   │
                    │                      │
                    │  Gets back:          │
                    │  - Risk assessment   │
                    │  - Reasoning         │
                    │  - Detailed findings │
                    │                      │
                    │  Libs:               │
                    │  - requests (HTTP)   │
                    │  - json (parsing)    │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │  REPORT GENERATION   │
                    │                      │
                    │  - Aggregate all     │
                    │    findings          │
                    │  - Calculate scores  │
                    │  - Generate JSON     │
                    │  - Create summary    │
                    │                      │
                    │  Libs:               │
                    │  - json              │
                    │  - jinja2            │
                    └──────────┬───────────┘
                               │
                               ▼
┌────────────────────────────────────────────────────────────────┐
│              JSON RESPONSE TO WEB SERVER                        │
│  {                                                             │
│    "status": "success",                                        │
│    "document_type": "passport",                                │
│    "risk_level": "medium",                                     │
│    "risk_score": 62.5,                                         │
│    "findings": [...],                                          │
│    "summary": "...",                                           │
│    "timestamp": "2026-03-13T10:30:00Z"                        │
│  }                                                             │
└────────────────────┬─────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│            WEB INTERFACE - DISPLAY RESULTS                      │
│  ✓ Risk gauge (Low/Medium/High)                               │
│  ✓ Risk score percentage                                       │
│  ✓ Document type detected                                      │
│  ✓ Detailed findings table                                     │
│  ✓ AI reasoning explanation                                    │
│  ✓ Export as PDF/JSON                                          │
└────────────────────────────────────────────────────────────────┘
```

---

## Free Tools Dependency Graph

```
┌─────────────────────────────────────────────────────────────┐
│                    FLASK Web Framework                       │
│                    (Route Handling)                          │
└──┬──────────────────────────────────────────────────────────┘
   │
   ├─────────────────┬─────────────────┬──────────────────────┐
   │                 │                 │                      │
   ▼                 ▼                 ▼                       ▼
┌──────────┐   ┌──────────┐   ┌──────────────┐    ┌──────────────┐
│ PIL      │   │ OpenCV   │   │ Tesseract    │    │ Ollama       │
│ (Pillow) │   │ (CV2)    │   │ (pytesseract)│    │ HTTP Client  │
└──────────┘   └────┬─────┘   │              │    │              │
   │                │         │              │    │              │
   │                │         │              │    │              │
   │       ┌────────┘         │              │    │              │
   │       │                  │              │    │              │
   ▼       ▼                  ▼              │    │              │
┌───────────────────┐   ┌─────────────┐     │    │              │
│ NumPy + SciPy     │   │ piexif      │     │    │              │
│ (Math/Stats)      │   │ (EXIF data) │     │    │              │
└─────────┬─────────┘   └─────────────┘     │    │              │
          │                                  │    │              │
          └──────────────┬─────────────────┬─┘    ▼              │
                         │                 │  ┌────────────┐     │
                         ▼                 │  │ requests   │     │
                    ┌──────────┐           │  │ (HTTP)     │     │
                    │ scikit-  │           │  └─────┬──────┘     │
                    │ image    │           │        │            │
                    │ (skimage)│           │        ▼            │
                    └──────────┘           │   ┌──────────────┐  │
                         │                 │   │ json parser  │  │
                         └────────┬────────┤   └──────────────┘  │
                                  │        │                     │
                                  ▼        ▼                     ▼
                    ┌─────────────────────────────────────────┐
                    │  Local Analysis Engines Complete        │
                    │  (No API calls, No costs)               │
                    └─────────────────────────────────────────┘
```

---

## Resource Requirements

### CPU/Memory (Baseline)
- **RAM:** 4GB minimum (8GB recommended)
- **CPU:** 2+ cores
- **Disk:** 10GB (includes Ollama models)

### With GPU (Optional)
- **NVIDIA GPU:** 4GB+ VRAM (if using GPU acceleration for Ollama)
- **CUDA Toolkit:** 12.x (if GPU available)

### Network
- **Internet:** Only needed for initial setup (downloading models)
- **Runtime:** Completely offline - no internet required

---

## Performance Characteristics

### Analysis Time Breakdown

| Phase | Time (CPU) | Time (GPU) | Tool |
|-------|-----------|-----------|------|
| Image Upload & Validation | <1s | <1s | Flask + PIL |
| Metadata Extraction | 1-2s | 1-2s | PIL/piexif |
| ELA & Visual Analysis | 2-3s | 2-3s | OpenCV + NumPy |
| OCR Text Extraction | 3-5s | 3-5s | Tesseract |
| LLM Analysis (Llama 2) | 15-30s | 5-10s | Ollama |
| Report Generation | 1-2s | 1-2s | Python |
| **TOTAL** | **22-43s** | **13-23s** | Combined |

**Note:** First request takes 2-3x longer (model initialization). With GPU, can optimize to <15s.

---

## Free Tools Comparison

| Tool | Purpose | License | Why Free? | Alternative |
|------|---------|---------|-----------|-------------|
| OpenCV | Computer Vision | Apache 2.0 | Open-source | Commercial: Halcon |
| Tesseract | OCR | Apache 2.0 | Open-source | Paid: ABBYY |
| Ollama | Local LLM | MIT | Open-source | Paid: OpenAI API |
| Llama 2 | LLM Model | CC Community | Meta's model | Commerce models |
| Flask | Web Framework | BSD | Open-source | Paid: Django Enterprise|
| NumPy/SciPy | Scientific Computing | BSD | Open-source | Paid: MATLAB |
| PIL/Pillow | Image Processing | HPND | Open-source | Paid: Adobe SDK |

---

## No API Keys Required

This architecture uses **ZERO external APIs**:
- ❌ No OpenAI API key needed
- ❌ No Google Cloud credentials needed
- ❌ No AWS keys needed
- ❌ No Azure credentials needed
- ❌ No authentication required
- ❌ No rate limits
- ❌ No usage costs
- ✅ 100% Local execution

---

## Data Privacy

```
User Image
     │
     ├─ Stays on your machine
     ├─ Processed locally
     ├─ Never sent to cloud
     ├─ Not stored permanently
     └─ Can be deleted after analysis
```

All processing happens locally:
- Flask server: Your machine
- Image analysis: Your machine
- Ollama LLM: Your machine
- OCR engine: Your machine
- Database: Your machine (optional)

---

## Scaling Considerations

### Single Machine (Current):
- Works fine for 5-10 documents per day
- Simple to deploy and test

### Adding Queue System:
```
Input Queue → Worker Pool → Output Queue → Display
    ↑              ↓
   User         Analysis
```
Uses: Python `queue` or `Celery` (free)

### Multi-Worker Setup:
```
Server 1 (Ollama) ─┐
Server 2 (OCR)    ├─→ Load Balancer ←─ Web Server
Server 3 (CV)     ┘
```
Uses: Docker + docker-compose (free)

---

## Quick Tool Reference

### Installation Paths

**Minimal Setup (Core):**
```
Flask + PIL/OpenCV → Basic analysis
```

**Standard Setup (Recommended):**
```
Flask + PIL + OpenCV + Tesseract + Ollama → Full analysis
```

**Enhanced Setup (Best):**
```
Flask + PIL + OpenCV + Tesseract + Ollama + scikit-image → Advanced features
```

---

## Environment Variables Summary

```bash
# Tesseract (Windows example)
TESSERACT_EXE=C:\Program Files\Tesseract-OCR\tesseract.exe

# Ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama2

# Flask
FLASK_ENV=development
FLASK_DEBUG=true

# Application
MAX_FILE_SIZE=10485760
UPLOAD_DIRECTORY=./uploads
LOG_LEVEL=INFO
```

---

## Command Reference

```bash
# Start Ollama Server
ollama serve

# List available models
ollama list

# Download a model
ollama pull llama2
ollama pull mistral

# Test Ollama directly
ollama run llama2 "Test prompt"

# Verify Tesseract
tesseract --version

# Verify OpenCV
python -c "import cv2; print(cv2.__version__)"

# Start Flask app
python app.py

# Run verification script
python verify_setup.py
```

---

## Cost Analysis

| Component | Cost | Notes |
|-----------|------|-------|
| Hardware | Already owned | Uses existing PC/Mac/Linux |
| Software | $0 | 100% open-source |
| API calls | $0 | Everything runs locally |
| Hosting | Optional | Deploy on own server |
| **Total Annual Cost** | **$0** | Completely free |

---

## Next Steps

1. Follow [SETUP_GUIDE_FREE_TOOLS.md](SETUP_GUIDE_FREE_TOOLS.md)
2. Run `python verify_setup.py`
3. Keep Ollama running
4. Start implementing modules (see [PROJECT_DESIGN_REVIEW.md](PROJECT_DESIGN_REVIEW.md))

