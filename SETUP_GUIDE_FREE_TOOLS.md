# Free Tools Setup Guide

## Overview
This guide walks you through installing all free tools needed for the ID Document Fraud Detection Service.

---

## Step 1: Python Environment Setup

### Option A: Using venv (Recommended)
```bash
# Navigate to project directory
cd "c:\Users\punit\Desktop\task"

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate
```

### Option B: Using Conda
```bash
conda create -n fraud-detection python=3.10
conda activate fraud-detection
```

---

## Step 2: Install Python Dependencies

**Create requirements.txt:**
```
Flask==2.3.0
Flask-CORS==4.0.0
Pillow==10.0.0
opencv-python==4.8.0
scikit-image==0.21.0
numpy==1.24.0
scipy==1.11.0
pytesseract==0.3.10
python-dotenv==1.0.0
requests==2.31.0
```

**Install packages:**
```bash
pip install -r requirements.txt
```

---

## Step 3: Install Ollama (Local LLM)

### Windows:
1. Download: https://ollama.ai/download/windows
2. Run the installer
3. Open PowerShell and verify:
   ```bash
   ollama --version
   ```
4. Download Llama 2 model (first time, ~4GB):
   ```bash
   ollama pull llama2
   ```
5. Test it:
   ```bash
   ollama run llama2 "Hello, what is 2+2?"
   ```

### macOS:
1. Download: https://ollama.ai/download/mac
2. Run installer
3. Download model:
   ```bash
   ollama pull llama2
   ```

### Linux:
```bash
# Automatic installer
curl https://ollama.ai/install.sh | sh

# Download model
ollama pull llama2

# Verify
ollama run llama2
```

**Note:** First time running `ollama pull llama2` downloads ~4GB. This is a one-time operation.

**Optional Models (lighter/faster):**
```bash
ollama pull mistral      # Lightweight, fast
ollama pull neural-chat  # Good for chat tasks
```

---

## Step 4: Install Tesseract OCR

### Windows:
1. Download installer: https://github.com/UB-Mannheim/tesseract/wiki
2. Choose latest version (e.g., `tesseract-ocr-w64-setup-v5.x.exe`)
3. Run installer, keep default path: `C:\Program Files\Tesseract-OCR`
4. Verify installation:
   ```bash
   tesseract --version
   ```

### macOS:
```bash
brew install tesseract
```

### Linux:
```bash
# Ubuntu/Debian
sudo apt-get install tesseract-ocr

# Fedora/CentOS
sudo yum install tesseract
```

**Verify Installation:**
```bash
# All platforms
tesseract --version
```

---

## Step 5: Configure Environment Variables

**Create .env file in project root:**
```
# Tesseract Configuration
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe

# Ollama Configuration
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama2

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=true

# App Configuration
MAX_FILE_SIZE=10485760  # 10MB in bytes
UPLOAD_DIRECTORY=./uploads
```

**For Windows (if using venv), create venv\Scripts\setup_env.ps1:**
```powershell
# Setup Tesseract path for pytesseract
$env:TESSERACT_EXE='C:\Program Files\Tesseract-OCR\tesseract.exe'
Write-Host "Tesseract environment configured"
```

---

## Step 6: Verify All Tools

**Create verification script (verify_setup.py):**
```python
#!/usr/bin/env python3
import sys

print("Verifying Setup...\n")

# 1. Python version
print(f"✓ Python: {sys.version}")

# 2. OpenCV
try:
    import cv2
    print(f"✓ OpenCV: {cv2.__version__}")
except ImportError:
    print("✗ OpenCV: NOT INSTALLED")

# 3. PIL
try:
    from PIL import Image
    print(f"✓ PIL/Pillow: Installed")
except ImportError:
    print("✗ PIL: NOT INSTALLED")

# 4. scikit-image
try:
    import skimage
    print(f"✓ scikit-image: Installed")
except ImportError:
    print("✗ scikit-image: NOT INSTALLED")

# 5. Numpy
try:
    import numpy
    print(f"✓ NumPy: {numpy.__version__}")
except ImportError:
    print("✗ NumPy: NOT INSTALLED")

# 6. Flask
try:
    import flask
    print(f"✓ Flask: {flask.__version__}")
except ImportError:
    print("✗ Flask: NOT INSTALLED")

# 7. Tesseract
try:
    import pytesseract
    print(f"✓ pytesseract: Installed")
    # Try to actually run it
    result = pytesseract.get_tesseract_version()
    print(f"  └─ Tesseract binary: {result}")
except Exception as e:
    print(f"✗ pytesseract: ERROR - {e}")

# 8. Ollama
try:
    import requests
    response = requests.get('http://localhost:11434/api/tags', timeout=5)
    if response.status_code == 200:
        print(f"✓ Ollama Server: Running on localhost:11434")
        models = response.json().get('models', [])
        print(f"  └─ Models available: {len(models)}")
        if models:
            for model in models:
                print(f"    • {model['name']}")
    else:
        print("✗ Ollama Server: NOT RESPONDING")
except Exception as e:
    print(f"✗ Ollama Server: NOT RUNNING - Start with 'ollama serve'")

print("\n" + "="*50)
print("Setup verification complete!")
print("="*50)
```

