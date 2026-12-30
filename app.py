"""
FastAPI server for Iris model inference
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import joblib
import numpy as np
from sklearn.datasets import load_iris

PROJECT_ROOT = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_ROOT / 'model.joblib'
SPECIES_NAMES = load_iris().target_names.tolist()

# The model is loaded once per application process during startup.
model = None


@asynccontextmanager
async def lifespan(app):
    """Load the model once when the API starts."""
    global model
    if not MODEL_PATH.is_file():
        raise RuntimeError(f"Model files not found. Run 'python src/train.py' first.")
    model = joblib.load(MODEL_PATH)
    yield
    model = None


app = FastAPI(title="Iris Classifier API", version="1.1", lifespan=lifespan)

class PredictRequest(BaseModel):
    """Input format for predictions"""
    sepal_length: float = Field(gt=0, le=10, allow_inf_nan=False)
    sepal_width: float = Field(gt=0, le=10, allow_inf_nan=False)
    petal_length: float = Field(gt=0, le=10, allow_inf_nan=False)
    petal_width: float = Field(gt=0, le=10, allow_inf_nan=False)

class PredictResponse(BaseModel):
    """Output format for predictions"""
    prediction: str
    confidence: float
    probabilities: dict[str, float]

@app.get("/")
async def root():
    """Health check and info endpoint"""
    return {
        "status": "online",
        "model": "Iris Classifier",
        "version": "1.0",
        "endpoint": "/predict"
    }

@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    """
    Predict iris species from flower measurements.
    
    Input:
    - sepal_length (cm)
    - sepal_width (cm)
    - petal_length (cm)
    - petal_width (cm)
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Prepare input
    features = np.array([[
        request.sepal_length,
        request.sepal_width,
        request.petal_length,
        request.petal_width
    ]])
    
    # Predict
    prediction = int(model.predict(features)[0])
    probabilities = model.predict_proba(features)[0]
    class_ids = [int(class_id) for class_id in model.classes_]
    probability_by_class = dict(zip(class_ids, probabilities))
    pred_species = SPECIES_NAMES[prediction]
    confidence = float(probability_by_class[prediction])
    prob_dict = {
        SPECIES_NAMES[class_id]: float(probability)
        for class_id, probability in probability_by_class.items()
    }
    
    return PredictResponse(
        prediction=pred_species,
        confidence=confidence,
        probabilities=prob_dict
    )

@app.get("/metrics")
async def metrics():
    """Return basic model info"""
    classes = [SPECIES_NAMES[int(class_id)] for class_id in model.classes_]
    return {
        "model_type": "Random Forest Classifier",
        "n_features": int(model.n_features_in_),
        "n_classes": len(classes),
        "classes": classes
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
