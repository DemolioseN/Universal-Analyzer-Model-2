# Complete Setup Guide - Iris Classifier

This guide walks you through setting up and running the project from scratch.

## Prerequisites

- macOS (or Linux/Windows with modifications)
- Python 3.9+
- Terminal/Command Line
- 5-10 minutes of time

## Step 1: Navigate to Project

```bash
cd ~/Documents/DemolioseNash:Universal-AnalyzerV1/starter-project
```

Verify you see these files:
```bash
ls -la | grep -E '\.py$|\.txt$|\.md$|Dockerfile'
```

Should show:
```
app.py
requirements.txt
README.md
src/train.py
test_deployment.py
Dockerfile
```

## Step 2: Create Virtual Environment

**Why?** Isolates project dependencies from system Python.

```bash
python3 -m venv venv
```

Should create a `venv/` folder (~100MB).

## Step 3: Activate Virtual Environment

**macOS/Linux:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

You should see `(venv)` prefix in terminal:
```
(venv) user@machine starter-project %
```

## Step 4: Upgrade pip

```bash
pip install --upgrade pip setuptools wheel
```

Ensures smooth package installation.

## Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

Expected output:
```
Collecting scikit-learn==1.3.2
...
Successfully installed scikit-learn-1.3.2 numpy-1.24.3 ...
```

Takes ~2-3 minutes depending on internet speed.

### Verify Installation

```bash
python -c "import sklearn, fastapi, numpy, joblib; print('All packages installed')"
```

Should print: `✓ All packages installed`

## Step 6: Train the Model

```bash
python src/train.py
```

Expected output:
```
Loading Iris dataset...
  Samples: 150
  Features: 4
  Classes: 3

Splitting data (80/20 stratified split)...
  Train set: 120 samples
  Test set: 30 samples

Training RandomForestClassifier (100 trees)...
Accuracy: (printed by the training script; it can vary by scikit-learn version)

Confusion Matrix:
[[10  0  0]
 [ 0  9  0]
 [ 0  1 10]]

Classification Report:
          precision    recall  f1-score   support
    0       1.00      1.00      1.00        10
    1       0.90      1.00      0.95         9
    2       1.00      0.91      0.95        11
...

Saving model to model.joblib...
✓ Model training complete!
```

This creates one file, `model.joblib`, containing the scaler and classifier pipeline.

## Step 7: Start the API Server

```bash
python app.py
```

Expected output:
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete
INFO:     Uvicorn running on http://0.0.0.0:8000
```

The server is now running! Don't close this terminal.

## Step 8: Test the API (New Terminal)

**Important:** Open a NEW terminal window/tab. Keep the server running in the first one.

Navigate to project again:
```bash
cd ~/Documents/DemolioseNash:Universal-AnalyzerV1/starter-project
```

Activate venv:
```bash
source venv/bin/activate
```

### Test 1: Health Check

```bash
curl http://localhost:8000/
```

Should return:
```json
{"status":"online","model":"Iris Classifier","version":"1.0","endpoint":"/predict"}
```

### Test 2: Model Metrics

```bash
curl http://localhost:8000/metrics
```

Should return:
```json
{"model_type":"Random Forest Classifier","n_features":4,"n_classes":3,"classes":["setosa","versicolor","virginica"]}
```

### Test 3: Make a Prediction

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}'
```

Should return:
```json
{"prediction":"setosa","confidence":0.98,"probabilities":{"setosa":0.98,"versicolor":0.02,"virginica":0.0}}
```

### Test 4: Interactive Documentation

Open browser and visit:
```
http://localhost:8000/docs
```

You should see:
- Swagger UI (interactive API documentation)
- All endpoints listed
- "Try it out" buttons for testing

## Step 9: Run Full Test Suite

In a NEW terminal (keep server running):

```bash
cd ~/Documents/DemolioseNash:Universal-AnalyzerV1/starter-project
source venv/bin/activate
python test_deployment.py
```

Expected output:
```
============================================================
Iris Classifier Deployment Test
============================================================

[1/3] Training model...
✓ Model trained successfully
Accuracy: (printed by the training script)
...

[2/3] Starting FastAPI server...
✓ Server started (PID: 12345)

[3/3] Testing endpoints...
✓ Health check passed
✓ Metrics endpoint passed
✓ Setosa         → setosa         (confidence: 98%)
✓ Versicolor    → versicolor    (confidence: 95%)
✓ Virginica     → virginica     (confidence: 99%)

============================================================
✓ All tests passed! Deployment successful.
============================================================
```

## Step 10 (Optional): Docker

### Build Image

First, stop the API server (Ctrl+C in original terminal).

```bash
docker build -t iris-classifier:1.0 .
```

Output:
```
[1/8] FROM python:3.10-slim
[2/8] WORKDIR /app
...
Successfully tagged iris-classifier:1.0
```

### Run Container

```bash
docker run -p 8000:8000 iris-classifier:1.0
```

Should show:
```
INFO:     Started server process
INFO:     Application startup complete
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Visit `http://localhost:8000/docs` — API works the same way!

## Troubleshooting

### Problem: `ModuleNotFoundError: No module named 'sklearn'`

**Solution:**
1. Check venv is activated (should see `(venv)` prefix)
2. Run: `pip install -r requirements.txt`
3. Verify: `python -c "import sklearn; print(sklearn.__version__)"`

### Problem: `FileNotFoundError: model.joblib`

**Solution:**
1. Make sure you ran `python src/train.py` first
2. Check files exist: `ls -la | grep joblib`
3. Should show: `model.joblib`

### Problem: `Connection refused` when testing API

**Solution:**
1. In first terminal, make sure `python app.py` is running
2. Should see: "Uvicorn running on http://0.0.0.0:8000"
3. Don't close that terminal, tests run in a different terminal

### Problem: `Port 8000 already in use`

**Solution:**
```bash
# Find process using port 8000
lsof -i :8000

# Kill it (replace 12345 with actual PID)
kill -9 12345

# Or use different port
python app.py --port 9000
# Then test on http://localhost:9000
```

### Problem: Docker image is too large

**Solution:**
- First build: ~350 MB (includes Python runtime)
- Subsequent layers use cache: ~5-10 MB each
- This is normal for Docker; compress before sharing

## Next Steps

### 1. Explore the Code
```bash
cat src/train.py
cat app.py
```

Read inline comments to understand each step.

### 2. Modify & Experiment
- Change `n_estimators=50` in train.py
- Retrain: `python src/train.py`
- See if accuracy changes

### 3. Use Your Own Data
- Replace Iris dataset in `load_data()`
- Update field names in `app.py` `PredictRequest`
- Retrain and test

### 4. Deploy to Cloud
- Push Docker image to Docker Hub
- Deploy to AWS/GCP/Azure (guides available)

## Common Commands Reference

```bash
# Activate venv
source venv/bin/activate

# Train model
python src/train.py

# Run server
python app.py

# Test API (new terminal)
curl http://localhost:8000/
curl -X POST http://localhost:8000/predict -d '...'

# Run full tests
python test_deployment.py

# Docker build
docker build -t iris:1.0 .

# Docker run
docker run -p 8000:8000 iris:1.0

# Deactivate venv
deactivate
```

## You're All Set! 🎉

You now have a fully functional ML classification API. 

**What you accomplished:**
- ✅ Set up Python virtual environment
- ✅ Installed ML framework and dependencies
- ✅ Trained and evaluated a Random Forest pipeline (see the measured score from training)
- ✅ Created and tested REST API
- ✅ Containerized with Docker

**Next reading:** See `README.md` for detailed documentation.

---

**Questions?** Check the relevant `.md` file or code comments!
