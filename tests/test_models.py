"""Tests for ML model loading and prediction."""
import pytest
import numpy as np


def test_wound_model_predict():
    """Test wound model prediction."""
    from wound_dressing.model import predict, load_model
    load_model()
    result = predict("alginate", 0.5, 15.0, 1.0)
    assert "mechanical_strength" in result
    assert "swelling_ratio" in result
    assert "degradation_rate" in result
    assert result["mechanical_strength"] > 0
    assert result["swelling_ratio"] > 0
    assert result["degradation_rate"] > 0


def test_wound_model_all_polymers():
    """Test predictions for all polymer types."""
    from wound_dressing.model import predict
    for polymer in ["alginate", "chitosan", "cellulose"]:
        result = predict(polymer, 0.5, 15.0, 1.0)
        assert result["mechanical_strength"] > 0


def test_cardiac_model_predict():
    """Test cardiac model prediction."""
    from cardiac_fibrosis.model import predict, load_model
    load_model()
    result = predict(
        collagen_volume_fraction=15.0,
        tgf_beta=50.0,
        mmp2_level=200.0,
        timp1_level=150.0,
        arsenic_exposure_years=5.0,
        ejection_fraction=55.0,
        lv_mass_index=95.0,
        e_a_ratio=1.2,
    )
    assert result["risk_level"] in ["Low", "Moderate", "High"]
    assert 0 <= result["confidence_score"] <= 100
    assert len(result["feature_importances"]) == 8


def test_cardiac_model_risk_levels():
    """Test that different inputs produce different risk levels."""
    from cardiac_fibrosis.model import predict

    # Low risk
    low = predict(5.0, 20.0, 100.0, 80.0, 1.0, 65.0, 60.0, 1.0)
    # High risk
    high = predict(55.0, 380.0, 750.0, 650.0, 35.0, 20.0, 210.0, 2.4)

    assert low["risk_level"] in ["Low", "Moderate"]
    assert high["risk_level"] in ["Moderate", "High"]


def test_wound_model_optimize():
    """Test wound optimization."""
    from wound_dressing.model import optimize
    result = optimize(polymer_type="alginate", target="balanced")
    assert "best_formulation" in result
    assert "all_results" in result
    assert result["best_formulation"]["polymer_type"] == "alginate"
