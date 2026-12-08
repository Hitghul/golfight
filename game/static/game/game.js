const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");

let ws = null;
let level = null;
let balls = null;
let turn = 0;
let canShoot = false;
let aimStart = null;
let hits = [];
let mouse = null;
let winner = null;
let myPlayer = null;
let phase = null;
let step = 0;
let actor = 0;
let holes = null;
let traps = [];
let removeRound = false;
let wallStart = null;
let speeds = [];
let waiting = false;
const MAX_WALL_LENGTH = 75;

function onMessage(event) {
  const data = JSON.parse(event.data);
  if (data.type === "level") {
    level = data;
    winner = data.winner ?? null;
    wallStart = null;
    document.getElementById("vote").hidden = winner === null;
  } else if (data.type === "state") {
    balls = data.balls;
    turn = data.turn;
    canShoot = data.can_shoot;
    hits = data.hits;
    phase = data.phase;
    step = data.step;
    actor = data.actor;
    holes = data.holes;
    traps = data.traps || [];
    removeRound = data.remove_round;
    speeds = data.speeds;
    waiting = data.waiting;
    } else if (data.type === "scored") {
    winner = data.player;
    level.score = data.score;
    if (balls.length > 1) {
      document.getElementById("vote").hidden = false;
    }
  } else if (data.type === "you") {
    myPlayer = data.player;
  } else if (data.type === "forfeit") {
    alert("Your opponent left the game");
  } else if (data.type === "quit") {
    backToMenu();
  }
}

function showScreen(id) {
  for (const screen of document.querySelectorAll(".screen")) screen.hidden = true;
  document.getElementById(id).hidden = false;
}

function backToMenu() {
  if (roomId) {
    location.href = "/lobby/";
    return;
  }
  ws.close();
  balls = null;
  showScreen("menu");
}

function sendVote(choice) {
    ws.send(JSON.stringify({vote: choice}));
    document.getElementById("vote").hidden = true;
}

function startGame(path) {
  showScreen("play");
  ws = new WebSocket(location.origin.replace("http", "ws") + path);
  ws.onmessage = onMessage;
}

function startOnlineGame() {
  document.getElementById("back-button").textContent = "Leave the game";
  startGame("/ws/online/" + roomId);
  ws.onclose = () => location.href = "/lobby/";
}

function mousePos(event) {
  const rect = canvas.getBoundingClientRect();
  const ratio = canvas.width / rect.width;
  return [(event.clientX - rect.left) * ratio, (event.clientY - rect.top) * ratio];
}

function isMyAction() {
  return myPlayer === null || actor === myPlayer;
}

function canTrap() {
  return phase === "trap" && isMyAction() && winner === null;
}

function canShootNow() {
  return canShoot && winner === null && (!phase || phase === "shoot") && (myPlayer === null || turn === myPlayer);
}

function playerName(player) {
  return level.names[player] || `Player ${player + 1}`;
}

function sendSkip() {
  ws.send(JSON.stringify({skip: true}));
}

function distanceToWall([px, py], [x1, y1, x2, y2]) {
  const dx = x2 - x1;
  const dy = y2 - y1;
  const lengthSquared = dx * dx + dy * dy;
  let t = 0;
  if (lengthSquared > 0) {
    t = ((px - x1) * dx + (py - y1) * dy) / lengthSquared;
    t = Math.max(0, Math.min(1, t));
  }
  return Math.hypot(x1 + t * dx - px, y1 + t * dy - py);
}

function getOuterPoly(walls) {
  const poly = [];
  for (const [x1, y1, x2, y2] of walls) {
    poly.push([x1, y1]);
    if (x2 === poly[0][0] && y2 === poly[0][1]) return poly;
  }
  return poly;
}

function insideMap([x, y], margin = 0) {
  const poly = getOuterPoly(level.walls);
  let inside = false;
  for (let i = 0; i < poly.length; i++) {
    const [x1, y1] = poly[i];
    const [x2, y2] = poly[(i + 1) % poly.length];
    if ((y1 > y) !== (y2 > y) && x < x1 + (y - y1) * (x2 - x1) / (y2 - y1)) {
      inside = !inside;
    }
  }
  if (!inside) return false;
  return !margin || level.walls.every((w) => distanceToWall([x, y], w) >= margin);
}

function wallUnder(pos) {
  return traps.findIndex((wall) => distanceToWall(pos, wall) < 15);
}

function limitWall(start, end) {
  const dx = end[0] - start[0];
  const dy = end[1] - start[1];
  const length = Math.hypot(dx, dy);
  if (length <= MAX_WALL_LENGTH) {
    return end;
  }
  return [start[0] + dx * MAX_WALL_LENGTH / length, start[1] + dy * MAX_WALL_LENGTH / length];
}

function trapClick(pos) {
  if (removeRound) {
    const index = wallUnder(pos);
    if (index >= 0) {
      ws.send(JSON.stringify({remove_wall: index}));
    }
  } else if (wallStart) {
    const end = limitWall(wallStart, pos);
    if (insideMap(end) && Math.hypot(end[0] - wallStart[0], end[1] - wallStart[1]) >= 10) {
      ws.send(JSON.stringify({add_wall: [...wallStart, ...end]}));
      wallStart = null;
    }
  } else if (insideMap(pos)) {
    wallStart = pos;
  }
}

