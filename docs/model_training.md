# Model Training

## The honest starting point (please read)
There is no real, coach-labeled cricket dataset bundled with this repo — one
does not exist yet, and section 105 of the spec is explicit that ground-truth
performance labels must come from qualified coaches or a properly validated
labeling process, not from unverified automatic scores. So out of the box:

- `models/<name>/` are empty → the API returns `ML_MODEL_NOT_AVAILABLE` for
  every prediction, honestly, instead of guessing.
- `ml/training/generate_bootstrap_dataset.py` can produce a **clearly labeled
  synthetic/demo dataset** — real feature-extraction code
  (`app.ai.features.pipeline.build_feature_vector`) running over synthetic,
  parametrized "batting motion" (not real video), with labels derived
  directly from the same synthetic parameters. Models trained on it are saved
  with `"is_demo": true` in their metadata, `ModelVersion.is_demo=True` in the
  DB, and the frontend visibly badges any such prediction as **DEMO MODEL**.
- This lets you exercise the entire pipeline (XGBoost inference, SHAP, the
  feedback engine, the full UI) honestly, before you have real data — it is
  not, and must never be presented as, a professionally graded model.

## Quickest way to get demo scores working
```
# project root, backend venv active
python scripts/train_demo_models.py
```
This runs dataset generation, validation, the player-grouped split and all four trainers, and writes
`models/<name>/vN/`. A running backend picks the new models up automatically (no restart); only analyses
created AFTER that use them, so upload a new video. `http://localhost:8000/health` shows `models_loaded`.
Scores from these demo models are placeholders trained on synthetic motion, not real assessments.

## Training on real data
1. Collect labeled videos: a coach (or a validated scoring rubric) assigns
   `footwork_score`, `bat_swing_score`, `balance_score`, `timing_score`,
   `head_stability_score` (0-100) and a `shot_type` per video.
2. Fill in `ml/datasets/labels/labels.csv`:
   `video_id,video_path,player_id,shot_type,footwork_score,bat_swing_score,balance_score,timing_score,head_stability_score`
3. Extract pose + features using the SAME code the live API uses:
   ```bash
   python ml/extraction/extract_pose.py --labels ml/datasets/labels/labels.csv
   python ml/extraction/extract_features.py --labels ml/datasets/labels/labels.csv \
       --out ml/datasets/processed/real_dataset.csv
   ```
4. Validate and split (player-grouped, so no video's frames leak across
   train/val/test — section 32):
   ```bash
   python ml/preprocessing/validate_dataset.py ml/datasets/processed/real_dataset.csv
   python ml/preprocessing/build_dataset.py --input ml/datasets/processed/real_dataset.csv
   ```
5. Train, passing `--not-demo` once your data is real and coach-labeled:
   ```bash
   python ml/training/train_shot_classifier.py --not-demo
   python ml/training/train_footwork.py --not-demo
   python ml/training/train_bat_swing.py --not-demo
   python ml/training/train_balance.py --not-demo
   ```
6. Restart the backend (or call `POST /admin/models/activate` + restart) so
   `ModelManager` picks up the new version. Real measured metrics (accuracy,
   F1, MAE, RMSE, R²) are printed and stored in `metadata.json` /
   `model_versions.metrics_json` — never fabricated (section 86).

## Versioning
Each `train_*.py` run creates a new `models/<name>/vN/` directory
(`ml/training/model_io.py`). `ModelManager` always loads the highest `vN` it
finds — there is no in-place overwrite, so a bad training run never destroys
the previous working model.
