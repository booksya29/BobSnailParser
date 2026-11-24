// KINETIC // Main Application & Interaction Engine

document.addEventListener('DOMContentLoaded', () => {
  // 1. Initialize WebGL Shader Engine
  const shaderEngine = new QuantumShaderEngine('webgl-canvas');

  // 2. Custom Cursor Follower with Spring Physics
  const cursorDot = document.getElementById('cursor-dot');
  const cursorRing = document.getElementById('cursor-ring');
  let mouseX = window.innerWidth / 2;
  let mouseY = window.innerHeight / 2;
  let ringX = mouseX;
  let ringY = mouseY;

  window.addEventListener('mousemove', (e) => {
    mouseX = e.clientX;
    mouseY = e.clientY;
    cursorDot.style.left = `${mouseX}px`;
    cursorDot.style.top = `${mouseY}px`;

    // Update Telemetry Coords Display
    const normX = ((mouseX / window.innerWidth) * 2 - 1).toFixed(2);
    const normY = (-(mouseY / window.innerHeight) * 2 + 1).toFixed(2);
    const coordsEl = document.getElementById('coords-display');
    if (coordsEl) coordsEl.textContent = `${normX} / ${normY}`;
  });

  function animateCursor() {
    ringX += (mouseX - ringX) * 0.15;
    ringY += (mouseY - ringY) * 0.15;
    cursorRing.style.left = `${ringX}px`;
    cursorRing.style.top = `${ringY}px`;
    requestAnimationFrame(animateCursor);
  }
  animateCursor();

  // Cursor Hover state on interactive elements
  const interactiveEls = document.querySelectorAll('button, a, select, .synth-pad, .bento-card, .pill-choice');
  interactiveEls.forEach(el => {
    el.addEventListener('mouseenter', () => {
      document.body.classList.add('cursor-hover');
      if (window.sfx) window.sfx.playHover();
    });
    el.addEventListener('mouseleave', () => {
      document.body.classList.remove('cursor-hover');
    });
    el.addEventListener('click', () => {
      if (window.sfx && !el.classList.contains('synth-pad')) {
        window.sfx.playClick();
      }
    });
  });

  // 3. 3D Tilt Effect on Bento Cards with Mouse Glare
  const bentoCards = document.querySelectorAll('.bento-card');
  bentoCards.forEach(card => {
    card.addEventListener('mousemove', (e) => {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;

      // Update glare gradient position
      card.style.setProperty('--mouse-x', `${x}px`);
      card.style.setProperty('--mouse-y', `${y}px`);

      // 3D Tilt Rotation
      const centerX = rect.width / 2;
      const centerY = rect.height / 2;
      const rotX = ((y - centerY) / centerY) * -8;
      const rotY = ((x - centerX) / centerX) * 8;

      card.style.transform = `perspective(1000px) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) translateY(-4px)`;
    });

    card.addEventListener('mouseleave', () => {
      card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) translateY(0)';
    });
  });

  // 4. Floating 3D Object Dock Controls (Shapes & Palettes)
  const shapeButtons = document.querySelectorAll('[data-shape]');
  const paletteButtons = document.querySelectorAll('[data-palette]');

  const paletteColors = ['#00f0ff', '#b026ff', '#00ff88', '#ffaa00'];

  shapeButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      shapeButtons.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const shapeIdx = parseInt(btn.getAttribute('data-shape'), 10);
      if (shaderEngine) shaderEngine.setShape(shapeIdx);
      if (window.sfx) window.sfx.playMorph();
    });
  });

  paletteButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      paletteButtons.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const palIdx = parseInt(btn.getAttribute('data-palette'), 10);
      if (shaderEngine) shaderEngine.setPalette(palIdx);

      // Update Root Accent Color
      const accent = paletteColors[palIdx];
      document.documentElement.style.setProperty('--active-accent', accent);
      cursorDot.style.background = accent;
      cursorRing.style.borderColor = accent;
      if (window.sfx) window.sfx.playClick();
    });
  });

  // 5. Interactive 8-Pad Synth Matrix
  const synthPads = document.querySelectorAll('.synth-pad');
  synthPads.forEach(pad => {
    pad.addEventListener('mousedown', () => {
      const padIdx = parseInt(pad.getAttribute('data-pad'), 10);
      triggerPad(padIdx);
    });
  });

  function triggerPad(idx) {
    if (idx < 0 || idx >= synthPads.length) return;
    const pad = synthPads[idx];
    if (window.sfx) window.sfx.playSynthPad(idx);

    // Visual ripple effect
    pad.classList.add('active');
    setTimeout(() => pad.classList.remove('active'), 180);

    // Also pulse the 3D shader
    if (shaderEngine) shaderEngine.triggerPulse();
  }

  // Keyboard 1-8 triggers
  window.addEventListener('keydown', (e) => {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') return;
    const num = parseInt(e.key, 10);
    if (num >= 1 && num <= 8) {
      triggerPad(num - 1);
    }
  });

  // 6. Ambient Cyber Drone Toggle
  const ambientBtn = document.getElementById('ambient-btn');
  const ambientText = document.getElementById('ambient-text');
  ambientBtn.addEventListener('click', () => {
    if (!window.sfx) return;
    const isPlaying = window.sfx.toggleAmbient();
    ambientBtn.classList.toggle('active', isPlaying);
    ambientText.textContent = isPlaying ? 'ВКЛЮЧЕНО' : 'ЗВУК';
  });

  // 7. Live Telemetry Oscilloscope (Quantum Flow Chart)
  const chartCanvas = document.getElementById('chart-canvas');
  if (chartCanvas) {
    const ctx = chartCanvas.getContext('2d');
    let time = 0;

    function drawChart() {
      const rect = chartCanvas.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      chartCanvas.width = rect.width * dpr;
      chartCanvas.height = rect.height * dpr;
      ctx.scale(dpr, dpr);

      ctx.clearRect(0, 0, rect.width, rect.height);

      const w = rect.width;
      const h = rect.height;
      const cy = h / 2;

      // Draw Grid Lines
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
      ctx.lineWidth = 1;
      for (let x = 0; x < w; x += 30) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, h);
        ctx.stroke();
      }
      for (let y = 0; y < h; y += 25) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(w, y);
        ctx.stroke();
      }

      // Sine Wave 1 (Neon Cyan)
      ctx.beginPath();
      for (let x = 0; x < w; x++) {
        const angle = (x * 0.03) + time * 0.06;
        const y = cy + Math.sin(angle) * (h * 0.28) + Math.cos(angle * 1.6) * (h * 0.12);
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = '#00f0ff';
      ctx.lineWidth = 2;
      ctx.shadowColor = '#00f0ff';
      ctx.shadowBlur = 8;
      ctx.stroke();
      ctx.shadowBlur = 0;

      // Sine Wave 2 (Harmonic violet)
      ctx.beginPath();
      for (let x = 0; x < w; x++) {
        const angle = (x * 0.02) - time * 0.04;
        const y = cy + Math.sin(angle * 1.4) * (h * 0.18);
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = 'rgba(176, 38, 255, 0.6)';
      ctx.lineWidth = 1.5;
      ctx.stroke();

      time++;
      requestAnimationFrame(drawChart);
    }
    drawChart();
  }

  // 8. Interactive Configurator Live Price Calculator
  const cpuSelect = document.getElementById('cpu-select');
  const ramSelect = document.getElementById('ram-select');
  const totalPriceEl = document.getElementById('total-price');

  function updateConfigTotal() {
    const cpu = parseInt(cpuSelect.value, 10);
    const ram = parseInt(ramSelect.value, 10);
    const total = cpu + ram;
    totalPriceEl.textContent = `$${total.toLocaleString()}`;
    if (window.sfx) window.sfx.playClick();
    if (shaderEngine) shaderEngine.triggerPulse();
  }

  cpuSelect.addEventListener('change', updateConfigTotal);
  ramSelect.addEventListener('change', updateConfigTotal);

  // 9. Real-time FPS Calculation
  let lastFrameTime = performance.now();
  let frameCount = 0;
  const fpsDisplay = document.getElementById('fps-display');

  function calculateFps() {
    const now = performance.now();
    frameCount++;
    if (now - lastFrameTime >= 1000) {
      const fps = Math.round((frameCount * 1000) / (now - lastFrameTime));
      if (fpsDisplay) fpsDisplay.textContent = `${fps} FPS`;
      frameCount = 0;
      lastFrameTime = now;
    }
    requestAnimationFrame(calculateFps);
  }
  calculateFps();

  // 10. Smooth CTA scroll
  document.getElementById('explore-btn')?.addEventListener('click', () => {
    document.getElementById('matrix')?.scrollIntoView({ behavior: 'smooth' });
  });

  document.getElementById('scroll-specs-btn')?.addEventListener('click', () => {
    document.getElementById('specs')?.scrollIntoView({ behavior: 'smooth' });
  });
});
