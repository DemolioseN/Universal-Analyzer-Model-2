AI Engineer Complete Reference
==============================

Purpose
-------
This is a condensed but comprehensive reference for someone who just completed `PY101` and wants to become an AI engineer. It collects concepts, practical steps, commands, code snippets, debugging tips, production patterns, MLOps basics, ethical considerations, interview prep, and project templates.

Use it as a single-source-of-truth you can return to while learning and building.

Quick start (commands)
----------------------
# Create and activate virtualenv (macOS / zsh)
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

Install core packages (minimal)
```bash
pip install numpy pandas scikit-learn matplotlib seaborn jupyterlab
# PyTorch CPU (example)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
# OR for TF/Keras
pip install tensorflow
```

Table of contents
-----------------
- Core practical skills
- Math & statistics cheat sheet
- Machine learning essentials
- Deep learning essentials
- Data engineering and visualization
- Model evaluation & experiments
- Production + deployment + MLOps
- Debugging, profiling, and reproducibility
- Ethical, privacy, and security considerations
- Tools & ecosystem cheat sheet
- Interview prep / common questions
- Project templates & next steps

Core practical skills
---------------------
- Python: comfortable writing functions, classes, context managers, and modules.
- Environments: use virtualenv/venv or conda; never pollute global Python install.
- Package management: `pip`, `pip freeze > requirements.txt`.
- Version control: Git basics, branching (feature/topic), commit messages, PRs.
- CLI & Shell: navigate files, redirect outputs, use `grep`, `sed`, `awk` for quick text tasks.
- Basic networking: curl for API testing.

Math & statistics cheat sheet (practical)
-----------------------------------------
- Linear algebra
  - Vector norm: ||x|| = sqrt(sum(x_i^2))
  - Matrix multiply: C = A @ B
  - Dot product: a·b = sum(a_i b_i)
- Calculus
  - Derivative: d/dx f(x)
  - Gradient: vector of partial derivatives ∇f
- Probability & statistics
  - Mean, variance, std. dev.
  - Conditional probability P(A|B)
  - Bayes theorem
- Useful numeric libraries: NumPy (arrays), SciPy (stats, linear algebra)

Machine learning essentials
---------------------------
- Supervised learning: classification / regression
- Unsupervised learning: clustering (KMeans), dimensionality reduction (PCA)
- Common models: logistic regression, decision trees, random forests, SVMs, gradient boosting (XGBoost/LightGBM/CatBoost)
- Feature engineering: imputation, scaling (StandardScaler / MinMax), encoding categorical variables (one-hot, target encoding), pipeline transformations
- Cross-validation: KFold, StratifiedKFold
- Evaluation metrics:
  - Classification: accuracy, precision, recall, f1, roc_auc
  - Regression: MSE, RMSE, MAE, R^2

Quick scikit-learn pattern
```python
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier

num_transform = make_pipeline(SimpleImputer(strategy='median'), StandardScaler())
cat_transform = make_pipeline(SimpleImputer(strategy='most_frequent'), OneHotEncoder(handle_unknown='ignore'))
preproc = ColumnTransformer([('num', num_transform, num_cols), ('cat', cat_transform, cat_cols)])

model = make_pipeline(preproc, RandomForestClassifier(n_estimators=100, random_state=42))
model.fit(X_train, y_train)
```

Deep learning essentials
------------------------
- Neural network fundamentals: layers, activations (ReLU, Sigmoid, Softmax), loss functions (CrossEntropy, MSE)
- Optimization: gradient descent, learning rates, Adam/SGD
- Regularization: weight decay, dropout, batch norm
- Frameworks: PyTorch (recommended), TensorFlow/Keras
- Training loop habits: separate train/validate, use DataLoader, checkpoint models, log metrics

Minimal PyTorch training loop
```python
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

model = nn.Sequential(nn.Linear(10,64), nn.ReLU(), nn.Linear(64,2))
opt = torch.optim.Adam(model.parameters(), lr=1e-3)
loss_fn = nn.CrossEntropyLoss()
loader = DataLoader(TensorDataset(X_train, y_train), batch_size=32, shuffle=True)

for epoch in range(10):
    model.train()
    for xb, yb in loader:
        logits = model(xb)
        loss = loss_fn(logits, yb)
        opt.zero_grad(); loss.backward(); opt.step()
    print('epoch', epoch, 'loss', loss.item())
```

Data engineering & visualization
-------------------------------
- Use `pandas` for data cleaning and preprocessing. Use `df.info()`, `df.describe()`, `df.isnull().sum()` to inspect data.
- Visualize distributions with `seaborn` (histplot, boxplot), correlations with heatmap, categorical counts with barplot.
- For large datasets, use chunked reading, Parquet format, or Dask/Polars for scale.

Model evaluation & experiments
------------------------------
- Keep a reproducible experiment log (wandb, mlflow, simple JSON). Record hyperparameters and version information.
- Use a held-out test set only once at the end to estimate production performance.
- Use learning curves to detect underfitting/overfitting.
- Hyperparameter tuning: grid search, randomized search, or Bayesian optimization (Optuna).

Production, deployment, MLOps
-----------------------------
- Serialization: `pickle`/`joblib` for sklearn; `torch.save()` for PyTorch; `model.save()` for TF.
- Lightweight serving: `FastAPI` or `Flask` for a REST endpoint that loads a model and responds to inference requests.
- Containerize with `Dockerfile` and run as a container. Keep images small.
- CI/CD: have tests, linting, and simple integration test that the model server starts and responds.
- Monitoring: track request latency, error rate, input distribution drift, and model metrics.
- Retraining loop: schedule data collection, validation, re-training, and deployment pipeline.

