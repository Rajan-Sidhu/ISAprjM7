from datetime import datetime, timezone

from .database import db


def utcnow():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    plans = db.relationship("MotionPlan", back_populates="user", lazy="dynamic")
    usage = db.relationship("ApiUsage", back_populates="user", lazy="dynamic")


class MotionPlan(db.Model):
    """A saved AI motion plan. Kept separate from the user account."""

    __tablename__ = "motion_plans"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    prompt = db.Column(db.Text, nullable=False)
    summary = db.Column(db.Text, nullable=False)
    plan_json = db.Column(db.Text, nullable=False)
    model_name = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    user = db.relationship("User", back_populates="plans")


class ApiUsage(db.Model):
    """One row per API call. Not stored on the user record."""

    __tablename__ = "api_usage"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    endpoint = db.Column(db.String(255), nullable=False)
    method = db.Column(db.String(10), nullable=False)
    status_code = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, index=True)

    user = db.relationship("User", back_populates="usage")


class Game(db.Model):
    """One rock-paper-scissors match. Separate from the user account."""

    __tablename__ = "games"

    id = db.Column(db.Integer, primary_key=True)
    player1_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    player2_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    status = db.Column(db.String(20), nullable=False, default="waiting")
    p1_wins = db.Column(db.Integer, nullable=False, default=0)
    p2_wins = db.Column(db.Integer, nullable=False, default=0)
    winner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    player1 = db.relationship("User", foreign_keys=[player1_id])
    player2 = db.relationship("User", foreign_keys=[player2_id])
    rounds = db.relationship("GameRound", back_populates="game", lazy="dynamic")


class GameRound(db.Model):
    """One throw. The clip itself is not stored, only the sign VideoPrism read."""

    __tablename__ = "game_rounds"

    id = db.Column(db.Integer, primary_key=True)
    game_id = db.Column(db.Integer, db.ForeignKey("games.id"), nullable=False, index=True)
    round_number = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="recording")
    starts_at = db.Column(db.DateTime(timezone=True), nullable=False)
    duration_ms = db.Column(db.Integer, nullable=False, default=3000)
    p1_sign = db.Column(db.String(20), nullable=True)
    p2_sign = db.Column(db.String(20), nullable=True)
    p1_score = db.Column(db.Float, nullable=True)
    p2_score = db.Column(db.Float, nullable=True)
    result = db.Column(db.String(20), nullable=True)

    game = db.relationship("Game", back_populates="rounds")


class MotorSwing(db.Model):
    """One swing of the center motor. Player 1 is on the left, player 2 on the right."""

    __tablename__ = "motor_swings"

    id = db.Column(db.Integer, primary_key=True)
    game_id = db.Column(db.Integer, db.ForeignKey("games.id"), nullable=False, index=True)
    round_number = db.Column(db.Integer, nullable=False)
    direction = db.Column(db.String(10), nullable=False)
    taken = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
