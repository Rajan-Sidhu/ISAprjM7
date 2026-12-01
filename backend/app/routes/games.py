from datetime import datetime, timedelta, timezone

from flask import Blueprint, g, jsonify, request
from sqlalchemy import or_

from ..ai.planner import classify_sign, decode_clip
from ..auth_utils import login_required
from ..database import db
from ..models import Game, GameRound, MotorSwing

games_bp = Blueprint("games", __name__)

WINS_NEEDED = 2
ROUND_MS = 3000
# Both players see the hand cue before the ring starts recording.
READY_SECONDS = 3
# After a result, leave time to read it before the next ring.
NEXT_ROUND_SECONDS = 5
BEATS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}


def utcnow():
    return datetime.now(timezone.utc)


def as_utc(value):
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def active_game(user_id):
    return (
        Game.query.filter(
            Game.status.in_(("waiting", "playing")),
            or_(Game.player1_id == user_id, Game.player2_id == user_id),
        )
        .order_by(Game.id.desc())
        .first()
    )


def latest_round(game):
    return game.rounds.order_by(GameRound.round_number.desc()).first()


def open_round(game, number, delay_seconds):
    row = GameRound(
        game_id=game.id,
        round_number=number,
        status="recording",
        starts_at=utcnow() + timedelta(seconds=delay_seconds),
        duration_ms=ROUND_MS,
    )
    db.session.add(row)
    return row


def judge(left, right):
    if left == right:
        return "tie"
    if BEATS[left] == right:
        return "p1"
    return "p2"


def finish_round(game, row):
    if row.status == "done" or not row.p1_sign or not row.p2_sign:
        return
    outcome = judge(row.p1_sign, row.p2_sign)
    row.result = outcome
    row.status = "done"
    if outcome == "tie":
        game.p1_wins = 0
        game.p2_wins = 0
    elif outcome == "p1":
        game.p2_wins = 0
        game.p1_wins += 1
        kind = "knock" if game.p1_wins >= WINS_NEEDED else "nudge"
        db.session.add(
            MotorSwing(game_id=game.id, round_number=row.round_number, direction=f"{kind}-right")
        )
    elif outcome == "p2":
        game.p1_wins = 0
        game.p2_wins += 1
        kind = "knock" if game.p2_wins >= WINS_NEEDED else "nudge"
        db.session.add(
            MotorSwing(game_id=game.id, round_number=row.round_number, direction=f"{kind}-left")
        )
    if game.p1_wins >= WINS_NEEDED or game.p2_wins >= WINS_NEEDED:
        game.status = "finished"
        game.winner_id = game.player1_id if game.p1_wins > game.p2_wins else game.player2_id
        return
    open_round(game, row.round_number + 1, NEXT_ROUND_SECONDS)


def public_game(game, user_id):
    if game is None:
        return None
    you_are_p1 = game.player1_id == user_id
    opponent = game.player2 if you_are_p1 else game.player1
    your_wins = game.p1_wins if you_are_p1 else game.p2_wins
    their_wins = game.p2_wins if you_are_p1 else game.p1_wins
    current = latest_round(game)
    previous = None
    if current is not None and current.status == "done":
        previous = current
    elif current is not None:
        previous = (
            game.rounds.filter(GameRound.status == "done")
            .order_by(GameRound.round_number.desc())
            .first()
        )
    payload = {
        "id": game.id,
        "status": game.status,
        "your_wins": your_wins,
        "opponent_wins": their_wins,
        "opponent_email": opponent.email if opponent else None,
        "you_won": game.winner_id == user_id if game.winner_id else None,
        "last_result": result_view(previous, you_are_p1) if previous else None,
        "round": None,
    }
    if current and current.status != "done":
        you_sign = current.p1_sign if you_are_p1 else current.p2_sign
        them_sign = current.p2_sign if you_are_p1 else current.p1_sign
        payload["round"] = {
            "number": current.round_number,
            "status": current.status,
            "starts_at": as_utc(current.starts_at).isoformat(),
            "duration_ms": current.duration_ms,
            "you_submitted": you_sign is not None,
            "opponent_submitted": them_sign is not None,
        }
    elif current and current.status == "done" and game.status == "finished":
        payload["round"] = None
    return payload


