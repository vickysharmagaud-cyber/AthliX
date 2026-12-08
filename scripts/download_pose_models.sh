#!/usr/bin/env bash
# Downloads the official MediaPipe Pose Landmarker .task model files
# (section 15). Requires internet access; not run automatically since this
# repo's build/test environment may be offline.
set -e
DEST="backend/app/ai/pose/weights"
mkdir -p "$DEST"

echo "Downloading pose_landmarker_full.task ..."
curl -L -o "$DEST/pose_landmarker_full.task" \
  "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task"

echo "Downloading pose_landmarker_heavy.task (optional, higher quality/slower) ..."
curl -L -o "$DEST/pose_landmarker_heavy.task" \
  "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task"

echo "Done. Files saved under $DEST"
