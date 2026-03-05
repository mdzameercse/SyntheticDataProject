# Demo Workflow Guide

This guide walks you through a complete demo of the system using the provided sample data.

## Prerequisites

1. Backend server running on http://localhost:8000
2. Frontend server running on http://localhost:3000
3. Sample data files in `backend/test_data/`

## Demo Workflow 1: Tabular Data Generation

### Step 1: Upload Data
1. Open http://localhost:3000
2. Go to "Upload Data" tab
3. Click the upload area
4. Select `backend/test_data/sample_tabular.csv`
5. Ensure "Tabular" is selected
6. Click "Upload File"
7. ✅ Note the file_id from success message

### Step 2: Generate Synthetic Data
1. Go to "Generate" tab
2. Select "Tabular (CTGAN)"
3. Set number of samples to **50** (for quick demo)
4. Click "Generate Synthetic Data"
5. ⏳ Wait 3-5 minutes for generation
6. ✅ Download link will appear when complete

### Step 3: Evaluate Results
1. Go to "Evaluation" tab
2. Enter "target" in target column field
3. Click "Evaluate Synthetic Data"
4. ✅ View metrics:
   - Accuracy
   - Statistical Similarity
   - Privacy Score

### Step 4: View Visualizations
1. Go to "Visualizations" tab
2. ✅ See evaluation metrics bar chart

## Demo Workflow 2: Privacy Auto-Tuning

### Step 1: Upload Data (if not already done)
- Use `backend/test_data/sample_tabular.csv`

### Step 2: Run Privacy Auto-Tuning
1. Go to "Privacy Tuning" tab
2. Enter "target" in target column (or leave blank for auto-detect)
3. Click "Auto-Tune Privacy"
4. ⏳ Wait 10-30 minutes (tests 5 epsilon values)
5. ✅ View best epsilon and results

### Step 3: View Privacy Curves
1. Go to "Visualizations" tab
2. ✅ See:
   - Accuracy vs Epsilon curve
   - Privacy Score vs Epsilon curve

## Demo Workflow 3: Image Generation (MNIST)

### Step 1: Generate Images
1. Go to "Generate" tab
2. Select "Image (DCGAN - MNIST)"
3. Set number of images to **16** (for quick demo)
4. Click "Generate Synthetic Data"
5. ⏳ First run: Downloads MNIST (~11MB, 2-3 minutes)
6. ⏳ Training: 20-30 minutes (reduced epochs for demo)
7. ✅ Generation complete

### Step 2: View Generated Images
1. Go to "Visualizations" tab
2. ✅ See grid of generated MNIST digits

## Demo Workflow 4: Time-Series Generation

### Step 1: Upload Time-Series Data
1. Go to "Upload Data" tab
2. Select `backend/test_data/sample_timeseries.csv`
3. Select "Time-Series" data type
4. Upload file

### Step 2: Generate Synthetic Time-Series
1. Go to "Generate" tab
2. Select "Time-Series (TimeGAN)"
3. Set samples to **100**
4. Generate
5. ⏳ Wait 3-5 minutes

### Step 3: Evaluate
1. Go to "Evaluation" tab
2. Evaluate (no target column needed)
3. ✅ View similarity and privacy metrics

## Demo Workflow 5: Text Generation

### Step 1: Upload Text Data
1. Go to "Upload Data" tab
2. Select `backend/test_data/sample_text.txt`
3. Select "Text" data type
4. Upload file

### Step 2: Generate Synthetic Text
1. Go to "Generate" tab
2. Select "Text (GPT-2 + LoRA)"
3. Set samples to **10** (for demo)
4. Generate
5. ⏳ Wait 10-15 minutes (includes training)

### Step 3: Download and Review
1. Download generated text file
2. ✅ Review synthetic text samples

## Quick Demo (5 minutes)

For a quick demonstration:

1. **Upload:** `sample_tabular.csv` (30 seconds)
2. **Generate:** 50 tabular samples (3-5 minutes)
3. **Evaluate:** View metrics (30 seconds)
4. **Visualize:** See charts (30 seconds)

**Total time:** ~5-7 minutes

## Full Demo (30-60 minutes)

For a complete demonstration:

1. **Tabular Generation** (5 minutes)
2. **Privacy Auto-Tuning** (20-30 minutes)
3. **Image Generation** (20-30 minutes)
4. **Time-Series** (5 minutes)
5. **Text Generation** (10-15 minutes)

**Total time:** 60-85 minutes

## Tips for Smooth Demo

1. **Start with tabular** - fastest generation
2. **Use small sample sizes** for quick demos (50-100 samples)
3. **Run privacy tuning in background** - takes longest
4. **Have sample data ready** - speeds up workflow
5. **Show visualizations** - most impressive feature
6. **Explain privacy metrics** - key differentiator

## Expected Results

### Tabular Generation
- ✅ Synthetic data similar to original
- ✅ Statistical similarity: 70-90%
- ✅ Privacy score: 30-50%

### Privacy Auto-Tuning
- ✅ Best epsilon: Usually 2-5
- ✅ Accuracy: 60-80%
- ✅ Privacy score varies with epsilon

### Image Generation
- ✅ Recognizable MNIST digits
- ✅ Grid of 16-64 images
- ✅ Varied digit styles

### Time-Series
- ✅ Similar temporal patterns
- ✅ Statistical similarity: 60-80%

### Text Generation
- ✅ Coherent text samples
- ✅ Similar style to training data

## Troubleshooting Demo Issues

**Generation takes too long:**
- Reduce `num_samples` to 20-50
- Reduce epochs in config (for images)

**Privacy tuning fails:**
- Ensure target column exists
- Check data has enough samples (>50)

**Images not showing:**
- Check downloads folder
- Verify file_id matches

**Evaluation fails:**
- Ensure both real and synthetic files exist
- Check target column name

## Demo Script (For Presentations)

1. **Introduction** (2 min)
   - Explain synthetic data generation
   - Show system architecture

2. **Live Demo** (10 min)
   - Upload sample data
   - Generate synthetic data
   - Show evaluation metrics
   - Display visualizations

3. **Privacy Features** (5 min)
   - Explain differential privacy
   - Show auto-tuning results
   - Display privacy curves

4. **Multi-Domain** (5 min)
   - Show different data types
   - Demonstrate flexibility

5. **Q&A** (5 min)

**Total presentation:** ~30 minutes

---

Use this guide to demonstrate the complete capabilities of the system!






