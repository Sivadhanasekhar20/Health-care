"""Wound dressing optimization AI model."""
import os
import numpy as np
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from config import WOUND_MODEL_PATH, WOUND_SCALER_PATH

# Polymer type encoding
POLYMER_TYPES = {"alginate": 0, "chitosan": 1, "cellulose": 2}
POLYMER_NAMES = {v: k for k, v in POLYMER_TYPES.items()}

# Global model references
_model = None
_scaler = None


def generate_synthetic_data(n_samples=2000):
    """Generate realistic synthetic training data for wound dressing properties."""
    np.random.seed(42)

    polymer_type = np.random.choice([0, 1, 2], size=n_samples)
    polymer_ratio = np.random.uniform(0.1, 1.0, n_samples)
    plasticizer_content = np.random.uniform(0.0, 50.0, n_samples)
    film_thickness = np.random.uniform(0.01, 5.0, n_samples)

    X = np.column_stack([polymer_type, polymer_ratio, plasticizer_content, film_thickness])

    # Mechanical Strength (MPa) — depends on polymer type, ratio, and thickness
    base_strength = np.where(polymer_type == 0, 15, np.where(polymer_type == 1, 25, 20))
    mechanical_strength = (
        base_strength
        + 30 * polymer_ratio
        - 0.3 * plasticizer_content
        + 5 * film_thickness
        + np.random.normal(0, 2, n_samples)
    )
    mechanical_strength = np.clip(mechanical_strength, 5, 80)

    # Swelling Ratio (%) — higher for alginate, affected by plasticizer
    base_swell = np.where(polymer_type == 0, 300, np.where(polymer_type == 1, 150, 200))
    swelling_ratio = (
        base_swell
        + 100 * polymer_ratio
        + 3 * plasticizer_content
        - 20 * film_thickness
        + np.random.normal(0, 20, n_samples)
    )
    swelling_ratio = np.clip(swelling_ratio, 50, 600)

    # Degradation Rate (days) — cellulose slowest, affected by thickness
    base_degrad = np.where(polymer_type == 0, 7, np.where(polymer_type == 1, 14, 21))
    degradation_rate = (
        base_degrad
        + 10 * polymer_ratio
        - 0.1 * plasticizer_content
        + 5 * film_thickness
        + np.random.normal(0, 1.5, n_samples)
    )
    degradation_rate = np.clip(degradation_rate, 2, 45)

    y = np.column_stack([mechanical_strength, swelling_ratio, degradation_rate])
    return X, y


def train_model():
    """Train the wound dressing model and save it."""
    X, y = generate_synthetic_data()

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_scaled, y)

    # Save model and scaler
    joblib.dump(model, WOUND_MODEL_PATH)
    joblib.dump(scaler, WOUND_SCALER_PATH)

    # Evaluate
    from sklearn.model_selection import cross_val_score
    scores = cross_val_score(model, X_scaled, y, cv=5, scoring="r2")
    print(f"[Wound Model] R² scores: {scores}")
    print(f"[Wound Model] Mean R²: {scores.mean():.4f} ± {scores.std():.4f}")
    print(f"[Wound Model] Saved to {WOUND_MODEL_PATH}")
    return model, scaler


def load_model():
    """Load the trained model and scaler."""
    global _model, _scaler
    if os.path.exists(WOUND_MODEL_PATH) and os.path.exists(WOUND_SCALER_PATH):
        _model = joblib.load(WOUND_MODEL_PATH)
        _scaler = joblib.load(WOUND_SCALER_PATH)
        print("[Wound Model] Loaded successfully")
    else:
        print("[Wound Model] No saved model found — training new model...")
        _model, _scaler = train_model()


