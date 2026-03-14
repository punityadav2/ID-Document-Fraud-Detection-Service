#!/usr/bin/env python
"""
Setup verification scriptf
Checks if all dependencies are properly installed
"""
import sys
import subprocess
from pathlib import Path

def check_python():
    """Check Python version"""
    version = sys.version_info
    print(f"✓ Python: {version.major}.{version.minor}.{version.micro}")
    return version.major >= 3 and version.minor >= 8

def check_package(package_name, import_name=None):
    """Check if Python package is installed"""
    import_name = import_name or package_name
    try:
        __import__(import_name)
        print(f"✓ {package_name}")
        return True
    except ImportError:
        print(f"✗ {package_name} - NOT INSTALLED")
        return False

def check_system_command(cmd, name):
    """Check if system command is available"""
    try:
        result = subprocess.run([cmd, '--version'], 
                              capture_output=True, 
                              timeout=5,
                              text=True)
        if result.returncode == 0:
            print(f"✓ {name}: {result.stdout.split()[0]}")
            return True
        else:
            print(f"✗ {name} - Not in PATH")
            return False
    except Exception as e:
        print(f"✗ {name} - {str(e)}")
        return False

def check_groq_config():
    """Check Groq API configuration"""
    import os
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        api_key = os.getenv('GROQ_API_KEY', '')
        
        if not api_key or api_key == 'your_groq_api_key_here':
            print("✗ Groq API Key: NOT CONFIGURED")
            print("  Steps:")
            print("  1. Get key from: https://console.groq.com")
            print("  2. Set GROQ_API_KEY in .env")
            return False
        
        print("✓ Groq API Key: Configured")
        
        # Test connection
        import requests
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        test_payload = {
            "model": "mixtral-8x7b-32768",
            "messages": [{"role": "user", "content": "test"}],
            "max_tokens": 10,
            "temperature": 0.1
        }
        
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            json=test_payload,
            headers=headers,
            timeout=5
        )
        
        if response.status_code == 200:
            print("✓ Groq API Connection: Online ✓")
            return True
        elif response.status_code == 401:
            print("✗ Groq API: Invalid API key")
            return False
        else:
            print(f"✗ Groq API Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Groq API Connection: {str(e)}")
        print("  Ensure internet connection is active")
        return False

def main():
    print("\n" + "="*60)
    print("  ID Document Fraud Detection - Setup Verification")
    print("="*60 + "\n")
    
    all_ok = True
    
    # Check Python
    print("Python Environment:")
    if not check_python():
        print("✗ Python 3.8+ required")
        all_ok = False
    
    # Check Python packages
    print("\nPython Packages:")
    packages = [
        ('Flask', 'flask'),
        ('Flask-CORS', 'flask_cors'),
        ('Pillow', 'PIL'),
        ('OpenCV', 'cv2'),
        ('scikit-image', 'skimage'),
        ('NumPy', 'numpy'),
        ('SciPy', 'scipy'),
        ('pytesseract', 'pytesseract'),
        ('python-dotenv', 'dotenv'),
        ('requests', 'requests'),
    ]
    
    for package, import_name in packages:
        if not check_package(package, import_name):
            all_ok = False
    
    # Check system tools
    print("\nSystem Tools:")
    if not check_system_command('tesseract', 'Tesseract OCR'):
        print("  Install: https://github.com/UB-Mannheim/tesseract")
        all_ok = False
    
    # Check Groq API
    print("\nGroq LLM API:")
    if not check_groq_config():
        print("  Get API Key: https://console.groq.com")
        print("  Set in .env: GROQ_API_KEY=your_key")
        all_ok = False
    
    # Check configuration files
    print("\nConfiguration:")
    if Path('.env').exists():
        print("✓ .env file exists")
    else:
        print("✗ .env file missing - Copy from .env.example")
        all_ok = False
    
    # Check project structure
    print("\nProject Structure:")
    dirs = ['app', 'modules', 'uploads']
    for d in dirs:
        if Path(d).is_dir():
            print(f"✓ {d}/ directory")
        else:
            print(f"✗ {d}/ directory missing")
            all_ok = False
    
    # Summary
    print("\n" + "="*60)
    if all_ok:
        print("✓ All checks passed! Ready to run:")
        print("  1. Start Ollama: ollama serve")
        print("  2. Start Flask:  python app.py")
        print("  3. Open browser: http://localhost:5000")
    else:
        print("✗ Some checks failed. See above for issues.")
    print("="*60 + "\n")
    
    return 0 if all_ok else 1

if __name__ == '__main__':
    sys.exit(main())
