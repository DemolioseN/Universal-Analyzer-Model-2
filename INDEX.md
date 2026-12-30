# Iris Classifier Starter Project - Complete Index

**Status**: Learning/demo project; not hardened for production  
**Complexity**: Beginner-Friendly  
**Time to Deploy**: 5 minutes  

---

## 📚 Documentation Files

### Quick Navigation
| File | Purpose | Read Time |
|------|---------|-----------|
| **QUICKSTART.md** | 5-minute setup | 5 min |
| **README.md** | Full guide + API docs | 15 min |
| **PROJECT_SUMMARY.md** | What you got + next steps | 10 min |
| **DEPENDENCIES.md** | Package reference | 5 min |
| **INDEX.md** | This file | 3 min |

### Reading Path by Goal

#### 🚀 "Just get it running" (5 min)
1. `QUICKSTART.md` — Copy-paste commands
2. `test_api.sh` — Run API tests

#### 📖 "Understand what I'm doing" (30 min)
1. `README.md` — Read "Quick Start" section
2. `src/train.py` — Read inline comments
3. `app.py` — Read inline comments
4. Run code and experiment

#### 🎓 "Learn everything" (1 hour)
1. `PROJECT_SUMMARY.md` — Overview
2. `README.md` — Full documentation
3. `DEPENDENCIES.md` — Understand each package
4. `src/train.py` — Study line by line
5. `app.py` — Study line by line
6. `test_deployment.py` — Understand testing

---

## 🗂️ File Structure

```
starter-project/
│
├── 📄 DOCUMENTATION
│   ├── README.md                 Main guide (350+ lines)
│   ├── QUICKSTART.md             5-minute setup
│   ├── PROJECT_SUMMARY.md        What you got
│   ├── DEPENDENCIES.md           Package reference
│   └── INDEX.md                  This file
│
├── 🐍 PYTHON CODE
│   ├── app.py                    FastAPI server (95 lines)
│   ├── test_deployment.py        Integration tests (115 lines)
│   └── src/
│       └── train.py              Training pipeline (75 lines)
│
├── ⚙️ CONFIGURATION
│   ├── requirements.txt          Dependencies (8 packages)
│   ├── Dockerfile               Docker container setup
│   ├── .gitignore               Git exclusions
│   └── test_api.sh              Bash test script
│
└── 📦 GENERATED (after running train.py)
    └── model.joblib              Trained scaler + Random Forest pipeline
```

---

## 🚀 Quick Start

### 1️⃣ Setup (1 minute)
```bash
cd starter-project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2️⃣ Train Model (1 minute)
```bash
python src/train.py
```

### 3️⃣ Start API (1 minute)
```bash
python app.py
```

### 4️⃣ Test API (1 minute)
```bash
# New terminal
bash test_api.sh
# Or single request:
curl http://localhost:8000/
```

**Done!** ✅

---

## 📋 What Each File Does

### Python Files

#### `src/train.py` (75 lines)
**Purpose**: Train ML model and save it  
**Functions**:
- `load_data()` — Load Iris dataset
- `train_model()` — Train Random Forest
- `evaluate_model()` — Calculate accuracy
- `save_model()` — Serialize to joblib
- `load_model()` — Deserialize from joblib

**When to run**: `python src/train.py` (generates `model.joblib`)

#### `app.py` (95 lines)
**Purpose**: REST API server that uses trained model  
**Endpoints**:
- `GET /` — Health check
- `POST /predict` — Classification
- `GET /metrics` — Model info

**When to run**: `python app.py` (starts server at `http://localhost:8000`)

#### `test_deployment.py` (115 lines)
**Purpose**: Automated testing of entire system  
**Steps**:
1. Train model
2. Start API server
3. Test all endpoints
4. Stop server

**When to run**: `python test_deployment.py` (full system validation)

### Configuration Files

#### `requirements.txt`
**Purpose**: Specifies all Python packages  
**Content**: 7 packages with pinned versions  
**Use**: `pip install -r requirements.txt`

#### `Dockerfile`
**Purpose**: Containerize app for deployment  
**Size**: ~350 MB (including Python runtime)  
**Build**: `docker build -t iris:1.0 .`  
**Run**: `docker run -p 8000:8000 iris:1.0`

#### `.gitignore`
**Purpose**: Exclude files from git  
**Excludes**: venv/, `*.joblib`, `__pycache__/`, etc.

### Documentation Files

#### `README.md` (350+ lines)
**Content**:
- Quick start guide
- API endpoint documentation
- Docker deployment
- Project structure explanation
- Common issues & solutions
- Learning resources

#### `QUICKSTART.md` (50 lines)
**Content**:
- 5-step setup (copy-paste)
- Test commands
- What you learned

#### `PROJECT_SUMMARY.md` (200+ lines)
**Content**:
- What you got (files + structure)
- Core modules breakdown
- Getting started paths
- Learning outcomes
- Performance baseline

#### `DEPENDENCIES.md` (150+ lines)
**Content**:
- Why each package matters
- What each does in the code
- Size reference
- Installation verification
- Common issues

#### `INDEX.md` (This file)
**Content**:
- Complete file guide
- Quick start
- Learning paths
- How to modify code

### Test Files

#### `test_api.sh` (Bash script)
**Purpose**: Manual API testing with curl  
**Tests**: 5 requests showing:
- Health check
- Model metrics
- 3 predictions (Setosa, Versicolor, Virginica)

