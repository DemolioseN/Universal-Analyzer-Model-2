# Iris Classifier - Quick Start Guide

Get up and running in **5 minutes**.

## 1. Setup (1 min)

```bash
cd starter-project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 2. Train (1 min)

```bash
python src/train.py
```

You'll see:
```
Accuracy: (printed by the training script; it can vary by scikit-learn version)
Confusion Matrix:
[[10  0  0]
 [ 0  9  0]
 [ 0  1 10]]
```

## 3. Run Server (1 min)

```bash
python app.py
```

Server starts at `http://localhost:8000`

## 4. Test API (1 min)

Open new terminal:

```bash
# Test health
curl http://localhost:8000/

# Make prediction
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}'
```

Response:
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

## 5. Interactive Docs (1 min)

Visit `http://localhost:8000/docs` — try endpoints with Swagger UI

## Done! 🎉

You now have a working ML API. Next:
- **Modify code**: Edit `train.py` to try different models
- **Deploy with Docker**: `docker build -t iris . && docker run -p 8000:8000 iris`
- **Run tests**: `python test_deployment.py`

---

**What you learned:**
- Data loading with scikit-learn
- Preprocessing and classification in a saved scikit-learn Pipeline
- Model training and evaluation
- REST API with FastAPI
- Model persistence with joblib

**Next steps:** See `README.md` for detailed documentation.
