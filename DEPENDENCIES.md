# Python Dependencies Reference

## Requirements Breakdown

### Core ML Libraries
- **scikit-learn 1.3.2** — Iris dataset, train/test split, StandardScaler, Pipeline, Random Forest, and evaluation metrics
- **numpy 1.24.3** — Numerical arrays used to format API inputs

### API Framework
- **fastapi 0.109.0** — REST API framework (routes, request/response)
- **uvicorn 0.27.0** — ASGI server to run FastAPI (http://localhost:8000)
- **pydantic 2.5.0** — Data validation for API request/response schemas

### Model Serialization
- **joblib 1.3.2** — Save/load trained models efficiently

### Testing (Optional, for test_deployment.py)
- **requests** — HTTP client for API testing

---

## Installation

### Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# or: venv\Scripts\activate  # Windows
```

### Install All Dependencies
```bash
pip install -r requirements.txt
```

### Verify Installation
```bash
python -c "import sklearn, numpy, fastapi, joblib; print('All packages installed')"
```

---

## What Each Package Does

### In Training (`src/train.py`)
```python
from sklearn.model_selection import train_test_split  # Split data
from sklearn.preprocessing import StandardScaler      # Normalize features
from sklearn.pipeline import make_pipeline             # Keep preprocessing with model
from sklearn.ensemble import RandomForestClassifier   # ML model
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import joblib                          # Save model
import numpy as np                     # Array operations
```

### In API (`app.py`)
```python
from fastapi import FastAPI            # Create API
from pydantic import BaseModel          # Validate requests
import joblib                           # Load saved model
import numpy as np                      # Process features
import uvicorn                          # Run server
```

---

## Version Pinning

Each package version is pinned to ensure reproducibility:

```
scikit-learn==1.3.2    # ML framework (locked for API compatibility)
numpy==1.24.3          # Numerical operations
fastapi==0.109.0       # Web framework (latest stable)
uvicorn==0.27.0        # ASGI server
pydantic==2.5.0        # Data validation
joblib==1.3.2          # Model serialization
requests==2.31.0       # HTTP testing (optional)
```

### Why Pinning Matters
- Ensures code works identically on all machines
- Prevents breaking changes from new versions
- Makes Docker deployments predictable

---

## Size Reference

| Package | Size | Why |
|---------|------|-----|
| scikit-learn | ~100 MB | All ML algorithms |
| numpy | ~50 MB | Fast numerical computing |
| fastapi | ~5 MB | Lightweight API framework |
| pydantic | ~5 MB | Data validation |
| joblib | ~2 MB | Efficient serialization |

**Total venv size**: ~200-250 MB

---

## Security Notes

- All packages from PyPI (official repository)
- No system dependencies required (pure Python)
- Safe for beginners — no C/C++ compilation needed
- Docker image includes all dependencies

---

## Upgrades (Optional)

### To Latest Versions (Not Recommended)
```bash
pip install --upgrade scikit-learn numpy fastapi
```

### To Specific Version
```bash
pip install scikit-learn==1.5.0  # Different version
```

### Export Current Versions
```bash
pip freeze > requirements.txt  # Saves exact versions in use
```

---

## Common Issues

| Error | Cause | Solution |
|-------|-------|----------|
| `ModuleNotFoundError: No module named 'sklearn'` | scikit-learn not installed | `pip install -r requirements.txt` |
| `ImportError: cannot import name 'FastAPI'` | fastapi not installed | `pip install -r requirements.txt` |
| `No module named 'joblib'` | Old venv or missing install | `pip install -r requirements.txt` |

---

## Checking Installation

```bash
# List installed packages
pip list

# Check specific package
pip show scikit-learn

# Verify all required packages
pip install -r requirements.txt --dry-run
```

---

## Virtual Environment Best Practices

```bash
# Create
python3 -m venv venv

# Activate (always do this first!)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Deactivate when done
deactivate
```

---

## For Development

If modifying dependencies:

```bash
# Add new package
pip install new-package

# Update requirements.txt
pip freeze > requirements.txt

# Commit to git
git add requirements.txt
git commit -m "Add new-package"
```

---

## Docker Note

All dependencies are installed automatically in Docker:
```dockerfile
RUN pip install --no-cache-dir -r requirements.txt
```

No need to manage venv in container — Docker handles it!

---

Generated: Iris Classifier Starter Project  
For detailed usage, see `README.md`
