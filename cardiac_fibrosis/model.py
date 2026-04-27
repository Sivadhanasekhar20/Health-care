"""Cardiac fibrosis prediction AI model."""
import os
import json
import numpy as np
import joblib
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from config import CARDIAC_MODEL_PATH, CARDIAC_SCALER_PATH

# Risk level mapping
RISK_LEVELS = {0: "Low", 1: "Moderate", 2: "High"}
FEATURE_NAMES = [
    "collagen_volume_fraction", "tgf_beta", "mmp2_level", "timp1_level",
    "arsenic_exposure_years", "ejection_fraction", "lv_mass_index", "e_a_ratio"
]

_model = None
_scaler = None


def generate_synthetic_data(n_samples=3000):
    """Generate realistic synthetic cardiac fibrosis data."""
    np.random.seed(123)

    # Generate features
    collagen_vf = np.random.uniform(2, 60, n_samples)
    tgf_beta = np.random.uniform(5, 400, n_samples)
    mmp2 = np.random.uniform(50, 800, n_samples)
    timp1 = np.random.uniform(30, 700, n_samples)
    arsenic_years = np.random.uniform(0, 40, n_samples)
    ejection_fraction = np.random.uniform(15, 75, n_samples)
    lv_mass = np.random.uniform(40, 220, n_samples)
    e_a_ratio = np.random.uniform(0.5, 2.5, n_samples)

    X = np.column_stack([
        collagen_vf, tgf_beta, mmp2, timp1,
        arsenic_years, ejection_fraction, lv_mass, e_a_ratio,
    ])

    # Composite risk score
    risk_score = (
        0.20 * (collagen_vf / 60)
        + 0.15 * (tgf_beta / 400)
        + 0.10 * (mmp2 / 800)
        + 0.10 * (timp1 / 700)
        + 0.20 * (arsenic_years / 40)
        + 0.10 * (1 - ejection_fraction / 75)
        + 0.10 * (lv_mass / 220)
        + 0.05 * (e_a_ratio / 2.5)
    ) + np.random.normal(0, 0.08, n_samples)

    # Convert to classes
    y = np.where(risk_score < 0.35, 0, np.where(risk_score < 0.6, 1, 2))
    return X, y


def train_model():
    """Train cardiac fibrosis model and save."""
    X, y = generate_synthetic_data()

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = GradientBoostingClassifier(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.05,
        min_samples_split=10,
        min_samples_leaf=5,
        subsample=0.8,
        random_state=42,
    )
    model.fit(X_scaled, y)

    joblib.dump(model, CARDIAC_MODEL_PATH)
    joblib.dump(scaler, CARDIAC_SCALER_PATH)

    from sklearn.model_selection import cross_val_score
    scores = cross_val_score(model, X_scaled, y, cv=5, scoring="accuracy")
    print(f"[Cardiac Model] Accuracy: {scores.mean():.4f} ± {scores.std():.4f}")
    print(f"[Cardiac Model] Saved to {CARDIAC_MODEL_PATH}")
    return model, scaler


def load_model():
    """Load trained model."""
    global _model, _scaler
    if os.path.exists(CARDIAC_MODEL_PATH) and os.path.exists(CARDIAC_SCALER_PATH):
        _model = joblib.load(CARDIAC_MODEL_PATH)
        _scaler = joblib.load(CARDIAC_SCALER_PATH)
        print("[Cardiac Model] Loaded successfully")
    else:
        print("[Cardiac Model] No saved model found — training new model...")
        _model, _scaler = train_model()