**Use**: `bash test_api.sh` (requires running server)

---

## 🎯 Common Tasks

### "I want to train the model"
```bash
python src/train.py
```
→ Outputs measured accuracy and saves `model.joblib`

### "I want to use the API"
```bash
python app.py
```
→ Server runs at `http://localhost:8000/docs` (interactive UI)

### "I want to test everything"
```bash
python test_deployment.py
```
→ Trains, tests API, validates all endpoints

### "I want to use Docker"
```bash
python src/train.py                    # Train first
docker build -t iris:1.0 .             # Build image
docker run -p 8000:8000 iris:1.0      # Run container
```

### "I want to understand the code"
1. Open `src/train.py` → read comments
2. Open `app.py` → read comments
3. Run code → watch output
4. Modify hyperparameters → see effect

### "I want to use my own data"
1. Replace Iris dataset in `src/train.py` `load_data()`
2. Update feature names in `app.py` `PredictRequest`
3. Retrain: `python src/train.py`
4. Restart API: `python app.py`

---

## 📊 Project Stats

| Metric | Value |
|--------|-------|
| **Total Python Code** | 285 lines |
| **Total Documentation** | 1000+ lines |
| **Number of Files** | 11 |
| **Dependencies** | 8 packages |
| **Deployment Time** | 5 minutes |
| **Model Accuracy** | Printed at training time; measure for the installed versions |
| **API Response Time** | Not benchmarked |
| **Docker Image Size** | Depends on the installed dependencies and build |

---

## 🔄 Workflow Examples

### Example 1: Local Development
```bash
# Setup
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Train
python src/train.py

# Test locally
python test_deployment.py

# Explore
python app.py
# Visit http://localhost:8000/docs
```

### Example 2: Docker Deployment
```bash
# Train locally
python src/train.py

# Build image
docker build -t iris-classifier:1.0 .

# Run container
docker run -d -p 8000:8000 --name iris iris-classifier:1.0

# Test
curl http://localhost:8000/

# Stop
docker stop iris
```

### Example 3: Modify & Redeploy
```bash
# Edit model hyperparameters
nano src/train.py  # Change n_estimators=50, max_depth=8

# Retrain
python src/train.py

# Test
python test_deployment.py

# Rebuild Docker if needed
docker build -t iris-classifier:1.1 .
```

---

## 📚 Learning Resources (In Project)

### For Understanding ML
- See `src/train.py` comments for scikit-learn usage
- See `README.md` "How It Works" section

### For Understanding APIs
- See `app.py` comments for FastAPI patterns
- Visit `http://localhost:8000/docs` for interactive docs

### For Understanding Docker
- See `Dockerfile` with inline comments
- See `README.md` "Docker Deployment" section

### For Understanding Testing
- See `test_deployment.py` with detailed steps
- See `test_api.sh` for manual testing

---

## ✅ Success Checklist

After working through this project, check off these items:

- [ ] Can run `python src/train.py` successfully
- [ ] Can run `python app.py` successfully
- [ ] Can make API requests with curl
- [ ] Can run `python test_deployment.py` successfully
- [ ] Can build Docker image: `docker build -t iris .`
- [ ] Can run Docker container and access API
- [ ] Understand what `train.py` does (line by line)
- [ ] Understand what `app.py` does (line by line)
- [ ] Can modify hyperparameters and retrain
- [ ] Can use your own dataset (optional)

**All checked?** You've mastered this starter project! 🎉

---

## 🔗 Quick Links

| Document | Purpose |
|----------|---------|
| [README.md](README.md) | Complete guide |
| [QUICKSTART.md](QUICKSTART.md) | 5-min setup |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Overview |
| [DEPENDENCIES.md](DEPENDENCIES.md) | Packages |
| [src/train.py](src/train.py) | Training code |
| [app.py](app.py) | API code |

---

## 💡 Tips

1. **Read the code comments**: They explain the "why"
2. **Run the code**: See it work, then modify it
3. **Check `http://localhost:8000/docs`**: Interactive API explorer
4. **Use `test_deployment.py`**: Validates everything works
5. **Start small**: Learn train.py first, then app.py
6. **Docker after local**: Test locally before containerizing

---

## 🚨 If Something Breaks

1. **ImportError?** → Run `pip install -r requirements.txt`
2. **FileNotFoundError (model.joblib)?** → Run `python src/train.py` first
3. **Connection refused?** → Check if `python app.py` is running
4. **Tests fail?** → Check requirements installed + model.joblib exists
5. **Docker build fails?** → Run `python src/train.py` first to generate models

See `README.md` "Common Issues & Solutions" for more help.

---

## 📞 Project Context

**Target Audience**: Beginners in ML + Deployment  
**Experience Level**: Completed PY101 course  
**Goal**: Easiest to deploy and reasonably analyze  
**Difficulty**: Minimal (Iris dataset, Random Forest)  

---

## 🎓 What You'll Learn

✅ End-to-end ML pipeline  
✅ Data preprocessing & scaling  
✅ Model training & evaluation  
✅ REST API design & FastAPI  
✅ Model serialization  
✅ Automated testing  
✅ Docker containerization  
✅ Deployment strategies  

---

**Project Status**: ✅ Complete & Ready to Deploy  
**Created**: Iris Classifier Starter Project  
**Next Step**: Run `python src/train.py`!

---

Need help? See the relevant `.md` file or check the inline code comments!