def predict(polymer_type: str, polymer_ratio: float, plasticizer_content: float, film_thickness: float) -> dict:
    """Predict wound dressing properties."""
    global _model, _scaler
    if _model is None:
        load_model()

    pt_encoded = POLYMER_TYPES.get(polymer_type.lower(), 0)
    X = np.array([[pt_encoded, polymer_ratio, plasticizer_content, film_thickness]])
    X_scaled = _scaler.transform(X)
    pred = _model.predict(X_scaled)[0]

    mechanical_strength = round(float(pred[0]), 2)
    swelling_ratio = round(float(pred[1]), 2)
    degradation_rate = round(float(pred[2]), 2)

    # Generate recommendation
    recommendation = _generate_recommendation(
        polymer_type, mechanical_strength, swelling_ratio, degradation_rate
    )

    return {
        "mechanical_strength": mechanical_strength,
        "swelling_ratio": swelling_ratio,
        "degradation_rate": degradation_rate,
        "recommendation": recommendation,
        "polymer_type": polymer_type,
        "polymer_ratio": polymer_ratio,
        "plasticizer_content": plasticizer_content,
        "film_thickness": film_thickness,
    }


def optimize(polymer_type: str = None, target: str = "balanced") -> dict:
    """Find optimal formulation via grid search."""
    global _model, _scaler
    if _model is None:
        load_model()

    polymer_types_to_test = (
        [polymer_type.lower()] if polymer_type else list(POLYMER_TYPES.keys())
    )

    results = []
    ratios = np.arange(0.1, 1.05, 0.1)
    plasticizers = np.arange(0, 52, 5)
    thicknesses = np.arange(0.1, 5.1, 0.5)

    for pt in polymer_types_to_test:
        pt_enc = POLYMER_TYPES[pt]
        for ratio in ratios:
            for plast in plasticizers:
                for thick in thicknesses:
                    X = np.array([[pt_enc, ratio, plast, thick]])
                    X_scaled = _scaler.transform(X)
                    pred = _model.predict(X_scaled)[0]
                    results.append({
                        "polymer_type": pt,
                        "polymer_ratio": round(float(ratio), 2),
                        "plasticizer_content": round(float(plast), 2),
                        "film_thickness": round(float(thick), 2),
                        "mechanical_strength": round(float(pred[0]), 2),
                        "swelling_ratio": round(float(pred[1]), 2),
                        "degradation_rate": round(float(pred[2]), 2),
                    })

    # Score and sort based on target
    for r in results:
        if target == "strength":
            r["_score"] = r["mechanical_strength"]
        elif target == "swelling":
            r["_score"] = r["swelling_ratio"]
        elif target == "degradation":
            r["_score"] = -r["degradation_rate"]  # Lower is faster
        else:  # balanced
            r["_score"] = (
                r["mechanical_strength"] / 80 * 33
                + r["swelling_ratio"] / 600 * 33
                + (1 - r["degradation_rate"] / 45) * 33
            )

    results.sort(key=lambda x: x["_score"], reverse=True)

    # Add recommendations
    for r in results:
        r["recommendation"] = _generate_recommendation(
            r["polymer_type"], r["mechanical_strength"],
            r["swelling_ratio"], r["degradation_rate"]
        )
        del r["_score"]

    top_results = results[:5]
    return {
        "best_formulation": top_results[0],
        "all_results": top_results,
    }


def _generate_recommendation(polymer_type: str, strength: float, swelling: float, degrad: float) -> str:
    """Generate a human-readable recommendation."""
    parts = []
    if strength > 40:
        parts.append("Excellent mechanical strength for load-bearing wound areas")
    elif strength > 25:
        parts.append("Good mechanical strength suitable for most wound types")
    else:
        parts.append("Moderate strength — suitable for superficial wounds")

    if swelling > 350:
        parts.append("High absorption capacity ideal for exudative wounds")
    elif swelling > 200:
        parts.append("Moderate absorption suitable for standard wound management")
    else:
        parts.append("Lower absorption — best for dry or minimally exudative wounds")

    if degrad < 10:
        parts.append("Fast degradation — suitable for acute wound care")
    elif degrad < 20:
        parts.append("Moderate degradation timeline for standard healing periods")
    else:
        parts.append("Slow degradation — ideal for chronic wound management")

    return ". ".join(parts) + "."
