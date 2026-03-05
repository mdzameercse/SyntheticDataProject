# Privacy-Preserving Multi-Domain Synthetic Data Generator with AutoML

A complete end-to-end system for generating synthetic data across multiple domains (tabular, time-series, text, images) with privacy-preserving mechanisms and AutoML integration.

## Features

### Phase 1
- **Multi-domain synthetic data generation:**
  - Tabular data using CTGAN
  - Time-series data using self-contained PyTorch TimeGAN
  - Text data using GPT-2 + LoRA (PEFT)

- **Privacy-preserving mechanisms:**
  - Differential Privacy using DP-SGD (Opacus)
  - Nearest-neighbor similarity filtering (cosine/euclidean)

- **AutoML integration:**
  - Automatic hyperparameter tuning using FLAML
  - Dataset imbalance correction

- **Backend APIs:** FastAPI REST endpoints
- **Dataset upload:** CSV (tabular/time-series), TXT (text)
- **Synthetic data download:** CSV, TXT, PNG
- **Evaluation metrics:** Accuracy, statistical similarity, privacy score

### Phase 2
- **Image synthetic data generation:** DCGAN for MNIST (auto-download)
- **Auto-tuned Differential Privacy:** Automatically test ε ∈ {0.5, 1, 2, 5, 10} and select best
- **Interactive visualization dashboard:** Real vs synthetic distributions, accuracy vs epsilon curve, privacy score curve, DCGAN image grid

## Tech Stack

### Backend
- Python 3.10
- FastAPI
- PyTorch (CPU only)
- Opacus (Differential Privacy)
- CTGAN
- HuggingFace Transformers + PEFT (LoRA)
- FLAML
- NumPy, Pandas, Scikit-learn
- Matplotlib, Seaborn

### Frontend
- React 18
- Axios
- Chart.js
- Plain CSS (no UI frameworks)

## Prerequisites

- Python 3.10.x
- Node.js 18.x
- npm 10.x
- Linux OS
- CPU only (no GPU/CUDA required)

## Installation

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment (recommended):
```bash
python3.10 -m venv venv
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

## Running the Application

### Quick Start (Using Scripts)

**Start Backend:**
```bash
./start_backend.sh
```

**Start Frontend (in a new terminal):**
```bash
./start_frontend.sh
```

### Manual Start

#### Start Backend Server

From the `backend` directory:
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

#### Start Frontend Server

From the `frontend` directory:
```bash
cd frontend
npm start
```

The frontend will be available at: `http://localhost:3000`

## Project Structure

```
synthetic-data-project/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI application
│   │   ├── api/
│   │   │   ├── upload.py          # File upload endpoint
│   │   │   ├── generate.py       # Data generation endpoints
│   │   │   ├── privacy.py        # Privacy tuning endpoint
│   │   │   └── evaluate.py       # Evaluation endpoint
│   │   ├── models/
│   │   │   ├── ctgan_model.py     # CTGAN for tabular data
│   │   │   ├── timegan_model.py   # TimeGAN for time-series
│   │   │   ├── text_gpt_lora.py   # GPT-2 + LoRA for text
│   │   │   └── dcgan_image.py     # DCGAN for images
│   │   ├── privacy/
│   │   │   ├── dp_trainer.py      # Differential Privacy trainer
│   │   │   ├── privacy_filter.py  # Similarity filtering
│   │   │   └── auto_privacy_tuner.py  # Auto epsilon tuning
│   │   ├── automl/
│   │   │   └── flaml_integration.py  # FLAML AutoML
│   │   ├── evaluation/
│   │   │   └── metrics.py         # Evaluation metrics
│   │   └── utils/
│   │       ├── file_handler.py    # File operations
│   │       └── config.py          # Configuration
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── UploadSection.js
│   │   │   ├── GenerateSection.js
│   │   │   ├── PrivacyTuneSection.js
│   │   │   ├── EvaluationSection.js
│   │   │   └── VisualizationSection.js
│   │   ├── services/
│   │   │   └── api.js             # API client
│   │   ├── App.js
│   │   └── index.js
│   └── package.json
│
└── README.md
```

## API Endpoints

### Upload
- **POST** `/upload/` - Upload dataset file (CSV for tabular/time-series, TXT for text)
  - Form data: `file`, `data_type`

### Generation
- **POST** `/generate/tabular` - Generate synthetic tabular data using CTGAN
  - Body: `{file_id, num_samples, config?}`
  
- **POST** `/generate/time-series` - Generate synthetic time-series data using TimeGAN
  - Body: `{file_id, num_samples, config?}`
  
