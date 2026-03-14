# Groq API Integration Guide - ID Document Fraud Detection

## Overview

This guide explains how to set up and use **Groq API** instead of Ollama for LLM-powered fraud analysis. Groq provides fast, cloud-based AI inference with a free API tier.

---

## What is Groq?

Groq is a cloud-based LLM inference service that:
- **Fast:** Sub-second inference speeds
- **Free Tier:** Generous free API quota
- **Multiple Models:** Mixtral, Llama 2, and more
- **Easy Setup:** Simple API key authentication
- **No Local Setup:** No need to download models or run servers locally

---

## Step 1: Get Groq API Key

### 1.1 Create Groq Account

1. Visit: **https://console.groq.com**
2. Sign up for a free account
3. Verify your email

### 1.2 Generate API Key

1. Go to **API Keys** section
2. Click **Create API Key**
3. Copy your API key (starts with `gsk_`)
4. **Keep it secret!** Don't commit to GitHub

---

## Step 2: Update .env File

### Find .env file in your project:
```bash
cd c:\Users\punit\Desktop\task
```

### Update with Groq credentials:
```env
# Groq LLM Configuration
GROQ_API_KEY=gsk_YOUR_API_KEY_HERE
GROQ_MODEL=mixtral-8x7b-32768
```

### Example:
```env
# Replace gsk_xxx with your actual API key
GROQ_API_KEY=gsk_abcd1234efgh5678ijkl9012mnop3456
GROQ_MODEL=mixtral-8x7b-32768
```

---

## Step 3: Available Groq Models

### Mixtral 8x7B (Recommended - Fastest)
```
GROQ_MODEL=mixtral-8x7b-32768
```
- **Speed:** Ultra-fast
- **Quality:** Excellent reasoning
- **Context:** 32,768 tokens
- **Best for:** Document fraud detection

### Llama 2 70B
```
GROQ_MODEL=llama2-70b-4096
```
- **Speed:** Fast
- **Quality:** Very good reasoning
- **Context:** 4,096 tokens
- **Best for:** Detailed analysis

---

## Step 4: Verify Setup

### Run verification script:
```bash
# Activate virtual environment
venv\Scripts\activate

# Run verification
python verify_setup.py
```

### Expected output:
```
✓ Groq API: Running on https://api.groq.com/openai/v1
✓ API Key configured
✓ Model: mixtral-8x7b-32768
```

---

## Step 5: Start the Application

### Windows PowerShell:
```powershell
.\run.ps1
```

### Manual:
```bash
# Activate venv
venv\Scripts\activate

# Install dependencies (if not already done)
pip install -r requirements.txt

# Run Flask app
python app.py

# Open browser
# http://localhost:5000
```

---

## Groq API Limits

### Free Tier (Groq Playground):
- **Rate Limit:** 30 requests per minute
- **Quota:** Sufficient for testing and small-scale use
- **Cost:** Free

### Production Tier:
- Higher limits available
- Contact Groq for custom pricing

### Current Limits:
- Max tokens: 1000 per request (configurable)
- Max timeout: 60 seconds (configurable)

---

## How It Works

### Request Flow:
```
1. User uploads ID document
   ↓
2. Image validation & analysis
   ↓
3. Visual tampering detection (ELA, edges, etc)
   ↓
4. OCR text extraction
   ↓
5. Send analysis to Groq API
   ↓
6. Groq LLM generates assessment
   ↓
7. Display results with risk score
```

---

## Customization

### Change Default Model:
Edit `.env`:
```env
GROQ_MODEL=llama2-70b-4096
```

### Increase Timeout (seconds):
Edit `.env`:
```env
GROQ_API_TIMEOUT=120
```

### Adjust Analysis Temperature:
Edit `modules/ollama_analyzer.py`:
```python
"temperature": 0.3,  # 0.0 = deterministic, 1.0 = random
```

---

## Troubleshooting

### Error: "Invalid API key"

**Problem:** API key not found or incorrect
```
Status: 401 - Invalid API key
```

**Solution:**
1. Check `.env` file has `GROQ_API_KEY` set
2. Verify API key from https://console.groq.com
3. Make sure key starts with `gsk_`
4. Restart Flask app after updating `.env`

```bash
# Check .env contains:
type .env | findstr GROQ_API_KEY
```

---

### Error: "Rate limit exceeded"

**Problem:** Too many requests too quickly
```
Status: 429 - Rate limit exceeded
```

**Solution:**
1. Wait a few seconds before analyzing another document
2. Free tier: max 30 requests/minute
3. For higher limits, contact Groq