FastAPI example (simple)
```python
# app.py
from fastapi import FastAPI
import joblib
import numpy as np

app = FastAPI()
model = joblib.load('model.joblib')

@app.post('/predict')
def predict(features: list):
    arr = np.array(features).reshape(1, -1)
    pred = model.predict(arr).tolist()
    return {'prediction': pred}
```

Dockerfile (simple)
```
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app.py model.joblib ./
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
```

Debugging, profiling, reproducibility
-------------------------------------
- Reproducibility: set seeds for Python, NumPy, PyTorch, and TensorFlow where possible. Record package versions (`pip freeze`).
- Profiling: use `%timeit` in notebooks, Python `cProfile` for CPU, `torch.utils.bottleneck` for PyTorch, `nvprof`/Nsight for GPU.
- Memory: monitor memory usage when training large models; use mini-batches and `pin_memory`/`num_workers` tuned for DataLoader.
- Common troubleshooting: learning rate too high -> loss diverges; too low -> slow/no progress. Overfitting -> add regularization or more data.

Ethics, privacy, safety
-----------------------
- Be aware of dataset biases and demographic imbalances.
- Avoid collecting or exposing personally identifiable information (PII).
- Add model explainability when needed (SHAP, LIME) especially for sensitive applications.
- Know relevant regulations (GDPR) and internal company policies.

Tools & ecosystem cheat sheet
----------------------------
- Local: Python, venv/conda, JupyterLab, VS Code
- Data: pandas, numpy, dask, polars, parquet
- ML: scikit-learn, XGBoost/LightGBM/CatBoost
- DL: PyTorch (+Lightning for structure), TensorFlow/Keras
- Experiment tracking: Weights & Biases, MLflow, Sacred
- Serving: FastAPI, TorchServe, TensorFlow Serving
- Orchestration: Docker, Kubernetes
- Monitoring: Prometheus, Grafana, Sentry

Common pitfalls & how to avoid
-----------------------------
- Leakage: ensure no data from the future or test set used in training.
- Not enough validation: use cross-validation or bootstrap when sample size is small.
- Ignoring class imbalance: use stratified splits, weighted losses, or resampling.
- Overfitting complex models on small data: prefer simpler models or regularization.

Interview prep — common topics
------------------------------
- Explain linear regression and gradient descent.
- Explain cross-validation and when to use it.
- When to use tree-based models vs linear models.
- Explain precision/recall and trade-offs.
- Explain how batch normalization works.
- Give an example of an A/B test for a model deployment.

Code snippets & utilities
------------------------
Save and load scikit-learn model
```python
import joblib
joblib.dump(model, 'model.joblib')
model = joblib.load('model.joblib')
```
Set random seed (PyTorch + NumPy + Python)
```python
import random
import numpy as np
import torch
seed = 42
random.seed(seed)
np.random.seed(seed)
torch.manual_seed(seed)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(seed)
```
Basic input validation for API
```python
from pydantic import BaseModel
class PredictRequest(BaseModel):
    features: list[float]

@app.post('/predict')
def predict(req: PredictRequest):
    # validate shape
    arr = np.array(req.features)
    # ...
```

Project templates & examples
----------------------------
Recommended repo layout for an entry-level project:
```
my-ai-project/
├─ data/                # raw and processed (don't commit large raw data)
├─ notebooks/           # exploration
├─ src/
│  ├─ data.py           # data loading & preprocessing
│  ├─ model.py          # model definition
│  ├─ train.py          # training loop
│  └─ predict.py        # inference functions
├─ tests/
├─ requirements.txt
├─ Dockerfile
├─ README.md
```

Starter checklist (one-hour sprint)
- Setup venv, install packages
- Create `src/data.py` that loads train/test CSV files
- Create `src/train.py` that trains a simple model and saves `model.joblib`
- Create `app.py` with a `FastAPI` endpoint that loads the model and returns predictions
- Create a `Dockerfile` that runs the server

Practical mini-project ideas (beginner -> intermediate)
- Iris classifier (scikit-learn) — baseline, confusion matrix.
- Titanic survival prediction — feature engineering practice.
- House prices (regression) — feature handling and error metrics.
- MNIST digit classifier (PyTorch) — CNN basics.
- CIFAR-10 classifier with transfer learning — use pre-trained ResNet.
- Small NLP task: sentiment analysis on IMDB dataset — tokenization, embeddings.

Learning roadmap (12–24 weeks)
- Weeks 1–2: Python + statistics + NumPy
- Weeks 3–4: pandas + data cleaning + EDA
- Weeks 5–7: scikit-learn — model building + evaluation
- Weeks 8–11: PyTorch basics, CNNs, transfer learning
- Weeks 12–16: Pick a specialization (CV, NLP, tabular) + deployment
- Weeks 17–24: Build portfolio projects + productionize one project

Resources
---------
- Books: "Hands-On Machine Learning" (Aurélien Géron), "Deep Learning with PyTorch" (Eli Stevens et al.)
- Courses: Andrew Ng (Coursera), Fast.ai Practical Deep Learning, PyTorch official tutorials
- Online: Kaggle, Papers With Code, arXiv, distill.pub

Next steps I can do for you
--------------------------
- Scaffold a starter project (repo structure + minimal runnable training and FastAPI serving).
- Create a Jupyter notebook implementing the Iris example with explanations.
- Scaffold a Dockerized FastAPI example that serves a toy model and a test script.


---
File created: `AI_ENGINEER_COMPLETE.md`

If you want, I will scaffold the starter project now (create `src/` files, `requirements.txt`, minimal `train.py` and `app.py`) and run a quick smoke test. Which of the next steps should I do for you now?
