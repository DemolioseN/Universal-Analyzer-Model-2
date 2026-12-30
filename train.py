"""
Data loading and model training for Iris classifier
"""
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import joblib
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def load_data(test_size=0.2, random_state=42):
    """Load and split Iris dataset"""
    X, y = load_iris(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    return X_train, X_test, y_train, y_test

def train_model(X_train, y_train, n_estimators=100, random_state=42):
    """Train the feature-scaling and Random Forest inference pipeline."""
    model = make_pipeline(
        StandardScaler(),
        RandomForestClassifier(n_estimators=n_estimators, random_state=random_state),
    )
    model.fit(X_train, y_train)
    return model

def evaluate_model(model, X_test, y_test):
    """Evaluate model and print metrics"""
    y_pred = model.predict(X_test)
    
    acc = accuracy_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)
    report = classification_report(y_test, y_pred)
    
    print("=" * 60)
    print("MODEL EVALUATION")
    print("=" * 60)
    print(f"Accuracy: {acc:.4f}")
    print("\nConfusion Matrix:")
    print(cm)
    print("\nClassification Report:")
    print(report)
    print("=" * 60)
    
    return acc

def save_model(model, model_path=PROJECT_ROOT / 'model.joblib'):
    """Save the trained model."""
    model_path = Path(model_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    print(f"✓ Model saved to {model_path}")

def load_model(model_path=PROJECT_ROOT / 'model.joblib'):
    """Load a trained model."""
    return joblib.load(model_path)

if __name__ == '__main__':
    print("Loading data...")
    X_train, X_test, y_train, y_test = load_data()
    print(f"Train size: {X_train.shape}, Test size: {X_test.shape}")
    
    print("\nTraining model...")
    model = train_model(X_train, y_train)
    
    print("\nEvaluating model...")
    evaluate_model(model, X_test, y_test)
    
    print("\nSaving model...")
    save_model(model, PROJECT_ROOT / 'model.joblib')
    
    print("\n✓ Training complete!")