---

### Error: "API connection failed"

**Problem:** Can't reach Groq API
```
Cannot connect to Groq API
```

**Solution:**
1. Check internet connection
2. Verify API endpoint: https://api.groq.com/openai/v1
3. Check if Groq status page shows service OK
4. Try again in a few moments

---

### Error: "Model not found"

**Problem:** Model name doesn't exist
```
Status: 404 - Model not found
```

**Solution:**
1. Use supported model: `mixtral-8x7b-32768` or `llama2-70b-4096`
2. Update `.env` with correct model name
3. Restart app

---

## Performance Notes

### Analysis Speed:
- **Metadata extraction:** 1-2 seconds
- **Visual analysis (ELA, edges):** 2-3 seconds
- **OCR text:** 3-5 seconds
- **Groq LLM analysis:** 5-15 seconds (varies by complexity)
- **Total:** 15-30 seconds

### Network Considerations:
- Requires internet connection
- API latency depends on Groq servers location
- Typical latency: 200-500ms

### Advantages over Ollama:
- ✅ No local setup required
- ✅ No 4GB model download
- ✅ Faster inference (sub-second in many cases)
- ✅ No local resource consumption
- ✅ Always up-to-date models
- ✅ Easy to scale

### Disadvantages vs Ollama:
- ❌ Requires internet connection
- ❌ API rate limits
- ❌ Potential API costs at scale
- ❌ Less privacy (data sent to Groq servers)

---

## API Response Format

### Successful Analysis:
```json
{
  "status": "success",
  "document_type": "ID Document",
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

### Error Response:
```json
{
  "status": "error",
  "message": "Groq analysis failed: Invalid API key"
}
```

---

## Best Practices

### Security:
1. **Never** commit `.env` with API key to Git
2. Use `.env.example` for template
3. Add `.env` to `.gitignore`
4. Rotate API keys periodically

### Rate Limiting:
1. Don't send more than 30 requests/minute on free tier
2. Implement request queuing for batch processing
3. Cache results when possible

### Error Handling:
1. Always check API response status
2. Implement retry logic with exponential backoff
3. Log API errors for debugging

---

## Switching Between LLMs

### To go back to Ollama:
1. Uncomment Ollama config in `.env`
2. Modify `modules/ollama_analyzer.py` class name back
3. Restart app

### To use OpenAI instead:
Create a new `modules/openai_analyzer.py` module following same pattern

---

## Cost Estimation

| Task | Requests/Day | Requests/Month | Free Tier Status |
|------|-------------|----------------|-----------------|
| Testing | 10 | 300 | ✅ OK |
| Small Deployment | 50 | 1500 | ✅ OK |
| Medium Deployment | 500 | 15000 | ⚠️ May exceed |
| Large Deployment | 5000+ | 150000+ | ❌ Premium needed |

For large scale, contact Groq for custom pricing.

---

## Next Steps

1. ✅ Create Groq account and get API key
2. ✅ Update `.env` with `GROQ_API_KEY`
3. ✅ Run `python verify_setup.py`
4. ✅ Start the app: `python app.py`
5. ✅ Test with sample documents
6. ✅ Monitor API usage on Groq console

---

## Additional Resources

- **Groq Console:** https://console.groq.com
- **Groq API Docs:** https://console.groq.com/docs
- **Groq Models:** https://console.groq.com/docs/models
- **Groq Status:** https://status.groq.com

---

## Support

### If API key issues persist:
1. Check Groq console for API status
2. Verify account is active
3. Regenerate API key if needed
4. Check logs: `python app.py` (watch for errors)

### If analysis is slow:
1. Check internet connection speed
2. Try faster model: `mixtral-8x7b-32768`
3. Reduce image size
4. Check Groq service status

---

## Example .env Configuration

```env
# Tesseract Configuration
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe

# Groq LLM Configuration
# Get your API key from: https://console.groq.com
GROQ_API_KEY=gsk_your_api_key_here
GROQ_MODEL=mixtral-8x7b-32768

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=true
FLASK_PORT=5000

# Application Configuration
MAX_FILE_SIZE=10485760
UPLOAD_DIRECTORY=./uploads
LOG_LEVEL=INFO
ALLOWED_EXTENSIONS=jpg,jpeg,png,gif,bmp,pdf

# Image Processing
IMAGE_MAX_WIDTH=2048
IMAGE_MAX_HEIGHT=2048

# Analysis Configuration
GROQ_API_TIMEOUT=60
```

---

**Status:** Groq integration complete and ready to use! 🚀