def result_view(row, you_are_p1):
    your_sign = row.p1_sign if you_are_p1 else row.p2_sign
    their_sign = row.p2_sign if you_are_p1 else row.p1_sign
    if row.result == "tie":
        outcome = "tie"
    elif (row.result == "p1" and you_are_p1) or (row.result == "p2" and not you_are_p1):
        outcome = "you"
    else:
        outcome = "opponent"
    swing = (
        MotorSwing.query.filter_by(game_id=row.game_id, round_number=row.round_number)
        .order_by(MotorSwing.id.desc())
        .first()
    )
    return {
        "round": row.round_number,
        "your_sign": your_sign,
        "opponent_sign": their_sign,
        "result": outcome,
        "swing": swing.direction if swing else None,
    }


@games_bp.get("/hardware/swing")
def next_swing():
    """The ESP32 takes the next swing. Right hits player 2. Left hits player 1."""
    swing = (
        MotorSwing.query.filter_by(taken=False).order_by(MotorSwing.id.asc()).first()
    )
    if swing is None:
        return jsonify(swing=None)
    swing.taken = True
    db.session.commit()
    return jsonify(swing={"id": swing.id, "direction": swing.direction, "round": swing.round_number})


@games_bp.post("/join")
@login_required
def join():
    existing = active_game(g.user.id)
    if existing is not None:
        return jsonify(game=public_game(existing, g.user.id))

    waiting = (
        Game.query.filter(Game.status == "waiting", Game.player1_id != g.user.id)
        .order_by(Game.id.asc())
        .first()
    )
    if waiting is None:
        game = Game(player1_id=g.user.id, status="waiting")
        db.session.add(game)
        db.session.commit()
        return jsonify(game=public_game(game, g.user.id)), 201

    waiting.player2_id = g.user.id
    waiting.status = "playing"
    open_round(waiting, 1, READY_SECONDS)
    db.session.commit()
    return jsonify(game=public_game(waiting, g.user.id))


@games_bp.get("/current")
@login_required
def current():
    game = active_game(g.user.id)
    if game is None:
        game = (
            Game.query.filter(
                Game.status == "finished",
                or_(Game.player1_id == g.user.id, Game.player2_id == g.user.id),
            )
            .order_by(Game.id.desc())
            .first()
        )
    return jsonify(game=public_game(game, g.user.id))


@games_bp.post("/<int:game_id>/throw")
@login_required
def throw(game_id):
    game = db.session.get(Game, game_id)
    if game is None or g.user.id not in (game.player1_id, game.player2_id):
        return jsonify(error="Game not found"), 404
    if game.status != "playing":
        return jsonify(error="This game is not ready for a throw"), 409
    row = latest_round(game)
    if row is None or row.status != "recording":
        return jsonify(error="There is no open round"), 409

    you_are_p1 = game.player1_id == g.user.id
    if (you_are_p1 and row.p1_sign) or (not you_are_p1 and row.p2_sign):
        return jsonify(error="You already sent this round"), 409

    data = request.get_json(silent=True) or {}
    try:
        clip = decode_clip(data.get("frames"))
        sign = classify_sign(clip)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except RuntimeError as exc:
        return jsonify(error=str(exc)), 503

    if you_are_p1:
        row.p1_sign = sign["id"]
        row.p1_score = sign["score"]
    else:
        row.p2_sign = sign["id"]
        row.p2_score = sign["score"]
    db.session.commit()
    db.session.refresh(row)
    db.session.refresh(game)
    finish_round(game, row)
    db.session.commit()
    return jsonify(game=public_game(game, g.user.id), sign=sign)


@games_bp.post("/leave")
@login_required
def leave():
    game = active_game(g.user.id)
    if game is None:
        return jsonify(game=None)
    if game.status == "waiting":
        game.status = "cancelled"
    elif game.status == "playing":
        game.status = "finished"
        game.winner_id = game.player2_id if game.player1_id == g.user.id else game.player1_id
    db.session.commit()
    return jsonify(game=public_game(game, g.user.id))