**Run verification:**
```bash
python verify_setup.py
```

---

## Step 7: Start Services

### Terminal 1 - Start Ollama Server:
```bash
ollama serve
# or just
ollama run llama2

# Output should show: "Serving on http://localhost:11434"
```

**Keep this terminal open!** (Ollama must be running for the app to work)

### Terminal 2 - Start Flask App:
```bash
# Activate venv first
venv\Scripts\activate

# Run app
python app.py
# or
flask run

# Output should show: "Running on http://localhost:5000"
```

Open browser: http://localhost:5000

---

## Troubleshooting

### Ollama Connection Error
**Problem:** `ConnectionError: Unable to connect to Ollama`

**Solution:**
1. Check Ollama is running: `ollama serve`
2. Verify endpoint: Open http://localhost:11434/api/tags in browser
3. Check firewall settings
4. Increase timeout in code (Ollama may be slow first run)

### Tesseract Not Found
**Problem:** `TesseractNotFoundError`

**Solution:**
1. Verify installation: `tesseract --version`
2. For Windows, explicitly set path in Python:
   ```python
   import pytesseract
   pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```
3. Set environment variable: `TESSERACT_EXE` or `TESSDATA_PREFIX`

### High Memory Usage
**Problem:** Ollama/LLM using too much RAM

**Solution Options:**
1. Use lightweight model: `ollama pull mistral`
2. Reduce image size before processing
3. Clear old models: `ollama rm llama2`
4. Implement request queuing

### Slow Inference
**Problem:** Takes >30 seconds per analysis

**Solution:**
1. Use GPU acceleration (if available): Install `cuda-toolkit`
2. Switch to faster model: `ollama pull mistral` or `neural-chat`
3. Reduce prompt length
4. Implement caching for repeated documents

---

## Performance Tips

### For CPU-Only (Default):
- Use `mistral` model (lighter, faster)
- Resize images to 800x600 before processing
- Implement result caching

### With GPU (NVIDIA):
1. Install CUDA Toolkit
2. Install cuDNN
3. Reinstall torch with CUDA support
4. Ollama will auto-detect and use GPU

### Optimization Settings:
```python
# In your environment or .env
OLLAMA_NUM_THREADS=4          # Set to your CPU cores
OLLAMA_NUM_GPU=1              # If using GPU
OLLAMA_KEEP_ALIVE=600         # Keep model in memory (seconds)
IMAGE_MAX_SIZE=800x600        # Limit input image size
```

---

## Complete Startup Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] Requirements installed: `pip install -r requirements.txt`
- [ ] Ollama installed and working
- [ ] Llama2 or Mistral model downloaded
- [ ] Tesseract OCR installed
- [ ] Environment variables configured (.env)
- [ ] Verification script passes: `python verify_setup.py`
- [ ] Ollama server running in Terminal 1
- [ ] Flask app running in Terminal 2
- [ ] Web interface accessible at http://localhost:5000

---

## Free Tools Cost Breakdown

| Tool | Cost | License | Notes |
|------|------|---------|-------|
| Python | Free | MIT | Open-source |
| Flask | Free | BSD | Lightweight web framework |
| OpenCV | Free | Apache 2.0 | Industry-standard CV library |
| Tesseract | Free | Apache 2.0 | Best free OCR engine |
| Ollama | Free | MIT | Local LLM inference |
| Llama 2 | Free | Llama 2 Community License | Open weights model |
| scikit-image | Free | BSD | Scientific image processing |
| NumPy/SciPy | Free | BSD | Scientific computing |
| PIL/Pillow | Free | HPND | Image processing library |

**Total Cost: $0**

---

## Next Steps

1. Complete all setup steps above
2. Run `python verify_setup.py` to confirm
3. Keep Ollama server running
4. Start Flask app
5. Begin implementation (see PROJECT_DESIGN_REVIEW.md)

