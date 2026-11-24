// Aetheria - Celestial Interactive Canvas & Particle Gravity Engine

class CelestialCanvas {
  constructor(canvasId) {
    this.canvas = document.getElementById(canvasId);
    this.ctx = this.canvas.getContext('2d');
    this.particles = [];
    this.ripples = [];
    this.mouse = { x: -1000, y: -1000, isDown: false, radius: 160 };
    this.width = 0;
    this.height = 0;
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);

    // Modes & settings
    this.warpMode = false;
    this.gravityMode = true;
    this.constellations = true;
    this.particleCount = 110;
    this.time = 0;

    // Theme color palette (default: Nebula)
    this.colors = {
      bg1: '#070913',
      bg2: '#0d1329',
      nebula1: 'rgba(99, 102, 241, 0.12)',
      nebula2: 'rgba(168, 85, 247, 0.1)',
      nebula3: 'rgba(14, 165, 233, 0.08)',
      particle: 'rgba(255, 255, 255, 0.9)',
      line: 'rgba(147, 197, 253, 0.18)',
      accent: '#6366f1'
    };

    // Audio frequency buffer
    this.freqData = new Uint8Array(64);
    this.audioEnergy = 0;

    this.init();
  }

  init() {
    this.resize();
    window.addEventListener('resize', () => this.resize());

    // Mouse & Touch events
    window.addEventListener('mousemove', (e) => {
      this.mouse.x = e.clientX;
      this.mouse.y = e.clientY;
    });

    window.addEventListener('mouseleave', () => {
      this.mouse.x = -1000;
      this.mouse.y = -1000;
    });

    window.addEventListener('click', (e) => {
      // Don't trigger ripple if clicking interactive UI elements
      if (e.target.closest('button, input, a, .card, .dock-btn, .interactive-tag')) return;
      this.createRipple(e.clientX, e.clientY);
    });

    // Touch support
    window.addEventListener('touchmove', (e) => {
      if (e.touches.length > 0) {
        this.mouse.x = e.touches[0].clientX;
        this.mouse.y = e.touches[0].clientY;
      }
    }, { passive: true });

    window.addEventListener('touchend', () => {
      this.mouse.x = -1000;
      this.mouse.y = -1000;
    });

    this.spawnParticles();
    this.animate();
  }

  resize() {
    this.width = window.innerWidth;
    this.height = window.innerHeight;
    this.canvas.width = this.width * this.dpr;
    this.canvas.height = this.height * this.dpr;
    this.canvas.style.width = `${this.width}px`;
    this.canvas.style.height = `${this.height}px`;
    this.ctx.scale(this.dpr, this.dpr);

    if (this.particles.length === 0) {
      this.spawnParticles();
    }
  }

  setThemeColors(palette) {
    this.colors = { ...this.colors, ...palette };
  }

  spawnParticles() {
    this.particles = [];
    const count = Math.floor(Math.min(this.width * this.height / 8500, this.particleCount));

    for (let i = 0; i < count; i++) {
      this.particles.push({
        x: Math.random() * this.width,
        y: Math.random() * this.height,
        vx: (Math.random() - 0.5) * 0.45,
        vy: (Math.random() - 0.5) * 0.45,
        baseRadius: Math.random() * 1.8 + 0.6,
        radius: Math.random() * 1.8 + 0.6,
        alpha: Math.random() * 0.6 + 0.3,
        twinkleSpeed: Math.random() * 0.02 + 0.005,
        twinkleOffset: Math.random() * Math.PI * 2,
        hueOffset: Math.random() * 30 - 15,
        // For warp mode
        origVx: (Math.random() - 0.5) * 0.45,
        origVy: (Math.random() - 0.5) * 0.45,
        streakLength: 0
      });
    }
  }

  createRipple(x, y) {
    this.ripples.push({
      x,
      y,
      radius: 5,
      maxRadius: Math.min(this.width, this.height) * 0.45,
      alpha: 0.9,
      speed: 7
    });

    // Gentle push on particles near ripple
    this.particles.forEach(p => {
      const dx = p.x - x;
      const dy = p.y - y;
      const dist = Math.sqrt(dx * dx + dy * dy);
      if (dist < 200 && dist > 0) {
        const force = (200 - dist) / 200 * 5;
        p.vx += (dx / dist) * force;
        p.vy += (dy / dist) * force;
      }
    });
  }

  updateAudioEnergy() {
    if (window.soundEngine && window.soundEngine.isPlaying) {
      window.soundEngine.getFrequencyData(this.freqData);
      let sum = 0;
      for (let i = 0; i < 16; i++) {
        sum += this.freqData[i];
      }
      this.audioEnergy = (sum / 16) / 255; // 0.0 to 1.0
    } else {
      this.audioEnergy *= 0.92;
    }
  }

  drawNebulaBackground() {
    const cx = this.width / 2;
    const cy = this.height / 2;

    // Deep space base
    const bgGrad = this.ctx.createLinearGradient(0, 0, 0, this.height);
    bgGrad.addColorStop(0, this.colors.bg1);
    bgGrad.addColorStop(1, this.colors.bg2);
    this.ctx.fillStyle = bgGrad;
    this.ctx.fillRect(0, 0, this.width, this.height);

    // Drifting nebula clouds
    const t = this.time * 0.0003;
    const n1X = cx + Math.sin(t) * (this.width * 0.25);
    const n1Y = cy + Math.cos(t * 1.3) * (this.height * 0.2);
    const rad1 = Math.max(this.width, this.height) * (0.45 + this.audioEnergy * 0.12);

    const grad1 = this.ctx.createRadialGradient(n1X, n1Y, 10, n1X, n1Y, rad1);
    grad1.addColorStop(0, this.colors.nebula1);
    grad1.addColorStop(1, 'transparent');
    this.ctx.fillStyle = grad1;
    this.ctx.fillRect(0, 0, this.width, this.height);

    // Secondary nebula
    const n2X = cx + Math.cos(t * 0.8) * (this.width * 0.3);
    const n2Y = cy + Math.sin(t * 1.1) * (this.height * 0.25);
    const grad2 = this.ctx.createRadialGradient(n2X, n2Y, 10, n2X, n2Y, rad1 * 0.85);
    grad2.addColorStop(0, this.colors.nebula2);
    grad2.addColorStop(1, 'transparent');
    this.ctx.fillStyle = grad2;
    this.ctx.fillRect(0, 0, this.width, this.height);

    // Third subtle cyan/teal accent
    const grad3 = this.ctx.createRadialGradient(this.mouse.x, this.mouse.y, 0, this.mouse.x, this.mouse.y, 220);
    grad3.addColorStop(0, this.colors.nebula3);
    grad3.addColorStop(1, 'transparent');
    this.ctx.fillStyle = grad3;
    this.ctx.fillRect(0, 0, this.width, this.height);
  }

  animate() {
    this.time++;
    this.updateAudioEnergy();
    this.drawNebulaBackground();

    const cx = this.width / 2;
    const cy = this.height / 2;

    // Update & draw ripples
    for (let i = this.ripples.length - 1; i >= 0; i--) {
      const r = this.ripples[i];
      r.radius += r.speed;
      r.alpha *= 0.96;

      this.ctx.save();
      this.ctx.beginPath();
      this.ctx.arc(r.x, r.y, r.radius, 0, Math.PI * 2);
      this.ctx.strokeStyle = `rgba(167, 139, 250, ${r.alpha * 0.6})`;
      this.ctx.lineWidth = 2.5;
      this.ctx.stroke();
      this.ctx.restore();

      if (r.alpha < 0.02 || r.radius > r.maxRadius) {
        this.ripples.splice(i, 1);
      }
    }

    // Update & draw particles
    const particleLen = this.particles.length;

    for (let i = 0; i < particleLen; i++) {
      const p = this.particles[i];

      if (this.warpMode) {
        // Hyperspace warp: streak outward from center
        const dx = p.x - cx;
        const dy = p.y - cy;
        const dist = Math.sqrt(dx * dx + dy * dy) || 1;
        const speed = 12 + (dist / 80);

        const nx = dx / dist;
        const ny = dy / dist;

        const prevX = p.x;
        const prevY = p.y;

        p.x += nx * speed;
        p.y += ny * speed;

        this.ctx.beginPath();
        this.ctx.moveTo(prevX, prevY);
        this.ctx.lineTo(p.x, p.y);
        this.ctx.strokeStyle = `rgba(255, 255, 255, ${Math.min(1, dist / 250)})`;
        this.ctx.lineWidth = p.baseRadius * 1.5;
        this.ctx.stroke();

        // Respawn if out of screen
        if (p.x < 0 || p.x > this.width || p.y < 0 || p.y > this.height) {
          p.x = cx + (Math.random() - 0.5) * 80;
          p.y = cy + (Math.random() - 0.5) * 80;
        }
        continue;
      }

      // Normal mode physics
      // Mouse gravity/interaction
      if (this.gravityMode && this.mouse.x > 0) {
        const mdx = this.mouse.x - p.x;
        const mdy = this.mouse.y - p.y;
        const mdist = Math.sqrt(mdx * mdx + mdy * mdy);

        if (mdist < this.mouse.radius && mdist > 10) {
          const force = (1 - mdist / this.mouse.radius) * 0.08;
          p.vx += (mdx / mdist) * force;
          p.vy += (mdy / mdist) * force;
        }
      }

      // Damping
      p.vx *= 0.985;
      p.vy *= 0.985;

      p.x += p.vx;
      p.y += p.vy;

      // Wrap around edges
      if (p.x < -10) p.x = this.width + 10;
      if (p.x > this.width + 10) p.x = -10;
      if (p.y < -10) p.y = this.height + 10;
      if (p.y > this.height + 10) p.y = -10;

      // Audio reactive size & twinkle
      const twinkle = Math.sin(this.time * p.twinkleSpeed + p.twinkleOffset);
      const currentRadius = p.baseRadius * (1 + this.audioEnergy * 0.8) + twinkle * 0.4;
      const currentAlpha = Math.max(0.1, Math.min(1, p.alpha + twinkle * 0.2 + this.audioEnergy * 0.3));

      // Draw particle
      this.ctx.beginPath();
      this.ctx.arc(p.x, p.y, Math.max(0.4, currentRadius), 0, Math.PI * 2);
      this.ctx.fillStyle = `rgba(255, 255, 255, ${currentAlpha})`;
      this.ctx.shadowColor = this.colors.accent;
      this.ctx.shadowBlur = 6;
      this.ctx.fill();
      this.ctx.shadowBlur = 0;

      // Constellation lines between nearby particles
      if (this.constellations) {
        for (let j = i + 1; j < particleLen; j++) {
          const p2 = this.particles[j];
          const cdx = p.x - p2.x;
          const cdy = p.y - p2.y;
          const cdist = Math.sqrt(cdx * cdx + cdy * cdy);

          if (cdist < 100) {
            const lineAlpha = (1 - cdist / 100) * 0.22;
            this.ctx.beginPath();
            this.ctx.moveTo(p.x, p.y);
            this.ctx.lineTo(p2.x, p2.y);
            this.ctx.strokeStyle = this.colors.line.replace(/[\d.]+\)$/, `${lineAlpha})`);
            this.ctx.lineWidth = 0.85;
            this.ctx.stroke();
          }
        }

        // Constellation lines to mouse
        if (this.mouse.x > 0) {
          const mdx = p.x - this.mouse.x;
          const mdy = p.y - this.mouse.y;
          const mdist = Math.sqrt(mdx * mdx + mdy * mdy);
          if (mdist < 130) {
            const mAlpha = (1 - mdist / 130) * 0.4;
            this.ctx.beginPath();
            this.ctx.moveTo(p.x, p.y);
            this.ctx.lineTo(this.mouse.x, this.mouse.y);
            this.ctx.strokeStyle = `rgba(167, 139, 250, ${mAlpha})`;
            this.ctx.lineWidth = 1;
            this.ctx.stroke();
          }
        }
      }
    }

    requestAnimationFrame(() => this.animate());
  }

  toggleWarp() {
    this.warpMode = !this.warpMode;
    return this.warpMode;
  }

  toggleConstellations() {
    this.constellations = !this.constellations;
    return this.constellations;
  }

  toggleGravity() {
    this.gravityMode = !this.gravityMode;
    return this.gravityMode;
  }
}