function actionText() {
  if (phase === "placement" && step % 2 === 0) return "Place a ball";
  if (phase === "placement") return "Place a hole";
  if (phase === "trap" && removeRound) return "Remove a wall";
  if (phase === "trap") return "Place a wall";
  return null;
}

canvas.onmousedown = (event) => {
  if (!balls || !canShoot || winner !== null) return;
  if (phase === "placement") {
    const pos = mousePos(event);
    if (isMyAction() && insideMap(pos, 25)) ws.send(JSON.stringify({place: pos}));
    return;
  }
  if (phase === "trap") {
    if (canTrap()) trapClick(mousePos(event));
    return;
  }
  if (phase === "moving") return;
  if (myPlayer !== null && turn !== myPlayer) return;
  aimStart = balls[turn];
  mouse = mousePos(event);
};

window.onmousemove = (event) => {
  mouse = mousePos(event);
};

window.onmouseup = (event) => {
  if (!aimStart) return;
  ws.send(JSON.stringify([aimStart, mousePos(event)]));
  aimStart = null;
};

function drawLine(x1, y1, x2, y2, width, color) {
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.stroke();
}

function drawCircle(x, y, radius, color) {
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, Math.PI * 2);
  ctx.fill();
}

function drawHoles() {
  if (!holes) {
    drawCircle(level.hole_pos[0], level.hole_pos[1], 15, "black");
    return;
  }
  for (let player = 0; player < holes.length; player++) {
    drawCircle(holes[player][0], holes[player][1], 18, `rgb(${level.colors[player]})`);
    drawCircle(holes[player][0], holes[player][1], 15, "black");
  }
}

function drawTraps() {
  let hovered = -1;
  if (canTrap() && removeRound && mouse) {
    hovered = wallUnder(mouse);
  }
  for (let i = 0; i < traps.length; i++) {
    const [x1, y1, x2, y2] = traps[i];
    let color = "#8b4513";
    if (i === hovered) {
      color = "red";
    }
    drawLine(x1, y1, x2, y2, 10, color);
  }
  if (wallStart && mouse) {
    const [x2, y2] = limitWall(wallStart, mouse);
    drawLine(wallStart[0], wallStart[1], x2, y2, 10, insideMap([x2, y2]) ? "#8b4513" : "red");
  }
}

function draw() {
  ctx.fillStyle = "#228b22";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  if (balls) {
    for (const zone of level.zones || []) {
      if (zone.type === "sand") {
        ctx.fillStyle = "rgb(218, 165, 32)";
      } else {
        ctx.fillStyle = "rgb(30, 144, 255)";
      }
      ctx.fillRect(...zone.rect);
    }
    drawHoles();
    for (const [x1, y1, x2, y2] of level.walls) {
      drawLine(x1, y1, x2, y2, 10, "#8b4513");
    }
    drawTraps();
    document.getElementById("skip").hidden = !canTrap();
    for (let player = 0; player < balls.length; player++) {
      if (player !== winner) drawCircle(balls[player][0], balls[player][1], 10, `rgb(${level.colors[player]})`);
    }
    ctx.fillStyle = "white";
    ctx.font = "bold 28px Arial";
    ctx.fillText(`Score : ${level.score.join(" - ")}`, 20, 45);
    for (let player = 0; player < hits.length; player++) {
      ctx.fillStyle = `rgb(${level.colors[player]})`;
      ctx.fillText(`${playerName(player)} · Hits : ${hits[player]} · Speed : ${speeds[player]}`, 20, 85 + 40 * player);
    }
    ctx.fillStyle = canShootNow() ? "lime" : "silver";
    ctx.fillText(canShootNow() ? "Ready to shoot" : "Cannot shoot yet", 20, 85 + 40 * hits.length);
    if (waiting) {
      ctx.fillStyle = "white";
      ctx.fillText("Waiting for the opponent...", 20, canvas.height - 30);
    }
    if (balls.length > 1) {
      ctx.fillStyle = `rgb(${level.colors[actor]})`;
      let text = `Turn : Player ${actor + 1}`;
      if (myPlayer !== null) {
        if (actor === myPlayer) {
          text = "Your turn";
        } else {
          text = "Opponent's turn";
        }
      }
      if (isMyAction() && actionText()) {
        text = actionText();
      }
      ctx.fillText(text, canvas.width - 250, 45);
    }
    if (aimStart) {
      const dx = aimStart[0] - mouse[0];
      const dy = aimStart[1] - mouse[1];
      const scale = Math.min(1, level.max_power / Math.hypot(dx, dy));
      const [x, y] = balls[turn];
      drawLine(x, y, x + dx * scale, y + dy * scale, 4, "yellow");
    }
    if (winner !== null) {
      ctx.fillStyle = "rgba(0, 0, 0, 0.5)";
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = "gold";
      ctx.textAlign = "center";
      ctx.font = "bold 50px Arial";
      ctx.fillText(balls.length > 1 ? `${playerName(winner)} wins !` : "Scored !", canvas.width / 2, canvas.height / 2);
      ctx.textAlign = "left";
    }
  }
  requestAnimationFrame(draw);
}

draw();

const roomId = new URLSearchParams(location.search).get("room");
if (roomId) {
  startOnlineGame();
}