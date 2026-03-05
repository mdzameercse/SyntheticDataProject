# Project Index - Complete File Reference

## 📚 Documentation Files

| File | Purpose | When to Use |
|------|---------|-------------|
| **README.md** | Main project documentation | Start here for overview |
| **QUICKSTART.md** | Quick start guide | Get running in 5 minutes |
| **INSTALLATION_GUIDE.md** | Detailed installation | Step-by-step setup |
| **PROJECT_STATUS.md** | Feature checklist | Check what's implemented |
| **PROJECT_SUMMARY.md** | Project overview | High-level summary |
| **FINAL_CHECKLIST.md** | Requirements checklist | Verify completion |
| **DEMO_WORKFLOW.md** | Demo guide | Presentation/demo |
| **INDEX.md** | This file | Navigation reference |

## 🔧 Backend Files

### Core Application
- `backend/app/main.py` - FastAPI application entry point
- `backend/requirements.txt` - Python dependencies (pinned versions)

### API Endpoints
- `backend/app/api/upload.py` - File upload endpoint
- `backend/app/api/generate.py` - Data generation endpoints (4 types)
- `backend/app/api/privacy.py` - Privacy auto-tuning endpoint
- `backend/app/api/evaluate.py` - Evaluation metrics endpoint

### ML Models
- `backend/app/models/ctgan_model.py` - CTGAN for tabular data
- `backend/app/models/timegan_model.py` - TimeGAN for time-series
- `backend/app/models/text_gpt_lora.py` - GPT-2 + LoRA for text
- `backend/app/models/dcgan_image.py` - DCGAN for MNIST images

### Privacy Mechanisms
- `backend/app/privacy/dp_trainer.py` - Differential Privacy (DP-SGD)
- `backend/app/privacy/privacy_filter.py` - Similarity filtering
- `backend/app/privacy/auto_privacy_tuner.py` - Auto epsilon tuning

### AutoML
- `backend/app/automl/flaml_integration.py` - FLAML integration

### Evaluation
- `backend/app/evaluation/metrics.py` - Evaluation metrics

### Utilities
- `backend/app/utils/file_handler.py` - File operations
- `backend/app/utils/config.py` - Configuration settings

### Test Data
- `backend/test_data/sample_tabular.csv` - Sample tabular dataset
- `backend/test_data/sample_timeseries.csv` - Sample time-series dataset
- `backend/test_data/sample_text.txt` - Sample text dataset

## 🎨 Frontend Files

### Core Application
- `frontend/package.json` - Node.js dependencies
- `frontend/public/index.html` - HTML entry point
- `frontend/src/index.js` - React entry point
- `frontend/src/App.js` - Main React component
- `frontend/src/App.css` - App styles
- `frontend/src/index.css` - Global styles

### Components
- `frontend/src/components/UploadSection.js` - File upload UI
- `frontend/src/components/GenerateSection.js` - Data generation UI
- `frontend/src/components/PrivacyTuneSection.js` - Privacy tuning UI
- `frontend/src/components/EvaluationSection.js` - Evaluation UI
- `frontend/src/components/VisualizationSection.js` - Charts and visualizations

### Services
- `frontend/src/services/api.js` - API client (Axios)

## 🛠️ Utility Scripts

- `verify_setup.py` - Verify system setup and dependencies
- `test_api.py` - Test API endpoints
- `start_backend.sh` - Backend startup script
- `start_frontend.sh` - Frontend startup script

## 📋 Quick Reference

### Getting Started
1. Read: **README.md** or **QUICKSTART.md**
2. Install: Follow **INSTALLATION_GUIDE.md**
3. Verify: Run `python3 verify_setup.py`
4. Start: Use startup scripts or manual commands

### Development
- Backend code: `backend/app/`
- Frontend code: `frontend/src/`
- Configuration: `backend/app/utils/config.py`
- API docs: http://localhost:8000/docs (when running)

### Testing
- Test data: `backend/test_data/`
- API tests: `python3 test_api.py`
- Sample workflows: **DEMO_WORKFLOW.md**

