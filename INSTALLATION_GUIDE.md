# Complete Installation Guide

## System Requirements

- **OS:** Linux
- **Python:** 3.10.x (strict requirement)
- **Node.js:** 18.x (strict requirement)
- **npm:** 10.x (strict requirement)
- **CPU:** Any (GPU not required)
- **RAM:** Minimum 4GB (8GB recommended)
- **Disk:** At least 5GB free space

## Step-by-Step Installation

### 1. Verify Prerequisites

```bash
# Check Python version
python3 --version  # Should be 3.10.x

# Check Node.js version
node --version  # Should be v18.x.x

# Check npm version
npm --version  # Should be 10.x.x
```

If versions don't match, install correct versions before proceeding.

### 2. Clone/Download Project

```bash
cd /home/user/synthetic-data-project
```

### 3. Backend Installation

```bash
# Navigate to backend
cd backend

# Create virtual environment (recommended)
python3.10 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

**Note:** Installation may take 10-20 minutes depending on internet speed, especially for:
- PyTorch (CPU version, ~500MB)
- Transformers and HuggingFace libraries (~1GB)
- CTGAN and SDV libraries

### 4. Frontend Installation

```bash
# Navigate to frontend (from project root)
cd frontend

# Install dependencies
npm install
```

**Note:** This may take 5-10 minutes for first-time installation.

### 5. Verify Installation

```bash
# From project root
python3 verify_setup.py
```

All checks should pass (except Node/npm if not installed, which is expected).

## Running the Application

### Option 1: Using Startup Scripts

```bash
# Terminal 1 - Backend
./start_backend.sh

# Terminal 2 - Frontend
./start_frontend.sh
```

### Option 2: Manual Start

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # if using venv
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
```

### Verify Services

1. **Backend API:** http://localhost:8000
   - Health check: http://localhost:8000/health
   - API docs: http://localhost:8000/docs

2. **Frontend UI:** http://localhost:3000

## Testing the Installation

### Quick Test

1. Open http://localhost:3000 in browser
2. Go to "Upload Data" tab
3. Upload `backend/test_data/sample_tabular.csv`
4. Go to "Generate" tab
5. Generate 50 samples (small number for testing)
6. Check "Evaluation" tab for metrics

### API Test

```bash
# Install requests if needed
pip install requests

# Run API test script
python3 test_api.py
```

## Common Installation Issues

### Backend Issues

**Problem: `pip install` fails with dependency conflicts**
```bash
# Solution: Use fresh virtual environment
cd backend
rm -rf venv
python3.10 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

**Problem: `ModuleNotFoundError` after installation**
```bash
# Solution: Ensure virtual environment is activated
source backend/venv/bin/activate
# Verify with:
which python  # Should point to venv
```

**Problem: PyTorch installation fails**
```bash
# Solution: Install CPU-only PyTorch explicitly
pip install torch==2.1.0 torchvision==0.16.0 --index-url https://download.pytorch.org/whl/cpu
```

**Problem: `ctgan` installation fails**
```bash
# Solution: Install system dependencies first
sudo apt-get update
sudo apt-get install -y build-essential python3-dev
pip install ctgan==0.7.1
```

### Frontend Issues

**Problem: `npm install` fails**
```bash
# Solution: Clear cache and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

**Problem: Port 3000 already in use**
```bash
# Solution: Use different port
PORT=3001 npm start
# Then update API_BASE_URL in frontend/src/services/api.js if needed
```

**Problem: CORS errors in browser**
```bash
# Solution: Ensure backend is running and CORS is configured
# Check backend/app/main.py has correct CORS settings
```

## Directory Structure After Installation

```
synthetic-data-project/
├── backend/
│   ├── venv/              # Virtual environment (created)
│   ├── uploads/           # Created on first run
│   ├── downloads/         # Created on first run
│   ├── generated/         # Created on first run
│   └── data/              # Created for MNIST download
├── frontend/
│   └── node_modules/      # Created after npm install
└── ...
```

## Environment Variables (Optional)

Create `backend/.env` for custom configuration:

```bash
# Backend Configuration
HOST=0.0.0.0
PORT=8000
CORS_ORIGINS=http://localhost:3000
```

## Production Deployment Notes

For production deployment:

1. **Backend:**
   - Use production WSGI server (gunicorn)
   - Set up proper logging
   - Configure environment variables
   - Use reverse proxy (nginx)

2. **Frontend:**
   - Build production bundle: `npm run build`
   - Serve static files via nginx or CDN
   - Update API_BASE_URL for production

3. **Security:**
   - Add authentication/authorization
   - Use HTTPS
   - Configure CORS properly
   - Set up rate limiting

## Uninstallation

To remove the project:

```bash
# Remove backend virtual environment
rm -rf backend/venv

# Remove frontend dependencies
rm -rf frontend/node_modules

# Remove generated files
rm -rf backend/uploads backend/downloads backend/generated backend/data
```

## Getting Help

1. Check `README.md` for general information
2. Check `QUICKSTART.md` for quick start guide
3. Check `PROJECT_STATUS.md` for feature status
4. Run `python3 verify_setup.py` to diagnose issues
5. Check API documentation at http://localhost:8000/docs

## Next Steps After Installation

1. ✅ Verify installation with `verify_setup.py`
2. ✅ Test with sample data in `backend/test_data/`
3. ✅ Explore API documentation at http://localhost:8000/docs
4. ✅ Try generating synthetic data for each domain
5. ✅ Test privacy auto-tuning feature
6. ✅ Explore visualization dashboard

## Installation Checklist

- [ ] Python 3.10.x installed
- [ ] Node.js 18.x installed
- [ ] npm 10.x installed
- [ ] Backend dependencies installed
- [ ] Frontend dependencies installed
- [ ] Backend server starts successfully
- [ ] Frontend server starts successfully
- [ ] Can access http://localhost:8000/docs
- [ ] Can access http://localhost:3000
- [ ] Can upload test file
- [ ] Can generate synthetic data

Once all items are checked, installation is complete! 🎉






