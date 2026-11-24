// KINETIC // WebGL 3D Raymarching & Quantum Shader Engine

class QuantumShaderEngine {
  constructor(canvasId) {
    this.canvas = document.getElementById(canvasId);
    this.gl = this.canvas.getContext('webgl', { antialias: true, powerPreference: 'high-performance' }) ||
              this.canvas.getContext('experimental-webgl');

    if (!this.gl) {
      console.warn('WebGL not supported, falling back to 2D');
      return;
    }

    this.program = null;
    this.uniforms = {};

    // Orbit & Interactive State
    this.rotX = 0.2;
    this.rotY = 0.5;
    this.targetRotX = 0.2;
    this.targetRotY = 0.5;
    this.isDragging = false;
    this.lastMouseX = 0;
    this.lastMouseY = 0;

    this.currentShape = 0;    // 0: Quantum Core, 1: Torus Knot, 2: Cyber Crystal, 3: Hypercube
    this.currentPalette = 0;  // 0: Cyber Cyan, 1: Neon Violet, 2: Emerald, 3: Solar Gold
    this.pulse = 0.0;
    this.speed = 1.0;
    this.startTime = performance.now();

    this.init();
  }

  init() {
    const gl = this.gl;

    // Vertex Shader (Fullscreen Quad)
    const vsSource = `
      attribute vec2 a_position;
      varying vec2 v_uv;
      void main() {
        v_uv = a_position * 0.5 + 0.5;
        gl_Position = vec4(a_position, 0.0, 1.0);
      }
    `;

    // Fragment Shader (Raymarched 3D Signed Distance Fields with Volumetric Glow)
    const fsSource = `
      precision highp float;
      varying vec2 v_uv;

      uniform vec2 u_resolution;
      uniform vec2 u_mouse;
      uniform float u_time;
      uniform int u_shape;
      uniform int u_palette;
      uniform float u_pulse;

      // Matrix rotation
      mat2 rot(float a) {
        float s = sin(a), c = cos(a);
        return mat2(c, -s, s, c);
      }

      // Smooth Min
      float smin(float a, float b, float k) {
        float h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0);
        return mix(b, a, h) - k * h * (1.0 - h);
      }

      // SDF: Sphere
      float sdSphere(vec3 p, float r) {
        return length(p) - r;
      }

      // SDF: Torus
      float sdTorus(vec3 p, vec2 t) {
        vec2 q = vec2(length(p.xz) - t.x, p.y);
        return length(q) - t.y;
      }

      // SDF: Box
      float sdBox(vec3 p, vec3 b) {
        vec3 q = abs(p) - b;
        return length(max(q, 0.0)) + min(max(q.x, max(q.y, q.z)), 0.0);
      }

      // SDF: Octahedron (Crystal)
      float sdOctahedron(vec3 p, float s) {
        p = abs(p);
        return (p.x + p.y + p.z - s) * 0.57735027;
      }

      // Scene Distance Estimation
      float map(vec3 p) {
        // Rotate in 3D
        p.yz *= rot(u_mouse.y * 1.5);
        p.xz *= rot(u_mouse.x * 2.5 + u_time * 0.25);

        float d = 100.0;

        if (u_shape == 0) {
          // Quantum Core (Gyroid Energy Singularity)
          float s = sdSphere(p, 1.15 + sin(u_time * 2.0) * 0.05);
          float gyroid = dot(sin(p * 3.0 + u_time * 0.8), cos(p.zxy * 3.0 + u_time * 0.6)) * 0.2;
          d = smin(s, gyroid, 0.2) + u_pulse * 0.15 * sin(length(p) * 12.0 - u_time * 8.0);
        } else if (u_shape == 1) {
          // Torus Vortex
          vec3 pT = p;
          pT.xy *= rot(p.z * 0.8 + u_time);
          float t1 = sdTorus(pT, vec2(1.1, 0.35));
          float t2 = sdTorus(p.zyx, vec2(0.8, 0.18));
          d = smin(t1, t2, 0.25);
        } else if (u_shape == 2) {
          // Cyber Crystal (Faceted Octahedron)
          float oct = sdOctahedron(p, 1.5);
          float hollow = abs(oct) - 0.08;
          float core = sdSphere(p, 0.5 + sin(u_time * 3.0) * 0.08);
          d = min(hollow, core);
        } else {
          // Hypercube
          vec3 pB = p;
          pB.xy *= rot(u_time * 0.3);
          pB.yz *= rot(u_time * 0.4);
          float b1 = sdBox(pB, vec3(0.9));
          float b2 = sdBox(pB, vec3(0.75));
          d = max(b1, -b2);
          d = min(d, sdSphere(p, 0.45));
        }

        return d;
      }

      // Calculate Normal
      vec3 calcNormal(vec3 p) {
        vec2 e = vec2(0.001, 0.0);
        return normalize(vec3(
          map(p + e.xyy) - map(p - e.xyy),
          map(p + e.yxy) - map(p - e.yxy),
          map(p + e.yyx) - map(p - e.yyx)
        ));
      }

      // Color Palette Function
      vec3 getPaletteColor(float t, vec3 base) {
        if (u_palette == 0) {
          // Cyber Cyan / Electric Indigo
          return mix(vec3(0.05, 0.85, 1.0), vec3(0.55, 0.2, 1.0), t);
        } else if (u_palette == 1) {
          // Neon Violet / Hot Magenta
          return mix(vec3(0.95, 0.15, 0.65), vec3(0.4, 0.1, 0.95), t);
        } else if (u_palette == 2) {
          // Emerald Matrix / Mint
          return mix(vec3(0.1, 0.95, 0.6), vec3(0.02, 0.4, 0.3), t);
        } else {
          // Solar Gold / Molten Amber
          return mix(vec3(1.0, 0.75, 0.15), vec3(0.95, 0.25, 0.05), t);
        }
      }

      void main() {
        vec2 uv = (gl_FragCoord.xy * 2.0 - u_resolution) / min(u_resolution.x, u_resolution.y);

        // Ray Setup
        vec3 ro = vec3(0.0, 0.0, -3.2);
        vec3 rd = normalize(vec3(uv, 1.4));

        float t = 0.0;
        float glow = 0.0;
        float d = 0.0;

        // Raymarching
        for (int i = 0; i < 64; i++) {
          vec3 p = ro + rd * t;
          d = map(p);

          // Volumetric energy aura accumulation
          glow += 0.015 / (0.05 + abs(d));

          if (d < 0.002 || t > 10.0) break;
          t += d * 0.75;
        }

        vec3 col = vec3(0.02, 0.02, 0.04); // Deep pitch space

        if (t < 10.0) {
          vec3 p = ro + rd * t;
          vec3 n = calcNormal(p);
          vec3 lightDir = normalize(vec3(1.0, 2.0, -2.0));

          // Diffuse + Specular
          float diff = max(dot(n, lightDir), 0.0);
          float fresnel = pow(1.0 + dot(rd, n), 3.0);
          float spec = pow(max(dot(reflect(lightDir, n), rd), 0.0), 32.0);

          vec3 baseColor = getPaletteColor(fresnel * 0.8 + 0.2, vec3(0.5));
          col = baseColor * (diff * 0.8 + 0.3) + spec * 0.8 + fresnel * baseColor * 1.5;
        }

        // Add volumetric glow
        vec3 glowCol = getPaletteColor(sin(u_time * 0.5) * 0.5 + 0.5, vec3(1.0));
        col += glowCol * glow * 0.22;

        // Subtle chromatic vignette
        float vig = 1.0 - smoothstep(0.5, 1.8, length(uv));
        col *= vig;

        gl_FragColor = vec4(col, 1.0);
      }
    `;

    // Compile & Link
    const vs = this.compileShader(gl.VERTEX_SHADER, vsSource);
    const fs = this.compileShader(gl.FRAGMENT_SHADER, fsSource);
    this.program = gl.createProgram();
    gl.attachShader(this.program, vs);
    gl.attachShader(this.program, fs);
    gl.linkProgram(this.program);

    if (!gl.getProgramParameter(this.program, gl.LINK_STATUS)) {
      console.error('Program link error:', gl.getProgramInfoLog(this.program));
      return;
    }

    gl.useProgram(this.program);

    // Quad Buffer
    const positionBuffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, positionBuffer);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([
      -1, -1,
       1, -1,
      -1,  1,
      -1,  1,
       1, -1,
       1,  1
    ]), gl.STATIC_DRAW);

    const aPos = gl.getAttribLocation(this.program, 'a_position');
    gl.enableVertexAttribArray(aPos);
    gl.vertexAttribPointer(aPos, 2, gl.FLOAT, false, 0, 0);

    // Uniform Locations
    this.uniforms = {
      resolution: gl.getUniformLocation(this.program, 'u_resolution'),
      mouse: gl.getUniformLocation(this.program, 'u_mouse'),
      time: gl.getUniformLocation(this.program, 'u_time'),
      shape: gl.getUniformLocation(this.program, 'u_shape'),
      palette: gl.getUniformLocation(this.program, 'u_palette'),
      pulse: gl.getUniformLocation(this.program, 'u_pulse')
    };

    this.setupEvents();
    this.resize();
    this.render();
  }

  compileShader(type, source) {
    const gl = this.gl;
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      console.error('Shader compile error:', gl.getShaderInfoLog(shader));
      gl.deleteShader(shader);
      return null;
    }
    return shader;
  }

  setupEvents() {
    window.addEventListener('resize', () => this.resize());

    // Orbital drag controls on canvas
    window.addEventListener('mousedown', (e) => {
      if (e.target.closest('button, input, a, .control-pill, .bento-card, nav')) return;
      this.isDragging = true;
      this.lastMouseX = e.clientX;
      this.lastMouseY = e.clientY;
    });

    window.addEventListener('mousemove', (e) => {
      if (this.isDragging) {
        const dx = e.clientX - this.lastMouseX;
        const dy = e.clientY - this.lastMouseY;
        this.targetRotX += dx * 0.006;
        this.targetRotY += dy * 0.006;
        this.lastMouseX = e.clientX;
        this.lastMouseY = e.clientY;
      } else {
        // Subtle mouse tracking
        const nx = (e.clientX / window.innerWidth - 0.5) * 0.5;
        const ny = (e.clientY / window.innerHeight - 0.5) * 0.5;
        this.targetRotX = nx;
        this.targetRotY = ny;
      }
    });

    window.addEventListener('mouseup', () => {
      this.isDragging = false;
    });

    // Shockwave ripple pulse on click
    window.addEventListener('click', (e) => {
      if (e.target.closest('button, input, a, .control-pill')) return;
      this.triggerPulse();
    });
  }

  triggerPulse() {
    this.pulse = 1.0;
  }

  setShape(index) {
    this.currentShape = index;
    this.triggerPulse();
  }

  setPalette(index) {
    this.currentPalette = index;
    this.triggerPulse();
  }

  resize() {
    if (!this.canvas) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    const w = window.innerWidth;
    const h = window.innerHeight;
    this.canvas.width = w * dpr;
    this.canvas.height = h * dpr;
    this.gl.viewport(0, 0, this.canvas.width, this.canvas.height);
  }

  render() {
    const gl = this.gl;
    if (!gl || !this.program) return;

    // Smooth inertia interpolation
    this.rotX += (this.targetRotX - this.rotX) * 0.08;
    this.rotY += (this.targetRotY - this.rotY) * 0.08;

    // Pulse decay
    this.pulse *= 0.94;

    const elapsed = (performance.now() - this.startTime) * 0.001 * this.speed;

    gl.uniform2f(this.uniforms.resolution, this.canvas.width, this.canvas.height);
    gl.uniform2f(this.uniforms.mouse, this.rotX, this.rotY);
    gl.uniform1f(this.uniforms.time, elapsed);
    gl.uniform1i(this.uniforms.shape, this.currentShape);
    gl.uniform1i(this.uniforms.palette, this.currentPalette);
    gl.uniform1f(this.uniforms.pulse, this.pulse);

    gl.drawArrays(gl.TRIANGLES, 0, 6);

    requestAnimationFrame(() => this.render());
  }
}

window.QuantumShaderEngine = QuantumShaderEngine;
