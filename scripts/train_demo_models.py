"""
One command to create the DEMO ML models (synthetic bootstrap data) so score prediction works end to end.

    python scripts/train_demo_models.py            # from the project root, venv active

Steps: generate synthetic dataset -> validate -> player-grouped split -> train 4 XGBoost models.
Artifacts go to models/<name>/vN/ . The running backend picks them up automatically (no restart needed),
but ONLY NEW analyses use them: re-upload a video (old analyses keep the scores they were saved with).

The models are trained on SYNTHETIC motion, so their scores are placeholders for testing the pipeline,
not real assessments of a player. Train on real coach-labelled videos for that (docs/model_training.md).
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEPS = [
    ("Generate synthetic dataset", ["ml/training/generate_bootstrap_dataset.py", "--n-per-shot", "200"]),
    ("Validate dataset", ["ml/preprocessing/validate_dataset.py"]),
    ("Split by player", ["ml/preprocessing/build_dataset.py"]),
    ("Train shot classifier", ["ml/training/train_shot_classifier.py"]),
    ("Train footwork model", ["ml/training/train_footwork.py"]),
    ("Train bat swing model", ["ml/training/train_bat_swing.py"]),
    ("Train balance model", ["ml/training/train_balance.py"]),
]


def main() -> int:
    for i, (title, args) in enumerate(STEPS, 1):
        print(f"\n[{i}/{len(STEPS)}] {title} ...", flush=True)
        r = subprocess.run([sys.executable, *args], cwd=ROOT)
        if r.returncode != 0:
            print(f"\nFAILED at step {i} ({title}). Fix the error above and run this script again.")
            return r.returncode
    print("\nDone. Trained models:")
    for name in ("shot_classifier", "footwork", "bat_swing", "balance"):
        base = os.path.join(ROOT, "models", name)
        versions = sorted(d for d in os.listdir(base) if d.startswith("v") and
                          os.path.exists(os.path.join(base, d, "model.json")))
        print(f"  {name:16s} -> {versions[-1] if versions else 'MISSING'}")
    print("\nNext: upload a NEW video (or open http://localhost:8000/health to confirm models_loaded = true).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
