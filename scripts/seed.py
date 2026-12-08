"""
Seed script (section 85). Creates sample player/scout accounts and the real
drill catalog. Deliberately does NOT create any Analysis rows — a player must
actually upload a video (or you must run the demo bootstrap models) to see
analysis results, so nothing here can be mistaken for a real prediction.

Run: python scripts/seed.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.db.session import SessionLocal
from app.db.base import Base
from app.db.session import engine
import app.models  # noqa: F401
from app.models.user import User, UserRole
from app.models.player import Player
from app.models.scout import Scout
from app.models.drill import Drill, DrillCategory, DrillDifficulty
from app.core.security import hash_password


DRILLS = [
    dict(name="Cone Footwork Drill", category=DrillCategory.FOOTWORK, target_metric="footwork",
         target_feature="stride_length_mean", difficulty=DrillDifficulty.BEGINNER, duration_minutes=15,
         description="Improves front-foot placement consistency using cone markers.",
         instructions="Place 4 cones in a diamond. Practice stepping to each cone in a batting stance, "
                       "focusing on a balanced, repeatable stride length."),
    dict(name="Forward Press Practice", category=DrillCategory.FOOTWORK, target_metric="footwork",
         target_feature="initial_movement_time", difficulty=DrillDifficulty.BEGINNER, duration_minutes=10,
         description="Builds a consistent, early forward press before shot execution.",
         instructions="From your stance, practice a small forward press timed to a coach's/partner's ball release, "
                       "50 reps, focusing on timing consistency rather than distance."),
    dict(name="Straight Bat Drill", category=DrillCategory.BAT_SWING, target_metric="bat_swing",
         target_feature="elbow_angle_change_mean", difficulty=DrillDifficulty.INTERMEDIATE, duration_minutes=20,
         description="Reinforces a straight bat path through the swing.",
         instructions="Use a batting tee. Play 20 shots focusing on keeping the bat face straight through impact, "
                       "recording on video to self-check the elbow position."),
    dict(name="Shadow Swing Practice", category=DrillCategory.BAT_SWING, target_metric="bat_swing",
         target_feature="wrist_speed_mean", difficulty=DrillDifficulty.BEGINNER, duration_minutes=10,
         description="Grooves swing mechanics without a ball.",
         instructions="Perform 30 shadow swings per shot type in front of a mirror, focusing on smooth "
                       "acceleration through the ball."),
    dict(name="Single-Leg Stability Drill", category=DrillCategory.BALANCE, target_metric="balance",
         target_feature="ankle_stability_mean", difficulty=DrillDifficulty.INTERMEDIATE, duration_minutes=10,
         description="Builds lower-body stability for post-shot balance.",
         instructions="Balance on your front leg for 30 seconds x 4 sets per side, progressing to closed-eyes "
                       "once stable."),
    dict(name="Balance Board Drill", category=DrillCategory.BALANCE, target_metric="balance",
         target_feature="head_displacement_mean", difficulty=DrillDifficulty.ADVANCED, duration_minutes=15,
         description="Improves core stability that keeps the head still through the shot.",
         instructions="Play soft-toss shots while standing on a balance board or cushion, 3 sets of 10."),
    dict(name="Ball Drop Timing Drill", category=DrillCategory.TIMING, target_metric="timing",
         target_feature=None, difficulty=DrillDifficulty.BEGINNER, duration_minutes=10,
         description="Sharpens reaction timing to a falling/thrown ball.",
         instructions="A partner drops or throws a ball from varying heights/angles; practice timing the shot "
                       "to contact it at the ideal point."),
    dict(name="Reaction Ball Drill", category=DrillCategory.TIMING, target_metric="timing",
         target_feature=None, difficulty=DrillDifficulty.INTERMEDIATE, duration_minutes=10,
         description="Improves reaction speed and adaptive timing.",
         instructions="Use a reaction ball (irregular bounce) for 10 minutes of short-range reaction shots."),
    dict(name="Head-Still Drill", category=DrillCategory.HEAD_STABILITY, target_metric="head_stability",
         target_feature="head_displacement_mean", difficulty=DrillDifficulty.BEGINNER, duration_minutes=10,
         description="Trains the head to stay still through the point of contact.",
         instructions="Place a small target/marker at eye level; play shots while keeping eyes level with the "
                       "marker through the full swing."),
    dict(name="Mirror Alignment Drill", category=DrillCategory.HEAD_STABILITY, target_metric="head_stability",
         target_feature="shoulder_alignment_mean", difficulty=DrillDifficulty.BEGINNER, duration_minutes=10,
         description="Builds awareness of head/shoulder alignment.",
         instructions="Shadow-bat in front of a mirror, checking head and shoulder alignment stays level "
                       "throughout 20 repetitions."),
]

DEMO_USERS = [
    dict(name="Rohan Sharma", email="player1@athlix.demo", role=UserRole.PLAYER, city="Mumbai", age=19),
    dict(name="Arjun Verma", email="player2@athlix.demo", role=UserRole.PLAYER, city="Delhi", age=21),
    dict(name="Coach Meera Nair", email="scout1@athlix.demo", role=UserRole.SCOUT, org="Mumbai Cricket Academy"),
    dict(name="Admin User", email="admin@athlix.demo", role=UserRole.ADMIN),
]
DEMO_PASSWORD = "Athlix@123"


def seed():
    Base.metadata.create_all(bind=engine)  # convenience for first local run; prefer `alembic upgrade head` normally
    db = SessionLocal()
    try:
        for spec in DEMO_USERS:
            if db.query(User).filter(User.email == spec["email"]).first():
                continue
            user = User(name=spec["name"], email=spec["email"], password_hash=hash_password(DEMO_PASSWORD), role=spec["role"])
            db.add(user)
            db.flush()
            if spec["role"] == UserRole.PLAYER:
                db.add(Player(user_id=user.id, city=spec.get("city"), age=spec.get("age"), primary_role="Batsman"))
            elif spec["role"] == UserRole.SCOUT:
                db.add(Scout(user_id=user.id, organization=spec.get("org"), city=spec.get("city")))
        db.commit()

        for d in DRILLS:
            if db.query(Drill).filter(Drill.name == d["name"]).first():
                continue
            db.add(Drill(**d, is_active=True))
        db.commit()

        print(f"Seed complete. Demo login password for all demo users: {DEMO_PASSWORD}")
        for spec in DEMO_USERS:
            print(f"  {spec['role'].value:8s} -> {spec['email']}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
