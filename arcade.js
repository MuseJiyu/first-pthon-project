(() => {
  'use strict';

  const canvas = document.getElementById('game-canvas');
  const ctx = canvas.getContext('2d');
  const homeScreen = document.getElementById('home-screen');
  const playScreen = document.getElementById('play-screen');
  const playingTitle = document.getElementById('playing-title');
  const playHints = document.getElementById('play-hints');
  const snakeTouchControls = document.getElementById('snake-touch-controls');
  const toast = document.getElementById('toast');
  const GAME_NAMES = { sky: 'SKY HOPPER', snake: 'SNAKE', pong: 'NEON PONG', memory: 'MEMORY MATCH' };
  const GAME_HINTS = {
    sky: '<span class="key-hint">SPACE</span> flap <span class="key-hint">P</span> pause <span class="key-hint">R</span> restart <span class="key-hint">ESC</span> arcade',
    snake: '<span class="key-hint">↑ ↓ ← →</span> or <span class="key-hint">W A S D</span> move <span class="key-hint">SPACE</span> start <span class="key-hint">P</span> pause <span class="key-hint">ESC</span> arcade',
    pong: '<span class="key-hint">MOUSE</span> or <span class="key-hint">↑ ↓</span> move <span class="key-hint">SPACE</span> start <span class="key-hint">P</span> pause <span class="key-hint">ESC</span> arcade',
    memory: '<span class="key-hint">CLICK</span> cards <span class="key-hint">R</span> restart <span class="key-hint">ESC</span> arcade'
  };
  let activeGame = null;
  let activeKey = '';
  let previousFrame = 0;
  let toastTimer = 0;

  function savedBest(key) {
    try { return Number(localStorage.getItem(`arcade-hub-${key}`)) || 0; }
    catch (_) { return 0; }
  }

  function setBest(key, value) {
    const best = Math.max(savedBest(key), Math.floor(value));
    try { localStorage.setItem(`arcade-hub-${key}`, String(best)); }
    catch (_) { /* Playing still works when storage is disabled. */ }
    const label = document.querySelector(`[data-best="${key}"]`);
    if (label) label.textContent = key === 'pong' ? `BEST ${best} WINS` : `BEST ${best}`;
    return best;
  }

  function refreshBests() {
    for (const key of Object.keys(GAME_NAMES)) {
      const label = document.querySelector(`[data-best="${key}"]`);
      if (label) {
        const best = savedBest(key);
        label.textContent = key === 'pong' ? `BEST ${best} WINS` : `BEST ${best}`;
      }
    }
  }

  function notify(message) {
    toast.textContent = message;
    toast.classList.add('visible');
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => toast.classList.remove('visible'), 1900);
  }

  function roundRect(target, x, y, width, height, radius) {
    const r = Math.min(radius, width / 2, height / 2);
    target.beginPath();
    target.moveTo(x + r, y);
    target.arcTo(x + width, y, x + width, y + height, r);
    target.arcTo(x + width, y + height, x, y + height, r);
    target.arcTo(x, y + height, x, y, r);
    target.arcTo(x, y, x + width, y, r);
    target.closePath();
  }

  function drawLabel(target, text, x, y, size, color, weight = 600, align = 'center') {
    target.fillStyle = color;
    target.font = `${weight} ${size}px Manrope, Segoe UI, sans-serif`;
    target.textAlign = align;
    target.textBaseline = 'middle';
    target.fillText(text, x, y);
  }

  function drawOverlay(target, width, height, kicker, title, subtitle, prompt) {
    target.fillStyle = 'rgba(7, 10, 19, .73)';
    target.fillRect(0, 0, width, height);
    const boxWidth = Math.min(width - 34, 390);
    const boxHeight = 192;
    const left = (width - boxWidth) / 2;
    const top = (height - boxHeight) / 2;
    target.save();
    roundRect(target, left, top, boxWidth, boxHeight, 18);
    target.fillStyle = 'rgba(18, 22, 36, .97)';
    target.fill();
    target.strokeStyle = 'rgba(255, 255, 255, .14)';
    target.lineWidth = 1;
    target.stroke();
    drawLabel(target, kicker.toUpperCase(), width / 2, top + 35, 10, '#c7f36b', 600);
    drawLabel(target, title, width / 2, top + 75, Math.min(27, width / 14), '#f5f4f0', 800);
    drawLabel(target, subtitle, width / 2, top + 111, 12, '#a5a8b7', 500);
    roundRect(target, width / 2 - 104, top + 136, 208, 36, 8);
    target.fillStyle = '#c7f36b';
    target.fill();
    drawLabel(target, prompt.toUpperCase(), width / 2, top + 154, 10, '#111522', 800);
    target.restore();
  }

  function openGame(key) {
    activeKey = key;
    const gameSizes = { sky: [480, 640], snake: [480, 480], pong: [800, 520], memory: [620, 600] };
    [canvas.width, canvas.height] = gameSizes[key];
    playingTitle.textContent = GAME_NAMES[key];
    playHints.innerHTML = GAME_HINTS[key];
    snakeTouchControls.hidden = key !== 'snake';
    homeScreen.hidden = true;
    playScreen.hidden = false;
    activeGame = ({ sky: makeSky, snake: makeSnake, pong: makePong, memory: makeMemory })[key]();
    previousFrame = performance.now();
    canvas.focus({ preventScroll: true });
    render();
  }

  function closeGame() {
    activeGame = null;
    activeKey = '';
    playScreen.hidden = true;
    homeScreen.hidden = false;
    refreshBests();
    document.getElementById('home-link').focus({ preventScroll: true });
  }

  document.querySelectorAll('[data-game]').forEach((button) => {
    button.addEventListener('click', () => openGame(button.dataset.game));
  });
  document.getElementById('back-button').addEventListener('click', closeGame);
  document.getElementById('home-link').addEventListener('click', (event) => {
    event.preventDefault();
    if (activeGame) closeGame();
  });
  document.getElementById('restart-button').addEventListener('click', () => {
    if (activeGame) activeGame.restart();
    canvas.focus({ preventScroll: true });
  });
  snakeTouchControls.addEventListener('click', (event) => {
    const direction = event.target.closest('[data-direction]')?.dataset.direction;
    if (!activeGame || !direction) return;
    const keys = { up: 'ArrowUp', down: 'ArrowDown', left: 'ArrowLeft', right: 'ArrowRight' };
    activeGame.keyDown({ key: keys[direction], code: keys[direction] });
    canvas.focus({ preventScroll: true });
  });

  window.addEventListener('keydown', (event) => {
    if (!activeGame) return;
    if (event.key === 'Escape') {
      event.preventDefault();
      closeGame();
      return;
    }
    if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', ' '].includes(event.key)) event.preventDefault();
    if (event.key.toLowerCase() === 'r' && activeGame.restart) {
      activeGame.restart();
      return;
    }
    activeGame.keyDown(event);
  });

  function canvasPoint(event) {
    const rect = canvas.getBoundingClientRect();
    return { x: (event.clientX - rect.left) * canvas.width / rect.width, y: (event.clientY - rect.top) * canvas.height / rect.height };
  }
  canvas.addEventListener('pointerdown', (event) => {
    if (!activeGame) return;
    canvas.focus({ preventScroll: true });
    activeGame.pointerDown(canvasPoint(event));
  });
  canvas.addEventListener('pointermove', (event) => {
    if (activeGame && activeGame.pointerMove) activeGame.pointerMove(canvasPoint(event));
  });

  function render(now = performance.now()) {
    if (!activeGame) return;
    const dt = Math.min(0.035, Math.max(0, (now - previousFrame) / 1000));
    previousFrame = now;
    activeGame.update(dt);
    activeGame.draw(ctx);
    window.requestAnimationFrame(render);
  }

  function makeSky() {
    const width = 480, height = 640, ground = 566, gap = 164, pipeWidth = 68;
    let state = 'ready', birdY = 280, velocity = 0, pipes = [], elapsed = 0, score = 0, flash = 0;
    const best = savedBest('sky');
    function flap() {
      if (state === 'ready') state = 'playing';
      if (state === 'playing') velocity = -430;
    }
    function restart() { state = 'ready'; birdY = 280; velocity = 0; pipes = []; elapsed = 0; score = 0; }
    function addPipe(x = width + 30) {
      const top = 76 + Math.random() * (ground - gap - 150);
      pipes.push({ x, top, scored: false });
    }
    function update(dt) {
      flash = Math.max(0, flash - dt);
      if (state !== 'playing') return;
      elapsed += dt;
      velocity += 1350 * dt;
      birdY += velocity * dt;
      if (elapsed > 1.42) { elapsed = 0; addPipe(); }
      for (const pipe of pipes) {
        pipe.x -= 190 * dt;
        if (!pipe.scored && pipe.x + pipeWidth < 105) {
          pipe.scored = true;
          score += 1;
          setBest('sky', score);
        }
        const overlapsX = 105 + 15 > pipe.x && 105 - 15 < pipe.x + pipeWidth;
        if (overlapsX && (birdY - 13 < pipe.top || birdY + 13 > pipe.top + gap)) state = 'over';
      }
      pipes = pipes.filter((pipe) => pipe.x > -pipeWidth - 5);
      if (birdY < 10 || birdY + 15 > ground) state = 'over';
      if (state === 'over') flash = .3;
    }
    function draw(target) {
      const sky = target.createLinearGradient(0, 0, 0, height);
      sky.addColorStop(0, '#72cce2'); sky.addColorStop(1, '#c9eff0');
      target.fillStyle = sky; target.fillRect(0, 0, width, height);
      for (let i = 0; i < 5; i++) {
        const x = ((i * 127 + 35 - (state === 'playing' ? (Date.now() / 55) % 650 : 0)) % 600 + 600) % 600 - 45;
        target.fillStyle = 'rgba(255,255,255,.38)';
        target.beginPath(); target.ellipse(x, 78 + i % 3 * 55, 31, 9, 0, 0, Math.PI * 2); target.fill();
      }
      for (const pipe of pipes) {
        target.fillStyle = '#36a66f'; target.strokeStyle = '#237a55'; target.lineWidth = 3;
        target.fillRect(pipe.x, 0, pipeWidth, pipe.top);
        target.strokeRect(pipe.x + 1, -2, pipeWidth - 2, pipe.top + 2);
        target.fillRect(pipe.x - 6, pipe.top - 20, pipeWidth + 12, 20);
        target.strokeRect(pipe.x - 5, pipe.top - 19, pipeWidth + 10, 18);
        target.fillRect(pipe.x, pipe.top + gap, pipeWidth, ground - pipe.top - gap);
        target.strokeRect(pipe.x + 1, pipe.top + gap, pipeWidth - 2, ground - pipe.top - gap + 2);
        target.fillRect(pipe.x - 6, pipe.top + gap, pipeWidth + 12, 20);
        target.strokeRect(pipe.x - 5, pipe.top + gap + 1, pipeWidth + 10, 18);
      }
      target.fillStyle = '#d5c276'; target.fillRect(0, ground, width, height - ground);
      target.fillStyle = '#85c56d'; target.fillRect(0, ground, width, 12);
      target.fillStyle = 'rgba(84,100,67,.22)';
      for (let i = 0; i < 20; i++) target.fillRect((i * 37 - (state === 'playing' ? Date.now() / 35 % 37 : 0)), ground + 20 + i % 3 * 13, 15, 3);
      target.save(); target.translate(105, birdY); target.rotate(Math.max(-.45, Math.min(.7, velocity / 700)));
      target.fillStyle = '#f4d34f'; target.strokeStyle = '#c69728'; target.lineWidth = 3;
      target.beginPath(); target.ellipse(0, 0, 17, 13, 0, 0, Math.PI * 2); target.fill(); target.stroke();
      target.fillStyle = '#fff'; target.beginPath(); target.arc(8, -5, 5, 0, Math.PI * 2); target.fill();
      target.fillStyle = '#253044'; target.beginPath(); target.arc(10, -5, 2, 0, Math.PI * 2); target.fill();
      target.fillStyle = '#ef875b'; target.beginPath(); target.moveTo(14, 1); target.lineTo(25, 4); target.lineTo(14, 7); target.fill();
      target.restore();
      drawLabel(target, String(score), width / 2, 47, 34, '#fff', 800);
      if (state === 'ready') drawOverlay(target, width, height, `BEST ${best}`, 'Sky Hopper', 'Tap or press Space to flap through the gaps.', 'Tap / Space to start');
      if (state === 'over') drawOverlay(target, width, height, `SCORE ${score}  ·  BEST ${Math.max(best, score)}`, 'Flight over', 'Try another run and beat your best.', 'Tap / Space to play again');
      if (state === 'paused') drawOverlay(target, width, height, 'PAUSED', 'Take a breather', 'Your flight is waiting right here.', 'Press P to resume');
    }
    return { update, draw, restart, keyDown(event) { if (event.code === 'Space' || event.key === 'ArrowUp') { if (state === 'over') restart(); flap(); } if (event.key.toLowerCase() === 'p') state = state === 'paused' ? 'playing' : state === 'playing' ? 'paused' : state; }, pointerDown() { if (state === 'over') restart(); flap(); } };
  }

  function makeSnake() {
    const width = 480, height = 480, cell = 24, count = 20;
    let state = 'ready', body, direction, nextDirection, food, score, timer;
    function placeFood() {
      do { food = { x: Math.floor(Math.random() * count), y: Math.floor(Math.random() * count) }; }
      while (body.some((part) => part.x === food.x && part.y === food.y));
    }
    function reset() {
      state = 'ready'; body = [{ x: 7, y: 10 }, { x: 6, y: 10 }, { x: 5, y: 10 }];
      direction = { x: 1, y: 0 }; nextDirection = { x: 1, y: 0 }; score = 0; timer = 0; placeFood();
    }
    function turn(x, y) {
      if (x + direction.x === 0 && y + direction.y === 0) return;
      nextDirection = { x, y };
      if (state === 'ready') state = 'playing';
    }
    function tick() {
      direction = nextDirection;
      const head = { x: body[0].x + direction.x, y: body[0].y + direction.y };
      const eating = head.x === food.x && head.y === food.y;
      const collisionBody = eating ? body : body.slice(0, -1);
      if (head.x < 0 || head.y < 0 || head.x >= count || head.y >= count || collisionBody.some((part) => part.x === head.x && part.y === head.y)) {
        state = 'over'; return;
      }
      body.unshift(head);
      if (eating) { score += 1; setBest('snake', score); placeFood(); }
      else body.pop();
    }
    function update(dt) {
      if (state !== 'playing') return;
      timer += dt;
      const step = Math.max(.072, .12 - score * .0015);
      while (timer >= step) { timer -= step; tick(); if (state !== 'playing') break; }
    }
    function draw(target) {
      target.fillStyle = '#101a19'; target.fillRect(0, 0, width, height);
      target.strokeStyle = 'rgba(175, 219, 177, .065)'; target.lineWidth = 1;
      for (let i = 0; i <= count; i++) { target.beginPath(); target.moveTo(i * cell, 0); target.lineTo(i * cell, height); target.stroke(); target.beginPath(); target.moveTo(0, i * cell); target.lineTo(width, i * cell); target.stroke(); }
      target.save(); target.shadowColor = '#ff7e68'; target.shadowBlur = 14;
      target.fillStyle = '#ff806b'; target.beginPath(); target.arc(food.x * cell + cell / 2, food.y * cell + cell / 2, cell * .34, 0, Math.PI * 2); target.fill(); target.restore();
      body.forEach((part, index) => {
        const inset = index === 0 ? 2 : 3;
        target.fillStyle = index === 0 ? '#d3f878' : `rgba(151, 218, 106, ${Math.max(.52, .95 - index * .015)})`;
        roundRect(target, part.x * cell + inset, part.y * cell + inset, cell - inset * 2, cell - inset * 2, 6); target.fill();
        if (index === 0) {
          target.fillStyle = '#34472a';
          const eye1 = { x: direction.x === 1 ? 17 : direction.x === -1 ? 7 : 8, y: direction.y === 1 ? 17 : direction.y === -1 ? 7 : 8 };
          const eye2 = { x: direction.x === 1 ? 17 : direction.x === -1 ? 7 : 16, y: direction.y === 1 ? 17 : direction.y === -1 ? 7 : 16 };
          target.beginPath(); target.arc(part.x * cell + eye1.x, part.y * cell + eye1.y, 1.7, 0, Math.PI * 2); target.arc(part.x * cell + eye2.x, part.y * cell + eye2.y, 1.7, 0, Math.PI * 2); target.fill();
        }
      });
      drawLabel(target, `SCORE  ${score}`, 14, 18, 11, '#dce2dc', 700, 'left');
      drawLabel(target, `BEST  ${savedBest('snake')}`, width - 14, 18, 11, '#aeb8ad', 600, 'right');
      if (state === 'ready') drawOverlay(target, width, height, `BEST ${savedBest('snake')}`, 'Snake', 'Collect the glowing fruit. Avoid your tail.', 'Press Space / a direction');
      if (state === 'over') drawOverlay(target, width, height, `SCORE ${score}  ·  BEST ${Math.max(savedBest('snake'), score)}`, 'Game over', 'One more try? Watch your tail.', 'Press R to try again');
      if (state === 'paused') drawOverlay(target, width, height, 'PAUSED', 'Snake is resting', 'Your next turn is up to you.', 'Press P to resume');
    }
    reset();
    return {
      update, draw, restart: reset,
      keyDown(event) {
        const key = event.key.toLowerCase();
        if (key === 'p') { if (state === 'playing') state = 'paused'; else if (state === 'paused') state = 'playing'; return; }
        if (state === 'over' && ['arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'w', 'a', 's', 'd', ' '].includes(key)) reset();
        if (key === 'arrowup' || key === 'w') turn(0, -1);
        else if (key === 'arrowdown' || key === 's') turn(0, 1);
        else if (key === 'arrowleft' || key === 'a') turn(-1, 0);
        else if (key === 'arrowright' || key === 'd') turn(1, 0);
        else if (key === ' ') state = state === 'ready' ? 'playing' : state;
      },
      pointerDown() { if (state === 'ready') state = 'playing'; }
    };
  }

  function makePong() {
    const width = 800, height = 520, paddleHeight = 104, paddleWidth = 13, ballRadius = 9, winningScore = 7;
    let state = 'ready', playerY = height / 2, cpuY = height / 2, ballX = width / 2, ballY = height / 2;
    let vx = 0, vy = 0, playerScore = 0, cpuScore = 0, pointTimer = 0, pausedState = 'playing';
    function serve(direction) {
      ballX = width / 2; ballY = height / 2;
      const angle = (Math.random() * .72 - .36);
      vx = direction * 360 * Math.cos(angle); vy = 360 * Math.sin(angle);
    }
    function restart() {
      state = 'ready'; playerY = height / 2; cpuY = height / 2;
      playerScore = 0; cpuScore = 0; pointTimer = 0; serve(Math.random() < .5 ? -1 : 1);
    }
    let nextServe = 1;
    function scorePoint(playerScored) {
      if (playerScored) playerScore += 1; else cpuScore += 1;
      nextServe = playerScored ? 1 : -1;
      if (playerScore >= winningScore || cpuScore >= winningScore) {
        state = 'over';
        if (playerScore > cpuScore) setBest('pong', savedBest('pong') + 1);
      } else { state = 'point'; pointTimer = .85; }
    }
    function movePlayer(y) { playerY = Math.max(paddleHeight / 2 + 12, Math.min(height - paddleHeight / 2 - 12, y)); }
    function update(dt) {
      if (state === 'point') {
        pointTimer -= dt;
        if (pointTimer <= 0) { serve(nextServe); state = 'playing'; }
        return;
      }
      if (state !== 'playing') return;
      const cpuTarget = ballX > width * .48 ? ballY + Math.sign(ballY - cpuY) * 12 : height / 2;
      cpuY += Math.max(-290 * dt, Math.min(290 * dt, cpuTarget - cpuY));
      ballX += vx * dt; ballY += vy * dt;
      if (ballY < ballRadius || ballY > height - ballRadius) { vy *= -1; ballY = Math.max(ballRadius, Math.min(height - ballRadius, ballY)); }
      const leftX = 42, rightX = width - 42 - paddleWidth;
      if (vx < 0 && ballX - ballRadius <= leftX + paddleWidth && ballX > leftX && Math.abs(ballY - playerY) <= paddleHeight / 2 + ballRadius) {
        ballX = leftX + paddleWidth + ballRadius; vx = Math.abs(vx) * 1.045; vy += ((ballY - playerY) / (paddleHeight / 2)) * 110;
      }
      if (vx > 0 && ballX + ballRadius >= rightX && ballX < rightX + paddleWidth && Math.abs(ballY - cpuY) <= paddleHeight / 2 + ballRadius) {
        ballX = rightX - ballRadius; vx = -Math.abs(vx) * 1.035; vy += ((ballY - cpuY) / (paddleHeight / 2)) * 95;
      }
      const speed = Math.hypot(vx, vy);
      if (speed > 660) { vx *= 660 / speed; vy *= 660 / speed; }
      if (ballX < -ballRadius) scorePoint(false);
      else if (ballX > width + ballRadius) scorePoint(true);
    }
    function draw(target) {
      target.fillStyle = '#091421'; target.fillRect(0, 0, width, height);
      target.strokeStyle = 'rgba(132, 184, 207, .28)'; target.setLineDash([10, 14]); target.lineWidth = 3;
      target.beginPath(); target.moveTo(width / 2, 20); target.lineTo(width / 2, height - 20); target.stroke(); target.setLineDash([]);
      target.fillStyle = '#f9ab72'; roundRect(target, 42, playerY - paddleHeight / 2, paddleWidth, paddleHeight, 7); target.fill();
      target.fillStyle = '#8bd8e9'; roundRect(target, width - 42 - paddleWidth, cpuY - paddleHeight / 2, paddleWidth, paddleHeight, 7); target.fill();
      target.save(); target.shadowColor = '#e5f3ff'; target.shadowBlur = 20; target.fillStyle = '#f5fbff';
      target.beginPath(); target.arc(ballX, ballY, ballRadius, 0, Math.PI * 2); target.fill(); target.restore();
      drawLabel(target, String(playerScore), width / 2 - 55, 56, 42, '#f9ab72', 800);
      drawLabel(target, String(cpuScore), width / 2 + 55, 56, 42, '#8bd8e9', 800);
      drawLabel(target, 'YOU', 42, 24, 10, '#f9ab72', 700, 'left');
      drawLabel(target, 'CPU', width - 42, 24, 10, '#8bd8e9', 700, 'right');
      if (state === 'ready') drawOverlay(target, width, height, 'FIRST TO SEVEN', 'Neon Pong', 'Move your paddle. The computer is on the right.', 'Press Space / move to start');
      if (state === 'point') { target.fillStyle = 'rgba(7, 10, 19, .54)'; target.fillRect(0, 0, width, height); drawLabel(target, playerScore > cpuScore ? 'POINT FOR YOU' : 'POINT FOR CPU', width / 2, height / 2, 17, '#f5f4f0', 800); }
      if (state === 'over') drawOverlay(target, width, height, `FINAL SCORE  ${playerScore} — ${cpuScore}`, playerScore > cpuScore ? 'You win!' : 'CPU wins this round', 'A new match is one button away.', 'Press R to rematch');
      if (state === 'paused') drawOverlay(target, width, height, 'PAUSED', 'Paddles down', 'The match will be right here.', 'Press P to resume');
    }
    restart();
    return {
      update, draw, restart,
      keyDown(event) {
        const key = event.key.toLowerCase();
        if (key === 'p') { if (state === 'playing') { pausedState = state; state = 'paused'; } else if (state === 'paused') state = pausedState; return; }
        if (key === 'arrowup' || key === 'w') movePlayer(playerY - 35);
        else if (key === 'arrowdown' || key === 's') movePlayer(playerY + 35);
        else if (event.code === 'Space') { if (state === 'over') restart(); if (state === 'ready') { state = 'playing'; serve(Math.random() < .5 ? -1 : 1); } }
      },
      pointerMove(point) { if (state === 'ready') { state = 'playing'; serve(Math.random() < .5 ? -1 : 1); } if (state !== 'paused' && state !== 'over') movePlayer(point.y); },
      pointerDown() { if (state === 'ready') { state = 'playing'; serve(Math.random() < .5 ? -1 : 1); } else if (state === 'over') restart(); }
    };
  }

  function makeMemory() {
    const width = 620, height = 600, cardWidth = 112, cardHeight = 92, gap = 12, startX = 58, startY = 119;
    const symbols = ['✦', '♥', '☾', '◆', '●', '✿', '☀', '♫'];
    let state = 'ready', cards, first = -1, moves = 0, matches = 0, lock = 0, elapsed = 0;
    function reset() {
      const deck = [...symbols, ...symbols].map((symbol, index) => ({ symbol, index, open: false, matched: false }));
      for (let i = deck.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [deck[i], deck[j]] = [deck[j], deck[i]]; }
      cards = deck; state = 'ready'; first = -1; moves = 0; matches = 0; lock = 0; elapsed = 0;
    }
    function begin() { if (state === 'ready') state = 'playing'; }
    function reveal(index) {
      if (state === 'ready') begin();
      if (state !== 'playing' || lock > 0) return;
      const card = cards[index];
      if (!card || card.open || card.matched) return;
      card.open = true;
      if (first === -1) { first = index; return; }
      moves += 1;
      if (cards[first].symbol === card.symbol) {
        cards[first].matched = true; card.matched = true; matches += 1; first = -1;
        if (matches === symbols.length) state = 'over';
      } else { lock = .75; }
    }
    function update(dt) {
      if (state === 'playing') elapsed += dt;
      if (lock > 0) {
        lock -= dt;
        if (lock <= 0) { cards.forEach((card) => { if (!card.matched) card.open = false; }); first = -1; }
      }
    }
    function draw(target) {
      target.fillStyle = '#151321'; target.fillRect(0, 0, width, height);
      target.fillStyle = '#201c31'; target.fillRect(0, 0, width, 82);
      drawLabel(target, 'MATCH EVERY PAIR', 26, 23, 10, '#c6a3ff', 700, 'left');
      drawLabel(target, `MOVES  ${moves}`, width - 158, 25, 11, '#dfd9eb', 700, 'right');
      drawLabel(target, `${Math.floor(elapsed / 60).toString().padStart(2, '0')}:${Math.floor(elapsed % 60).toString().padStart(2, '0')}`, width - 27, 25, 11, '#aaa2bd', 600, 'right');
      cards.forEach((card, index) => {
        const col = index % 4, row = Math.floor(index / 4);
        const x = startX + col * (cardWidth + gap), y = startY + row * (cardHeight + gap);
        const faceUp = card.open || card.matched;
        target.save();
        roundRect(target, x, y, cardWidth, cardHeight, 12);
        target.fillStyle = card.matched ? '#293025' : faceUp ? '#302947' : '#242338'; target.fill();
        target.strokeStyle = card.matched ? 'rgba(190,239,114,.65)' : faceUp ? 'rgba(198,163,255,.7)' : 'rgba(255,255,255,.09)'; target.lineWidth = 1.5; target.stroke();
        if (faceUp) drawLabel(target, card.symbol, x + cardWidth / 2, y + cardHeight / 2, 36, card.matched ? '#c3ed7b' : '#e5d9ff', 600);
        else drawLabel(target, '✳', x + cardWidth / 2, y + cardHeight / 2, 23, '#706a88', 500);
        target.restore();
      });
      if (state === 'ready') drawOverlay(target, width, height, '8 PAIRS · 16 CARDS', 'Memory Match', 'Find matching pairs in as few moves as you can.', 'Tap any card to begin');
      if (state === 'over') drawOverlay(target, width, height, `${moves} MOVES  ·  ${Math.floor(elapsed)} SECONDS`, 'All matched!', 'Lovely memory. Want to beat that score?', 'Press R to shuffle again');
      if (state === 'paused') drawOverlay(target, width, height, 'PAUSED', 'Cards face down', 'Take your time.', 'Press P to resume');
    }
    reset();
    return {
      update, draw, restart: reset,
      keyDown(event) { if (event.key.toLowerCase() === 'p') { if (state === 'playing') state = 'paused'; else if (state === 'paused') state = 'playing'; } },
      pointerDown(point) {
        if (state === 'ready') begin();
        if (state !== 'playing') return;
        const col = Math.floor((point.x - startX) / (cardWidth + gap));
        const row = Math.floor((point.y - startY) / (cardHeight + gap));
        if (col >= 0 && col < 4 && row >= 0 && row < 4) {
          const x = startX + col * (cardWidth + gap), y = startY + row * (cardHeight + gap);
          if (point.x <= x + cardWidth && point.y <= y + cardHeight) reveal(row * 4 + col);
        }
      }
    };
  }

  refreshBests();
  window.requestAnimationFrame(render);
})();
