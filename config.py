"""Application configuration."""
import os
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# JWT Settings
JWT_SECRET = os.getenv("JWT_SECRET", secrets.token_hex(32))
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_HOURS = 24

# Database
DATABASE_URL = f"sqlite+aiosqlite:///{os.path.join(BASE_DIR, 'healthcare.db')}"

# ML Model Paths
ML_MODELS_DIR = os.path.join(BASE_DIR, "ml_models")
WOUND_MODEL_PATH = os.path.join(ML_MODELS_DIR, "wound_model.joblib")
CARDIAC_MODEL_PATH = os.path.join(ML_MODELS_DIR, "cardiac_model.joblib")
CARDIAC_SCALER_PATH = os.path.join(ML_MODELS_DIR, "cardiac_scaler.joblib")
WOUND_SCALER_PATH = os.path.join(ML_MODELS_DIR, "wound_scaler.joblib")

# Reports
REPORTS_DIR = os.path.join(BASE_DIR, "reports_output")
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(ML_MODELS_DIR, exist_ok=True)

# App Settings
APP_TITLE = "AI Healthcare Platform"
APP_VERSION = "1.0.0"
ALLOWED_ORIGINS = ["*"]
