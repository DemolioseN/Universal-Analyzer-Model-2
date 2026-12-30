#!/bin/bash
# Iris Classifier API Test Script
# Run these commands to test the API (server must be running on localhost:8000)

echo "Iris Classifier API - Example Requests"
echo "======================================"
echo ""
echo "Make sure the server is running: python app.py"
echo ""

# Health Check
echo "[1] Health Check - GET /"
echo "curl http://localhost:8000/"
echo ""
echo "Expected: {\"status\": \"online\", ...}"
echo ""
curl http://localhost:8000/
echo ""
echo ""

# Model Metrics
echo "[2] Model Metrics - GET /metrics"
echo "curl http://localhost:8000/metrics"
echo ""
curl http://localhost:8000/metrics
echo ""
echo ""

# Prediction 1: Setosa
echo "[3] Predict Setosa - POST /predict"
echo "curl -X POST 'http://localhost:8000/predict' \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{\"sepal_length\": 5.1, \"sepal_width\": 3.5, \"petal_length\": 1.4, \"petal_width\": 0.2}'"
echo ""
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}'
echo ""
echo ""

# Prediction 2: Versicolor
echo "[4] Predict Versicolor - POST /predict"
echo "curl -X POST 'http://localhost:8000/predict' \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{\"sepal_length\": 5.9, \"sepal_width\": 3.0, \"petal_length\": 4.2, \"petal_width\": 1.5}'"
echo ""
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"sepal_length": 5.9, "sepal_width": 3.0, "petal_length": 4.2, "petal_width": 1.5}'
echo ""
echo ""

# Prediction 3: Virginica
echo "[5] Predict Virginica - POST /predict"
echo "curl -X POST 'http://localhost:8000/predict' \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{\"sepal_length\": 6.3, \"sepal_width\": 3.3, \"petal_length\": 6.0, \"petal_width\": 2.5}'"
echo ""
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"sepal_length": 6.3, "sepal_width": 3.3, "petal_length": 6.0, "petal_width": 2.5}'
echo ""
echo ""

echo "======================================"
echo "All tests completed!"
