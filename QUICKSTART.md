# Quick Start Guide

## Prerequisites Check

```bash
python3 verify_setup.py
```

## Installation (One-Time Setup)

### 1. Backend Setup

```bash
cd backend
python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Frontend Setup

```bash
cd frontend
npm install
```

## Running the Application

### Terminal 1 - Backend

```bash
cd backend
source venv/bin/activate  # if using venv
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend API: http://localhost:8000
API Docs: http://localhost:8000/docs

### Terminal 2 - Frontend

```bash
cd frontend
npm start
```

Frontend UI: http://localhost:3000

## Testing with Sample Data

1. **Upload Test Data:**
   - Go to "Upload Data" tab
   - Select `backend/test_data/sample_tabular.csv`
   - Choose "Tabular" data type
   - Click "Upload File"

2. **Generate Synthetic Data:**
   - Go to "Generate" tab
   - Select "Tabular (CTGAN)"
   - Set number of samples (e.g., 100)
   - Click "Generate Synthetic Data"
   - Wait for generation to complete (may take a few minutes)

3. **Evaluate Results:**
   - Go to "Evaluation" tab
   - Enter target column name (e.g., "target")
   - Click "Evaluate Synthetic Data"
   - View metrics: Accuracy, Statistical Similarity, Privacy Score

4. **View Visualizations:**
   - Go to "Visualizations" tab
   - See evaluation metrics charts

## Generate Images (MNIST)

1. Go to "Generate" tab
2. Select "Image (DCGAN - MNIST)"
3. Set number of images (max 64)
4. Click "Generate Synthetic Data"
5. First run will download MNIST dataset (~11MB)
6. View generated images in "Visualizations" tab

## Privacy Auto-Tuning

1. Upload a dataset with a target column
2. Go to "Privacy Tuning" tab
3. Enter target column name (or leave blank for auto-detect)
4. Click "Auto-Tune Privacy"
5. Wait for completion (10-30 minutes)
6. View best epsilon and curves in "Visualizations" tab

## Common Commands

```bash
# Backend - Install dependencies
cd backend && pip install -r requirements.txt

# Backend - Run server
cd backend && uvicorn app.main:app --reload

# Frontend - Install dependencies
cd frontend && npm install

# Frontend - Run server
cd frontend && npm start

# Verify setup
python3 verify_setup.py
```

## Troubleshooting

**Backend won't start:**
- Check Python version: `python3 --version` (should be 3.10.x)
- Activate venv: `source backend/venv/bin/activate`
- Reinstall: `pip install -r requirements.txt`

**Frontend won't start:**
- Check Node version: `node --version` (should be 18.x)
- Clear cache: `rm -rf node_modules package-lock.json && npm install`

**API connection errors:**
- Ensure backend is running on port 8000
- Check CORS settings in `backend/app/main.py`

**Generation takes too long:**
- Reduce `num_samples` in generation request
- Reduce `epochs` in `backend/app/utils/config.py`