- **POST** `/generate/text` - Generate synthetic text data using GPT-2 + LoRA
  - Body: `{file_id, num_samples, config?}`
  
- **POST** `/generate/image` - Generate synthetic images using DCGAN (MNIST)
  - Body: `{file_id, num_samples, config?}`

### Privacy
- **POST** `/privacy/auto-tune` - Auto-tune epsilon values and select best privacy parameter
  - Body: `{file_id, data_type, model_type, target_column?}`
  - Returns: Best epsilon, accuracy, privacy score, and curve data for all epsilon values

### Evaluation
- **GET** `/evaluation/metrics` - Get evaluation metrics for synthetic data
  - Query params: `file_id`, `synthetic_file_id`, `target_column?`
  - Returns: Accuracy, statistical similarity, privacy score

### Download
- **GET** `/download/{file_id}` - Download generated file by file_id

## Usage Examples

### 1. Generate Tabular Synthetic Data

1. Upload a CSV file via the frontend or API
2. Use the returned `file_id` to generate synthetic data
3. Download the generated CSV file

**API Example:**
```bash
# Upload
curl -X POST "http://localhost:8000/upload/" \
  -F "file=@data.csv" \
  -F "data_type=tabular"

# Generate (use file_id from upload response)
curl -X POST "http://localhost:8000/generate/tabular" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "your-file-id", "num_samples": 1000}'
```

### 2. Auto-Tune Privacy Parameters

1. Upload a dataset with a target column
2. Run privacy auto-tuning
3. View the best epsilon value and curve data

**API Example:**
```bash
curl -X POST "http://localhost:8000/privacy/auto-tune" \
  -H "Content-Type: application/json" \
  -d '{
    "file_id": "your-file-id",
    "data_type": "tabular",
    "model_type": "tabular",
    "target_column": "target"
  }'
```

### 3. Evaluate Synthetic Data

1. Generate synthetic data
2. Run evaluation with real and synthetic file IDs
3. View accuracy, statistical similarity, and privacy score

**API Example:**
```bash
curl "http://localhost:8000/evaluation/metrics?file_id=real-id&synthetic_file_id=synthetic-id&target_column=target"
```

### 4. Generate Images (MNIST)

The DCGAN model automatically downloads MNIST dataset on first run.

**API Example:**
```bash
curl -X POST "http://localhost:8000/generate/image" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "mnist", "num_samples": 64}'
```

## Configuration

Model configurations can be customized in `backend/app/utils/config.py`:

- CTGAN: epochs, batch_size, learning rates
- TimeGAN: epochs, batch_size, hidden_dim, num_layers
- GPT-2 LoRA: epochs, batch_size, lora_r, lora_alpha
- DCGAN: epochs, batch_size, learning_rate
- Privacy: epsilon_values, delta, max_grad_norm

## Notes

- All models are CPU-compatible (no GPU required)
- First run of image generation will download MNIST dataset (~11MB)
- Text generation with GPT-2 + LoRA may take several minutes for training
- Privacy auto-tuning tests multiple epsilon values and may take 10-30 minutes
- Generated files are stored in `backend/downloads/`
- Uploaded files are stored in `backend/uploads/`

## Verification

Run the verification script to check your setup:

```bash
python3 verify_setup.py
```

This will check:
- Python 3.10.x installation
- Node.js 18.x installation
- npm 10.x installation
- Backend file structure
- Frontend file structure
- Backend import capabilities

## Test Data

Sample test files are available in `backend/test_data/`:
- `sample_tabular.csv` - Sample tabular dataset
- `sample_timeseries.csv` - Sample time-series dataset
- `sample_text.txt` - Sample text dataset

You can use these files to test the system after installation.

## Troubleshooting

### Backend Issues

- **Import errors:** Ensure virtual environment is activated and all dependencies are installed
- **Port already in use:** Change port in uvicorn command: `--port 8001`
- **Memory errors:** Reduce `num_samples` or `batch_size` in config
- **Module not found:** Run `pip install -r requirements.txt` from backend directory

### Frontend Issues

- **CORS errors:** Ensure backend is running on port 8000
- **API connection failed:** Check `API_BASE_URL` in `frontend/src/services/api.js`
- **Build errors:** Clear node_modules and reinstall: `rm -rf node_modules && npm install`
- **Port already in use:** Change port by setting `PORT=3001 npm start`

## License

This project is provided as-is for research and educational purposes.

## Documentation

- **README.md** - This file (main documentation)
- **QUICKSTART.md** - Quick start guide
- **INSTALLATION_GUIDE.md** - Detailed installation instructions
- **PROJECT_STATUS.md** - Feature status and checklist

## Contact

For issues or questions, please refer to the project documentation or create an issue in the repository.