// Spectrum Visualizer for the audio card
class SpectrumVisualizer {
  constructor(canvasId) {
    this.canvas = document.getElementById(canvasId);
    if (!this.canvas) return;
    this.ctx = this.canvas.getContext('2d');
    this.buffer = new Uint8Array(32);
    this.dpr = window.devicePixelRatio || 1;
    this.resize();
    window.addEventListener('resize', () => this.resize());
    this.draw();
  }

  resize() {
    if (!this.canvas) return;
    const rect = this.canvas.getBoundingClientRect();
    this.width = rect.width;
    this.height = rect.height;
    this.canvas.width = this.width * this.dpr;
    this.canvas.height = this.height * this.dpr;
    this.ctx.scale(this.dpr, this.dpr);
  }

  draw() {
    if (!this.ctx) return;
    this.ctx.clearRect(0, 0, this.width, this.height);

    if (window.soundEngine && window.soundEngine.isPlaying) {
      window.soundEngine.getFrequencyData(this.buffer);
    } else {
      // Idle wave
      for (let i = 0; i < this.buffer.length; i++) {
        this.buffer[i] = Math.sin(Date.now() * 0.003 + i * 0.25) * 8 + 12;
      }
    }

    const bars = 24;
    const gap = 3;
    const barWidth = (this.width - (bars - 1) * gap) / bars;

    for (let i = 0; i < bars; i++) {
      const val = this.buffer[i % this.buffer.length];
      const barHeight = Math.max(3, (val / 255) * this.height * 0.95);
      const x = i * (barWidth + gap);
      const y = this.height - barHeight;

      const grad = this.ctx.createLinearGradient(0, this.height, 0, 0);
      grad.addColorStop(0, 'rgba(99, 102, 241, 0.4)');
      grad.addColorStop(1, 'rgba(192, 132, 252, 0.95)');

      this.ctx.fillStyle = grad;
      this.ctx.beginPath();
      this.ctx.roundRect(x, y, barWidth, barHeight, 2);
      this.ctx.fill();
    }

    requestAnimationFrame(() => this.draw());
  }
}

window.CelestialCanvas = CelestialCanvas;
window.SpectrumVisualizer = SpectrumVisualizer;