def predict(
    collagen_volume_fraction: float,
    tgf_beta: float,
    mmp2_level: float,
    timp1_level: float,
    arsenic_exposure_years: float,
    ejection_fraction: float,
    lv_mass_index: float,
    e_a_ratio: float,
    image_features: list = None,
) -> dict:
    """Predict cardiac fibrosis risk."""
    global _model, _scaler
    if _model is None:
        load_model()

    X = np.array([[
        collagen_volume_fraction, tgf_beta, mmp2_level, timp1_level,
        arsenic_exposure_years, ejection_fraction, lv_mass_index, e_a_ratio,
    ]])
    X_scaled = _scaler.transform(X)

    # Class prediction
    pred_class = _model.predict(X_scaled)[0]
    risk_level = RISK_LEVELS[pred_class]

    # Confidence: probability of predicted class
    probas = _model.predict_proba(X_scaled)[0]
    confidence = round(float(probas[pred_class]) * 100, 1)

    # Feature importances
    importances = _model.feature_importances_
    feature_imp = {
        name: round(float(imp), 4) for name, imp in zip(FEATURE_NAMES, importances)
    }

    # Sort by importance
    feature_imp = dict(sorted(feature_imp.items(), key=lambda x: x[1], reverse=True))

    # Explainability
    explanation = _generate_explanation(
        risk_level, confidence, feature_imp,
        {
            "collagen_volume_fraction": collagen_volume_fraction,
            "tgf_beta": tgf_beta,
            "mmp2_level": mmp2_level,
            "timp1_level": timp1_level,
            "arsenic_exposure_years": arsenic_exposure_years,
            "ejection_fraction": ejection_fraction,
            "lv_mass_index": lv_mass_index,
            "e_a_ratio": e_a_ratio,
        }
    )

    return {
        "risk_level": risk_level,
        "confidence_score": confidence,
        "feature_importances": feature_imp,
        "explanation": explanation,
        "input_summary": {
            "collagen_volume_fraction": collagen_volume_fraction,
            "tgf_beta": tgf_beta,
            "mmp2_level": mmp2_level,
            "timp1_level": timp1_level,
            "arsenic_exposure_years": arsenic_exposure_years,
            "ejection_fraction": ejection_fraction,
            "lv_mass_index": lv_mass_index,
            "e_a_ratio": e_a_ratio,
        },
    }


def _generate_explanation(risk_level, confidence, importances, values):
    """Generate AI explainability text."""
    top_features = list(importances.keys())[:3]
    feature_labels = {
        "collagen_volume_fraction": "Collagen Volume Fraction",
        "tgf_beta": "TGF-β Level",
        "mmp2_level": "MMP-2 Level",
        "timp1_level": "TIMP-1 Level",
        "arsenic_exposure_years": "Arsenic Exposure Duration",
        "ejection_fraction": "Ejection Fraction",
        "lv_mass_index": "LV Mass Index",
        "e_a_ratio": "E/A Ratio",
    }

    parts = [
        f"The model predicts a **{risk_level}** risk of cardiac fibrosis with {confidence}% confidence.",
        f"The top contributing factors are: {', '.join(feature_labels.get(f, f) for f in top_features)}.",
    ]

    if values.get("arsenic_exposure_years", 0) > 15:
        parts.append("Prolonged arsenic exposure is a significant risk amplifier for myocardial fibrosis.")
    if values.get("ejection_fraction", 100) < 40:
        parts.append("Reduced ejection fraction indicates compromised cardiac function.")
    if values.get("collagen_volume_fraction", 0) > 30:
        parts.append("Elevated collagen volume fraction suggests advanced fibrotic remodeling.")
    if values.get("tgf_beta", 0) > 200:
        parts.append("High TGF-β levels indicate active fibrogenic signaling.")

    parts.append(
        "⚠️ DISCLAIMER: This is an AI-assisted prediction for research purposes. "
        "Always consult qualified healthcare professionals for clinical decisions."
    )
    return " ".join(parts)


def extract_image_features(image_bytes: bytes) -> list:
    """Extract features from a histopathological image."""
    from PIL import Image
    import io

    img = Image.open(io.BytesIO(image_bytes)).convert("RGB").resize((128, 128))
    arr = np.array(img, dtype=np.float32) / 255.0

    features = []
    # Color channel statistics
    for c in range(3):
        ch = arr[:, :, c]
        features.extend([ch.mean(), ch.std(), ch.min(), ch.max()])

    # Texture: grayscale gradient magnitude
    gray = np.mean(arr, axis=2)
    gx = np.diff(gray, axis=1)
    gy = np.diff(gray, axis=0)
    features.extend([
        gx.mean(), gx.std(), np.abs(gx).mean(),
        gy.mean(), gy.std(), np.abs(gy).mean(),
    ])

    # Spatial statistics (quadrant means)
    h, w = gray.shape
    for qi in range(2):
        for qj in range(2):
            quadrant = gray[qi*h//2:(qi+1)*h//2, qj*w//2:(qj+1)*w//2]
            features.append(quadrant.mean())

    return features
