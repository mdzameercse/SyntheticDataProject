#!/usr/bin/env python3
"""
Verification script to check if all dependencies and setup are correct.
Run this from the project root directory.
"""

import sys
import os
import subprocess

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major == 3 and version.minor == 10:
        print("✓ Python 3.10.x detected")
        return True
    else:
        print(f"✗ Python version {version.major}.{version.minor} detected. Required: 3.10.x")
        return False

def check_node_version():
    """Check Node.js version"""
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        version_str = result.stdout.strip()
        version_parts = version_str.replace('v', '').split('.')
        major = int(version_parts[0])
        if major == 18:
            print(f"✓ Node.js {version_str} detected")
            return True
        else:
            print(f"✗ Node.js {version_str} detected. Required: 18.x")
            return False
    except FileNotFoundError:
        print("✗ Node.js not found")
        return False

def check_npm_version():
    """Check npm version"""
    try:
        result = subprocess.run(['npm', '--version'], capture_output=True, text=True)
        version_str = result.stdout.strip()
        version_parts = version_str.split('.')
        major = int(version_parts[0])
        if major == 10:
            print(f"✓ npm {version_str} detected")
            return True
        else:
            print(f"✗ npm {version_str} detected. Required: 10.x")
            return False
    except FileNotFoundError:
        print("✗ npm not found")
        return False

def check_backend_structure():
    """Check backend directory structure"""
    required_files = [
        'backend/requirements.txt',
        'backend/app/main.py',
        'backend/app/models/ctgan_model.py',
        'backend/app/models/timegan_model.py',
        'backend/app/models/text_gpt_lora.py',
        'backend/app/models/dcgan_image.py',
        'backend/app/api/upload.py',
        'backend/app/api/generate.py',
        'backend/app/api/privacy.py',
        'backend/app/api/evaluate.py',
        'backend/app/privacy/dp_trainer.py',
        'backend/app/privacy/privacy_filter.py',
        'backend/app/privacy/auto_privacy_tuner.py',
        'backend/app/automl/flaml_integration.py',
        'backend/app/evaluation/metrics.py',
    ]
    
    all_exist = True
    for file in required_files:
        if os.path.exists(file):
            print(f"✓ {file}")
        else:
            print(f"✗ {file} - MISSING")
            all_exist = False
    
    return all_exist

def check_frontend_structure():
    """Check frontend directory structure"""
    required_files = [
        'frontend/package.json',
        'frontend/src/App.js',
        'frontend/src/index.js',
        'frontend/src/services/api.js',
        'frontend/src/components/UploadSection.js',
        'frontend/src/components/GenerateSection.js',
        'frontend/src/components/PrivacyTuneSection.js',
        'frontend/src/components/EvaluationSection.js',
        'frontend/src/components/VisualizationSection.js',
    ]
    
    all_exist = True
    for file in required_files:
        if os.path.exists(file):
            print(f"✓ {file}")
        else:
            print(f"✗ {file} - MISSING")
            all_exist = False
    
    return all_exist

def check_backend_imports():
    """Check if backend can import main modules"""
    sys.path.insert(0, 'backend')
    try:
        import app.main
        print("✓ Backend main module imports successfully")
        return True
    except Exception as e:
        print(f"✗ Backend import error: {e}")
        return False

def main():
    print("=" * 60)
    print("Project Setup Verification")
    print("=" * 60)
    print()
    
    results = []
    
    print("1. Checking Python version...")
    results.append(check_python_version())
    print()
    
    print("2. Checking Node.js version...")
    results.append(check_node_version())
    print()
    
    print("3. Checking npm version...")
    results.append(check_npm_version())
    print()
    
    print("4. Checking backend structure...")
    results.append(check_backend_structure())
    print()
    
    print("5. Checking frontend structure...")
    results.append(check_frontend_structure())
    print()
    
    print("6. Checking backend imports...")
    results.append(check_backend_imports())
    print()
    
    print("=" * 60)
    if all(results):
        print("✓ All checks passed! Project is ready to use.")
        print()
        print("Next steps:")
        print("1. Install backend dependencies: cd backend && pip install -r requirements.txt")
        print("2. Install frontend dependencies: cd frontend && npm install")
        print("3. Start backend: cd backend && uvicorn app.main:app --reload")
        print("4. Start frontend: cd frontend && npm start")
        return 0
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())






