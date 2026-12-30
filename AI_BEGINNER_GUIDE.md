**Getting Started: Beginner AI Engineer Guide**

This guide collects the essential knowledge, practical steps, tools, and exercises you should know after passing `PY101` so you can transition into applied AI engineering.

**Who this is for:**
- You completed a basic Python course and want a practical, project-first path to becoming an AI engineer.

**How to use this file:**
- Read the fundamentals, then follow the "Try this" examples. Use the "Roadmap" to structure your learning.

**Fundamentals You Should Know**
- **Python Proficiency:** Basic syntax, functions, classes, modules, virtual environments, package management (`pip`).
- **Data Structures:** Lists, dicts, sets, tuples, list/dict comprehensions.
- **I/O & Files:** Read/write CSV/JSON, use `pathlib`.
- **Debugging & Testing:** Use `print` / `logging`, write basic unit tests with `pytest`.
- **Version Control:** Basic Git: clone, branch, commit, push, pull, create PRs.

**Math & Statistics (practical scope)**
- **Linear Algebra:** vectors, matrices, matrix multiplication, transpose, dot product — used for tensors.
- **Calculus (intuitively):** derivatives, gradients (how loss changes w.r.t. params).
- **Probability & Stats:** mean, variance, basic distributions, conditional probability, Bayes rule.
- **NumPy proficiency:** arrays, broadcasting, indexing, linear algebra ops.

**Core Machine Learning Concepts**
- **Supervised vs Unsupervised:** classification/regression vs clustering/dimensionality reduction.
- **Model evaluation:** train/val/test split, cross-validation, metrics (accuracy, precision, recall, F1, ROC-AUC, MSE).
- **Overfitting & Regularization:** train/val gaps, L1/L2, dropout, early stopping.
- **Feature engineering:** normalization/standardization, one-hot encoding, handling missing values.

**Deep Learning Foundations**
- **Neural nets basics:** layers, activations (ReLU, sigmoid), loss functions (cross-entropy, MSE).
- **Backpropagation:** gradient descent basics; learning rate, batch size, epochs, optimizers (SGD, Adam).
- **Frameworks:** PyTorch (recommended for beginners to engineers), TensorFlow/Keras.

**Data Engineering & Tools**
- **Pandas:** DataFrames, groupby, joins, cleaning pipelines.
- **Data storage:** CSV/Parquet, basic SQL knowledge.
- **Visualization:** matplotlib, seaborn, plotly for quick insights.

**Model Deployment & MLOps (intro)**
- **Saving models:** `joblib` or framework-specific saving (`torch.save` / `model.save()`).
- **Serving:** lightweight: `Flask`/`FastAPI` for REST endpoints; containerize with `Docker`.
- **Monitoring:** basic logging, metrics collection (latency, errors), inference-time constraints.

**Coding Best Practices**
- **Modular code:** separate data, model, training, evaluation.
- **Config management:** use `yaml` or `json` for hyperparameters.
- **Reproducibility:** set random seeds, record package versions (`pip freeze > requirements.txt`).

**Ethics & Safety**
- Understand model bias, fairness, and privacy implications.
- Avoid training on private or restricted data without permission.

**Practical Setup (commands for macOS/zsh)**
```bash
# create and activate a virtualenv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip

# install typical packages
pip install numpy scipy pandas scikit-learn matplotlib seaborn jupyterlab
# for deep learning (pick one, PyTorch example):
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
# or (GPU) follow official install instructions from pytorch.org
```

**Try This — Quick Examples**
- 1) Scikit-learn classification (Iris):
```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

X, y = load_iris(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
clf = RandomForestClassifier(n_estimators=50, random_state=42)
clf.fit(X_train, y_train)
pred = clf.predict(X_test)
print('Accuracy:', accuracy_score(y_test, pred))
```

- 2) Simple PyTorch training loop (toy):
```python
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader

# tiny dataset
X = torch.randn(200, 10)
y = (X.sum(dim=1) > 0).long()

loader = DataLoader(TensorDataset(X,y), batch_size=32, shuffle=True)
model = nn.Sequential(nn.Linear(10,32), nn.ReLU(), nn.Linear(32,2))
opt = torch.optim.Adam(model.parameters(), lr=1e-3)
loss_fn = nn.CrossEntropyLoss()

for epoch in range(10):
    for xb, yb in loader:
        logits = model(xb)
        loss = loss_fn(logits, yb)
        opt.zero_grad(); loss.backward(); opt.step()
    print('epoch', epoch, 'loss', loss.item())
```

**Beginner Projects (progression)**
- **Project 1 (week):** Iris classifier using scikit-learn. Focus: data exploration, train/val/test.
- **Project 2 (2–3 weeks):** Titanic survival Kaggle starter. Focus: feature engineering and model tuning.
- **Project 3 (3–4 weeks):** Image classifier (CIFAR-10) with PyTorch. Focus: dataloaders, simple CNN, augmentation.
- **Project 4 (4+ weeks):** Build a small end-to-end app: train a model, wrap with `FastAPI`, serve in Docker container.

**Roadmap (12-week practical plan)**
- Weeks 1–2: Python & NumPy/Pandas deepening; small datasets.
- Weeks 3–4: Scikit-learn models, evaluation, cross-validation.
- Weeks 5–7: Introduction to PyTorch; build simple NN models.
- Weeks 8–9: Computer vision or NLP mini-project.
- Weeks 10–12: Deploy a model as an API + basic monitoring.

**Checklist (quick)**
- [ ] Can set up venv and install packages
- [ ] Can load and explore datasets with Pandas
- [ ] Can train and evaluate scikit-learn models
- [ ] Can write a basic PyTorch training loop
- [ ] Can save/load models
- [ ] Can containerize and serve a model with `FastAPI` + `Docker`

**Recommended Learning Resources**
- **Books:** *Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow* (Aurélien Géron), *Deep Learning with PyTorch* (Eli Stevens et al.)
- **Courses:** Andrew Ng (Coursera) ML, Fast.ai Practical Deep Learning, PyTorch official tutorials
- **Websites:** Kaggle (competitions and datasets), Papers with Code

**Datasets to practice on**
- `Iris`, `Titanic`, `MNIST`, `CIFAR-10`, `IMDB` (text sentiment), `UCI` repository datasets, Kaggle public datasets.

**Good Coding Habits**
- Keep experiments reproducible (seed, environment, data splits).
- Use `notebooks` for exploration, but move code to scripts/modules for production.
- Write small unit tests for data transforms.

**Next steps I can do for you (pick any)**
- Scaffold a starter AI project with `src/`, `data/`, `notebooks/`, `models/`, `Dockerfile`, and `README.md`.
- Create a Jupyter notebook with the Iris example and explanations.
- Scaffold a small `FastAPI` model-serving example and Dockerfile.
- Provide an extended 12-week personalized learning plan.

---
File created: `AI_BEGINNER_GUIDE.md` in the project root. Read it, tell me which next step to scaffold (project or notebook), and I'll implement it.