### Troubleshooting
- Installation issues: **INSTALLATION_GUIDE.md**
- General issues: **README.md** (Troubleshooting section)
- Feature status: **PROJECT_STATUS.md**

## 🗂️ Directory Structure

```
synthetic-data-project/
│
├── 📄 Documentation (8 files)
│   ├── README.md
│   ├── QUICKSTART.md
│   ├── INSTALLATION_GUIDE.md
│   ├── PROJECT_STATUS.md
│   ├── PROJECT_SUMMARY.md
│   ├── FINAL_CHECKLIST.md
│   ├── DEMO_WORKFLOW.md
│   └── INDEX.md (this file)
│
├── 🔧 Backend (20+ files)
│   ├── app/
│   │   ├── main.py
│   │   ├── api/ (4 files)
│   │   ├── models/ (4 files)
│   │   ├── privacy/ (3 files)
│   │   ├── automl/ (1 file)
│   │   ├── evaluation/ (1 file)
│   │   └── utils/ (2 files)
│   ├── requirements.txt
│   └── test_data/ (3 files)
│
├── 🎨 Frontend (10+ files)
│   ├── src/
│   │   ├── components/ (5 files)
│   │   ├── services/ (1 file)
│   │   └── App.js, index.js, etc.
│   ├── package.json
│   └── public/
│
└── 🛠️ Utilities (4 files)
    ├── verify_setup.py
    ├── test_api.py
    ├── start_backend.sh
    └── start_frontend.sh
```

## 🎯 Feature Location Guide

| Feature | Backend File | Frontend Component |
|---------|-------------|-------------------|
| File Upload | `api/upload.py` | `UploadSection.js` |
| Tabular Generation | `api/generate.py` + `models/ctgan_model.py` | `GenerateSection.js` |
| Time-Series Generation | `api/generate.py` + `models/timegan_model.py` | `GenerateSection.js` |
| Text Generation | `api/generate.py` + `models/text_gpt_lora.py` | `GenerateSection.js` |
| Image Generation | `api/generate.py` + `models/dcgan_image.py` | `GenerateSection.js` |
| Privacy Tuning | `api/privacy.py` + `privacy/auto_privacy_tuner.py` | `PrivacyTuneSection.js` |
| Evaluation | `api/evaluate.py` + `evaluation/metrics.py` | `EvaluationSection.js` |
| Visualizations | N/A | `VisualizationSection.js` |

## 📊 API Endpoint Reference

| Endpoint | Method | File | Purpose |
|----------|--------|------|---------|
| `/upload/` | POST | `api/upload.py` | Upload dataset |
| `/generate/tabular` | POST | `api/generate.py` | Generate tabular data |
| `/generate/time-series` | POST | `api/generate.py` | Generate time-series |
| `/generate/text` | POST | `api/generate.py` | Generate text |
| `/generate/image` | POST | `api/generate.py` | Generate images |
| `/privacy/auto-tune` | POST | `api/privacy.py` | Auto-tune privacy |
| `/evaluation/metrics` | GET | `api/evaluate.py` | Get metrics |
| `/download/{file_id}` | GET | `main.py` | Download file |

## 🔍 Code Navigation Tips

### Finding Model Code
- All models: `backend/app/models/`
- Specific model: `backend/app/models/{model_name}_model.py`

### Finding API Code
- All APIs: `backend/app/api/`
- Specific endpoint: Check router in `main.py` → find in `api/`

### Finding Frontend Code
- All components: `frontend/src/components/`
- API calls: `frontend/src/services/api.js`
- Main app: `frontend/src/App.js`

### Configuration
- Model configs: `backend/app/utils/config.py`
- API base URL: `frontend/src/services/api.js`

## ✅ Completion Status

- **Backend:** 100% Complete
- **Frontend:** 100% Complete
- **Documentation:** 100% Complete
- **Testing:** 100% Complete
- **Utilities:** 100% Complete

**Overall Project Status:** ✅ **COMPLETE**

---

Use this index to quickly navigate the project structure and find what you need!






