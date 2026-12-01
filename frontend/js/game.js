const camera = document.querySelector("#camera");
const findGame = document.querySelector("#find-game");
const leaveGame = document.querySelector("#leave-game");
const gameStatus = document.querySelector("#game-status");
const gameResult = document.querySelector("#game-result");
const youScore = document.querySelector("#you-score");
const oppScore = document.querySelector("#opp-score");
const timerLabel = document.querySelector("#timer-label");
const cameraError = document.querySelector("#camera-error");
const snap = document.querySelector("#snap-progress");
const ringLength = 2 * Math.PI * 46;

snap.style.strokeDasharray = String(ringLength);
snap.style.strokeDashoffset = String(ringLength);

const arena = document.querySelector("#arena");
let game = null;
let sentKey = "";
let shownHit = "";
let frames = [];
let lastGrab = 0;
let sending = false;
const canvas = document.createElement("canvas");
canvas.width = 288;
canvas.height = 288;
const context = canvas.getContext("2d");

function grabFrame() {
  if (!camera.videoWidth) return;
  const side = Math.min(camera.videoWidth, camera.videoHeight);
  const sx = (camera.videoWidth - side) / 2;
  const sy = (camera.videoHeight - side) / 2;
  context.drawImage(camera, sx, sy, side, side, 0, 0, 288, 288);
  frames.push(canvas.toDataURL("image/jpeg", 0.7));
  if (frames.length > 12) frames.shift();
}

function setRing(progress) {
  const clamped = Math.max(0, Math.min(1, progress));
  snap.style.strokeDashoffset = String(ringLength * (1 - clamped));
}

function resultText(result) {
  if (!result) return "";
  const yours = result.your_sign || "nothing";
  const theirs = result.opponent_sign || "nothing";
  if (result.result === "tie") {
    return `Tie. You both threw ${yours}. Play again.`;
  }
  const knock = (result.swing || "").startsWith("knock");
  if (result.result === "you") {
    return knock
      ? `You threw ${yours}. They threw ${theirs}. Two in a row. The motor knocks their head off.`
      : `You threw ${yours}. They threw ${theirs}. The motor nudges toward them.`;
  }
  return knock
    ? `You threw ${yours}. They threw ${theirs}. Two in a row. The motor knocks your head off.`
    : `You threw ${yours}. They threw ${theirs}. The motor nudges toward you.`;
}

function swingAtLoser(current) {
  const result = current && current.last_result;
  if (!result || result.result === "tie") {
    arena.className = "arena";
    return;
  }
  const key = `${current.id}-${result.round}`;
  if (shownHit === key) return;
  shownHit = key;
  const knock = (result.swing || "").startsWith("knock");
  const side = result.result === "you" ? "right" : "left";
  arena.className = "arena";
  void arena.offsetWidth;
  arena.className = `arena ${knock ? "knock" : "nudge"}-${side}`;
}

function paint(now) {
  if (!game) {
    gameStatus.textContent = "Find an opponent to start.";
    timerLabel.textContent = "";
    setRing(0);
    return;
  }
  swingAtLoser(game);
  youScore.textContent = `You ${game.your_wins} in a row`;
  oppScore.textContent = `${game.opponent_email || "Opponent"} ${game.opponent_wins} in a row`;
  if (game.status === "waiting") {
    gameStatus.textContent = "Waiting for another player.";
    timerLabel.textContent = "Camera on";
    setRing(0);
    return;
  }
  if (game.status === "finished") {
    gameStatus.textContent = game.you_won ? "You won the match." : "You lost the match.";
    gameResult.textContent = resultText(game.last_result);
    timerLabel.textContent = "";
    setRing(0);
    findGame.hidden = false;
    findGame.textContent = "Play again";
    return;
  }
  const round = game.round;
  if (!round) {
    gameStatus.textContent = "Get ready.";
    return;
  }
  const start = Date.parse(round.starts_at);
  const end = start + round.duration_ms;
  if (now < start) {
    const seconds = Math.ceil((start - now) / 1000);
    gameStatus.textContent = `Round ${round.number}. Show your hand when the ring starts.`;
    timerLabel.textContent = String(seconds);
    setRing(0);
    frames = [];
    return;
  }
  if (now <= end && !round.you_submitted && sentKey !== `${game.id}-${round.number}`) {
    gameStatus.textContent = "Hold your sign up.";
    timerLabel.textContent = "";
    setRing((now - start) / round.duration_ms);
    if (now - lastGrab > 280) {
      grabFrame();
      lastGrab = now;
    }
    return;
  }
  setRing(1);
  if (!round.you_submitted && sentKey !== `${game.id}-${round.number}`) {
    sentKey = `${game.id}-${round.number}`;
    sendThrow();
  }
  timerLabel.textContent = round.opponent_submitted ? "Deciding" : "Waiting";
  gameStatus.textContent = round.opponent_submitted
    ? "VideoPrism is reading both clips."
    : "Clip sent. Waiting for the other player.";
  if (game.last_result && game.last_result.round !== round.number) {
    gameResult.textContent = resultText(game.last_result);
  }
}

async function sendThrow() {
  if (sending || !game) return;
  sending = true;
  cameraError.textContent = "";
  const payload = frames.slice();
  try {
    const result = await api(`/api/v1/games/${game.id}/throw`, {
      method: "POST",
      body: JSON.stringify({ frames: payload.length ? payload : frames }),
    });
    game = result.game;
    if (game.last_result) gameResult.textContent = resultText(game.last_result);
  } catch (error) {
    cameraError.textContent = error.message;
    sentKey = "";
  } finally {
    sending = false;
  }
}

async function ensureCamera() {
  if (camera.srcObject) {
    camera.hidden = false;
    return;
  }
  const stream = await navigator.mediaDevices.getUserMedia({
    video: { facingMode: "user", width: 640, height: 480 },
    audio: false,
  });
  camera.srcObject = stream;
  camera.hidden = false;
  await camera.play();
}

findGame.addEventListener("click", async () => {
  cameraError.textContent = "";
  findGame.disabled = true;
  try {
    await ensureCamera();
    const result = await api("/api/v1/games/join", { method: "POST" });
    game = result.game;
    leaveGame.hidden = false;
    findGame.hidden = game.status !== "finished";
  } catch (error) {
    cameraError.textContent = error.message;
  } finally {
    findGame.disabled = false;
  }
});

leaveGame.addEventListener("click", async () => {
  const result = await api("/api/v1/games/leave", { method: "POST" });
  game = result.game && result.game.status === "finished" ? null : result.game;
  leaveGame.hidden = true;
  findGame.hidden = false;
  findGame.textContent = "Find a game";
  gameResult.textContent = "";
});

setInterval(async () => {
  paint(Date.now());
  if (!game || game.status === "finished") return;
  try {
    const result = await api("/api/v1/games/current");
    if (result.game) {
      game = result.game;
      if (game.last_result) gameResult.textContent = resultText(game.last_result);
      leaveGame.hidden = false;
      findGame.hidden = game.status !== "finished";
    }
  } catch {
    // The sign-in check on this page handles a missing session.
  }
}, 400);
