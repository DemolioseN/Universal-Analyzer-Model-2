# Iris Classifier - Starter ML Deployment Project

A complete, beginner-friendly machine learning project demonstrating end-to-end deployment of a classification model. Train a Random Forest classifier on the famous Iris dataset and serve predictions via a REST API.

## Features

- **Complete ML Pipeline**: Data loading → preprocessing → training → evaluation → serialization
- **REST API**: FastAPI server with JSON input/output
- **Docker Ready**: Containerized for easy deployment
- **Integration Tests**: Automated testing of training and API endpoints
- **Beginner-Friendly**: Well-commented code with clear structure

## Quick Start

### 1. Setup Environment

```bash
# Clone or navigate to project
cd starter-project

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Train the Model

```bash
python src/train.py
```

**Output:**
- Prints accuracy, confusion matrix, and classification report
- Saves the complete preprocessing and classifier pipeline to `model.joblib`

### 3. Run the API Server

```bash
python app.py
```

Or with uvicorn directly:
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

Visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI).

### 4. Make Predictions

#### Using curl:
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}'
```

#### Using Python:
```python
import requests

response = requests.post("http://localhost:8000/predict", json={
    "sepal_length": 5.1,
    "sepal_width": 3.5,
    "petal_length": 1.4,
    "petal_width": 0.2
})

print(response.json())
# Output: {"prediction": "setosa", "confidence": 0.98, "probabilities": {...}}
```

## API Endpoints

### `GET /`
Health check and service info.

**Response:**
```json
{
  "status": "online",
  "model": "Iris Classifier",
  "version": "1.1",
  "endpoint": "/predict"
}
```

### `POST /predict`
Classify an iris flower given measurements.

Each measurement must be finite, greater than 0, and no greater than 10 cm. Invalid values receive a `422` response.

**Request Body:**
```json
{
  "sepal_length": 5.1,
  "sepal_width": 3.5,
  "petal_length": 1.4,
  "petal_width": 0.2
}
```

**Response:**
```json
{
  "prediction": "setosa",
  "confidence": 0.98,
  "probabilities": {
    "setosa": 0.98,
    "versicolor": 0.02,
    "virginica": 0.00
  }
}
```

### `GET /metrics`
Model metadata.

**Response:**
```json
{
  "model_type": "Random Forest Classifier",
  "n_features": 4,
  "n_classes": 3,
  "classes": ["setosa", "versicolor", "virginica"]
}
```

## Running Tests

Automated test suite that trains model, starts server, and validates endpoints:

```bash
python test_deployment.py
```

## Project Structure

```
starter-project/
├── app.py                 # FastAPI server
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── test_deployment.py    # Integration tests
├── README.md             # This file
├── src/
│   └── train.py         # Training pipeline
└── model.joblib         # Trained preprocessing/model pipeline (generated)
```

## Docker Deployment

### Build Image

```bash
# First, train model locally
python src/train.py

# Build Docker image
docker build -t iris-classifier:1.0 .
```

### Run Container

```bash
docker run -p 8000:8000 iris-classifier:1.0
```

Visit `http://localhost:8000/docs` in your browser.

## How It Works

### Training (`src/train.py`)

1. **Load Data**: Iris dataset (150 samples, 4 features, 3 classes)
2. **Split Data**: 80% train, 20% test (stratified)
3. **Build Pipeline**: StandardScaler followed by RandomForestClassifier
4. **Train Model**: Fit the pipeline (100 trees)
5. **Evaluate**: Accuracy, confusion matrix, per-class metrics
6. **Save**: Serialize the complete pipeline with joblib

### API (`app.py`)

1. **Startup**: Load the pre-trained pipeline once from the project directory
2. **Receive Request**: JSON with 4 flower measurements
3. **Validate Input**: Check finite positive measurements in the documented range
4. **Predict**: The pipeline scales and classifies in one `predict_proba` call
5. **Return Response**: JSON with prediction, confidence, and class probabilities

## Understanding the Code

### Training Pipeline
```python
# Load and prepare data
X_train, X_test, y_train, y_test = load_data()

# Train pipeline
model = train_model(X_train, y_train)

# Evaluate
accuracy = evaluate_model(model, X_test, y_test)

# Save the complete pipeline for the API
save_model(model, 'model.joblib')
```

### Making Predictions
```python
# Input: measurements
features = np.array([[5.1, 3.5, 1.4, 0.2]])

# The saved pipeline applies the same scaling used during training.
prediction = model.predict(features)  # [0]
probabilities = model.predict_proba(features)  # [[0.98, 0.02, 0.00]]
```

## Key Concepts Demonstrated

1. **Supervised Learning**: Classification task with labeled training data
2. **Train/Test Split**: Evaluate on unseen data to detect overfitting
3. **Feature Scaling**: Normalize input features for better model performance
4. **Model Serialization**: Save trained models for production use
5. **REST API**: Expose ML model via HTTP endpoints
6. **Containerization**: Package application with dependencies for portability
7. **Integration Testing**: Validate entire system end-to-end

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'fastapi'` | Run `pip install -r requirements.txt` in activated venv |
| `FileNotFoundError: model.joblib` | Run `python src/train.py` first to train and save model |
| `Connection refused on port 8000` | Check if app is running; try different port with `--port 9000` |
| `Permission denied` (Docker) | Run with `sudo docker ...` or add user to docker group |

## Next Steps for Learning

1. **Explore the code**: Read through `train.py` and `app.py` with comments
2. **Modify hyperparameters**: Try different `n_estimators`, `max_depth` in RandomForest
3. **Use different data**: Replace Iris with your own CSV dataset
4. **Add features**: Create `/train` endpoint to retrain on new data
5. **Deploy to cloud**: Push Docker image to Docker Hub or cloud registry

## Performance Baseline

On the Iris dataset (150 samples), the training script prints the measured holdout accuracy. The result can vary with the installed scikit-learn version; treat it as a teaching example, not a performance guarantee. Benchmark latency and artifact size on deployment hardware before making performance claims.

## Dependencies

- **scikit-learn**: Machine learning (model + preprocessing)
- **numpy**: Numerical computing
- **fastapi**: REST API framework
- **uvicorn**: ASGI server for FastAPI
- **pydantic**: Data validation for API
- **joblib**: Model serialization

## References

- [Iris Dataset](https://archive.ics.uci.edu/ml/datasets/iris)
- [scikit-learn RandomForest](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Docker Getting Started](https://docs.docker.com/get-started/)

---

**Created for**: Beginners learning ML deployment  
**Complexity**: Minimal → Ideal for learning fundamentals  
**Time to Deploy**: ~5 minutes  
