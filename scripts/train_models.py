"""Train and save demo ML models."""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import ML_MODELS_DIR
os.makedirs(ML_MODELS_DIR, exist_ok=True)

print("=" * 60)
print("  AI Healthcare Platform — Model Training")
print("=" * 60)

print("\n[1/2] Training Wound Dressing Optimization Model...")
from wound_dressing.model import train_model as train_wound
train_wound()

print("\n[2/2] Training Cardiac Fibrosis Prediction Model...")
from cardiac_fibrosis.model import train_model as train_cardiac
train_cardiac()

print("\n" + "=" * 60)
print("  All models trained successfully!")
print(f"  Saved to: {ML_MODELS_DIR}")
print("=" * 60)

# List saved files
for f in os.listdir(ML_MODELS_DIR):
    filepath = os.path.join(ML_MODELS_DIR, f)
    size_kb = os.path.getsize(filepath) / 1024
    print(f"  {f}: {size_kb:.1f} KB")
