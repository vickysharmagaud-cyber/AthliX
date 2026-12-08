"""Normalization tests (section 88): different body scales -> similar normalized values."""
from app.ai.pose.detector import PoseFrame, LandmarkPoint
from app.ai.features.normalization import torso_scale


def _frame(scale: float) -> PoseFrame:
    # A simple symmetric pose scaled by `scale`, centered at origin.
    pts = {
        "LEFT_SHOULDER": (-0.2 * scale, 0.5 * scale),
        "RIGHT_SHOULDER": (0.2 * scale, 0.5 * scale),
        "LEFT_HIP": (-0.15 * scale, 0.0),
        "RIGHT_HIP": (0.15 * scale, 0.0),
    }
    landmarks = [LandmarkPoint(name=n, x=p[0], y=p[1], z=0, visibility=1.0, presence=1.0) for n, p in pts.items()]
    return PoseFrame(frame_index=0, timestamp_ms=0, visibility_score=1.0, landmarks=landmarks)


def test_torso_scale_grows_with_body_size():
    small = torso_scale(_frame(1.0))
    large = torso_scale(_frame(2.0))
    assert large > small
    assert abs(large / small - 2.0) < 0.05
