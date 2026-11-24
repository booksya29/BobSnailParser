// Aetheria - Pure Web Audio API Generative Sound Engine
// 100% synthesized - zero external audio assets required

class SoundEngine {
  constructor() {
    this.ctx = null;
    this.masterGain = null;
    this.analyser = null;
    this.isPlaying = false;
    this.channels = {};
    this.presets = {
      focus: { pad: 0.65, binaural: 0.5, rain: 0.25, wind: 0.15, crackle: 0.1 },
      rain: { pad: 0.2, binaural: 0.0, rain: 0.85, wind: 0.4, crackle: 0.2 },
      astral: { pad: 0.8, binaural: 0.7, rain: 0.1, wind: 0.3, crackle: 0.05 },
      solar: { pad: 0.4, binaural: 0.2, rain: 0.0, wind: 0.75, crackle: 0.4 },
      mute: { pad: 0, binaural: 0, rain: 0, wind: 0, crackle: 0 }
    };
  }

  init() {
    if (this.ctx) return;
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    this.ctx = new AudioContext();

    // Master chain
    this.masterGain = this.ctx.createGain();
    this.masterGain.gain.setValueAtTime(0.7, this.ctx.currentTime);

    this.analyser = this.ctx.createAnalyser();
    this.analyser.fftSize = 128;
    this.analyser.smoothingTimeConstant = 0.85;

    this.masterGain.connect(this.analyser);
    this.analyser.connect(this.ctx.destination);

    // Build generators
    this.createPadChannel();
    this.createBinauralChannel();
    this.createRainChannel();
    this.createWindChannel();
    this.createCrackleChannel();
  }

  // --- 1. Cosmic Pad (Harmonic Drone Synth) ---
  createPadChannel() {
    const gainNode = this.ctx.createGain();
    gainNode.gain.setValueAtTime(0.5, this.ctx.currentTime);

    // Warm Low-pass Filter
    const filter = this.ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(320, this.ctx.currentTime);
    filter.Q.setValueAtTime(3.0, this.ctx.currentTime);

    // LFO for filter breath
    const lfo = this.ctx.createOscillator();
    lfo.frequency.setValueAtTime(0.12, this.ctx.currentTime);
    const lfoGain = this.ctx.createGain();
    lfoGain.gain.setValueAtTime(140, this.ctx.currentTime);
    lfo.connect(lfoGain);
    lfoGain.connect(filter.frequency);
    lfo.start();

    // Detuned chord oscillators (A2, E3, A3, C#4, E4 -> A Maj 7 / 9 ethereal chord)
    const freqs = [110.0, 164.81, 220.0, 277.18, 329.63, 440.0];
    const oscs = [];

    freqs.forEach((f, i) => {
      const osc = this.ctx.createOscillator();
      osc.type = i % 2 === 0 ? 'sine' : 'triangle';
      osc.frequency.setValueAtTime(f, this.ctx.currentTime);
      // subtle detune for celestial shimmer
      osc.detune.setValueAtTime((Math.random() - 0.5) * 14, this.ctx.currentTime);

      const oscGain = this.ctx.createGain();
      oscGain.gain.setValueAtTime(0.12 / freqs.length, this.ctx.currentTime);

      osc.connect(oscGain);
      oscGain.connect(filter);
      osc.start();
      oscs.push(osc);
    });

    filter.connect(gainNode);
    gainNode.connect(this.masterGain);

    this.channels.pad = { gain: gainNode, filter, active: true, value: 0.5 };
  }

  // --- 2. Binaural Beats (Alpha 10Hz Focus wave at 432Hz) ---
  createBinauralChannel() {
    const gainNode = this.ctx.createGain();
    gainNode.gain.setValueAtTime(0.3, this.ctx.currentTime);

    const baseFreq = 216; // 432Hz harmonic base
    const beatFreq = 10;  // 10 Hz Alpha state (deep flow & relaxed alertness)

    // Left Ear
    const merger = this.ctx.createChannelMerger(2);
    const oscLeft = this.ctx.createOscillator();
    oscLeft.type = 'sine';
    oscLeft.frequency.setValueAtTime(baseFreq, this.ctx.currentTime);

    // Right Ear
    const oscRight = this.ctx.createOscillator();
    oscRight.type = 'sine';
    oscRight.frequency.setValueAtTime(baseFreq + beatFreq, this.ctx.currentTime);

    const leftGain = this.ctx.createGain();
    leftGain.gain.setValueAtTime(0.15, this.ctx.currentTime);
    const rightGain = this.ctx.createGain();
    rightGain.gain.setValueAtTime(0.15, this.ctx.currentTime);

    oscLeft.connect(leftGain);
    oscRight.connect(rightGain);

    leftGain.connect(merger, 0, 0);   // channel 0 = left
    rightGain.connect(merger, 0, 1);  // channel 1 = right

    merger.connect(gainNode);
    gainNode.connect(this.masterGain);

    oscLeft.start();
    oscRight.start();

    this.channels.binaural = { gain: gainNode, active: true, value: 0.3 };
  }

  // --- 3. Cosmic Rain (Filtered Pink/Brown Noise) ---
  createRainChannel() {
    const gainNode = this.ctx.createGain();
    gainNode.gain.setValueAtTime(0.2, this.ctx.currentTime);

    const bufferSize = 2 * this.ctx.sampleRate;
    const noiseBuffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
    const output = noiseBuffer.getChannelData(0);

    let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
    for (let i = 0; i < bufferSize; i++) {
      const white = Math.random() * 2 - 1;
      b0 = 0.99886 * b0 + white * 0.0555179;
      b1 = 0.99332 * b1 + white * 0.0750759;
      b2 = 0.96900 * b2 + white * 0.1538520;
      b3 = 0.86650 * b3 + white * 0.3104856;
      b4 = 0.55000 * b4 + white * 0.5329522;
      b5 = -0.7616 * b5 - white * 0.0168980;
      output[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362) * 0.06;
      b6 = white * 0.115926;
    }

    const whiteNoise = this.ctx.createBufferSource();
    whiteNoise.buffer = noiseBuffer;
    whiteNoise.loop = true;

    // Filter to make it sound like gentle rain
    const lowpass = this.ctx.createBiquadFilter();
    lowpass.type = 'lowpass';
    lowpass.frequency.setValueAtTime(950, this.ctx.currentTime);

    const highpass = this.ctx.createBiquadFilter();
    highpass.type = 'highpass';
    highpass.frequency.setValueAtTime(150, this.ctx.currentTime);

    whiteNoise.connect(highpass);
    highpass.connect(lowpass);
    lowpass.connect(gainNode);
    gainNode.connect(this.masterGain);

    whiteNoise.start();

    this.channels.rain = { gain: gainNode, active: true, value: 0.2 };
  }

  // --- 4. Solar Wind (Sweeping resonant atmosphere) ---
  createWindChannel() {
    const gainNode = this.ctx.createGain();
    gainNode.gain.setValueAtTime(0.15, this.ctx.currentTime);

    const bufferSize = 2 * this.ctx.sampleRate;
    const noiseBuffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
    const output = noiseBuffer.getChannelData(0);
    let lastOut = 0.0;
    for (let i = 0; i < bufferSize; i++) {
      const white = Math.random() * 2 - 1;
      output[i] = (lastOut + 0.02 * white) / 1.02;
      lastOut = output[i];
      output[i] *= 2.8;
    }

    const windNoise = this.ctx.createBufferSource();
    windNoise.buffer = noiseBuffer;
    windNoise.loop = true;

    const bandpass = this.ctx.createBiquadFilter();
    bandpass.type = 'bandpass';
    bandpass.frequency.setValueAtTime(380, this.ctx.currentTime);
    bandpass.Q.setValueAtTime(4.0, this.ctx.currentTime);

    // Modulation LFO for swirling wind
    const lfo = this.ctx.createOscillator();
    lfo.frequency.setValueAtTime(0.08, this.ctx.currentTime);
    const lfoGain = this.ctx.createGain();
    lfoGain.gain.setValueAtTime(200, this.ctx.currentTime);
    lfo.connect(lfoGain);
    lfoGain.connect(bandpass.frequency);
    lfo.start();

    windNoise.connect(bandpass);
    bandpass.connect(gainNode);
    gainNode.connect(this.masterGain);

    windNoise.start();

    this.channels.wind = { gain: gainNode, active: true, value: 0.15 };
  }

  // --- 5. Starlight Crackle / Embers ---
  createCrackleChannel() {
    const gainNode = this.ctx.createGain();
    gainNode.gain.setValueAtTime(0.1, this.ctx.currentTime);

    // Procedural crackle with ScriptProcessor / AudioWorklet fallback or periodic clicks
    const bufferSize = this.ctx.sampleRate;
    const crackleBuffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
    const data = crackleBuffer.getChannelData(0);

    for (let i = 0; i < bufferSize; i++) {
      if (Math.random() < 0.0018) {
        data[i] = (Math.random() * 2 - 1) * 0.7;
      } else {
        data[i] = 0;
      }
    }

    const crackleSource = this.ctx.createBufferSource();
    crackleSource.buffer = crackleBuffer;
    crackleSource.loop = true;

    const filter = this.ctx.createBiquadFilter();
    filter.type = 'highpass';
    filter.frequency.setValueAtTime(1200, this.ctx.currentTime);

    crackleSource.connect(filter);
    filter.connect(gainNode);
    gainNode.connect(this.masterGain);

    crackleSource.start();

    this.channels.crackle = { gain: gainNode, active: true, value: 0.1 };
  }

  // --- Chime / Bell for Timer Alerts ---
  playChime(type = 'bell') {
    if (!this.ctx) this.init();
    if (this.ctx.state === 'suspended') this.ctx.resume();

    const now = this.ctx.currentTime;
    const notes = type === 'bell' ? [528, 660, 792, 1056] : [440, 554, 659];

    notes.forEach((freq, idx) => {
      const osc = this.ctx.createOscillator();
      const gain = this.ctx.createGain();

      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now + idx * 0.06);

      gain.gain.setValueAtTime(0, now);
      gain.gain.linearRampToValueAtTime(0.18, now + idx * 0.06 + 0.03);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + idx * 0.06 + 3.2);

      osc.connect(gain);
      gain.connect(this.masterGain || this.ctx.destination);

      osc.start(now + idx * 0.06);
      osc.stop(now + idx * 0.06 + 3.3);
    });
  }

  // Control APIs
  async start() {
    this.init();
    if (this.ctx.state === 'suspended') {
      await this.ctx.resume();
    }
    this.isPlaying = true;
    this.masterGain.gain.cancelScheduledValues(this.ctx.currentTime);
    this.masterGain.gain.setValueAtTime(0.01, this.ctx.currentTime);
    this.masterGain.gain.exponentialRampToValueAtTime(0.7, this.ctx.currentTime + 1.2);
  }

  stop() {
    if (!this.ctx || !this.isPlaying) return;
    this.masterGain.gain.cancelScheduledValues(this.ctx.currentTime);
    this.masterGain.gain.exponentialRampToValueAtTime(0.0001, this.ctx.currentTime + 0.8);
    setTimeout(() => {
      if (this.ctx && !this.isPlaying) {
        this.ctx.suspend();
      }
    }, 850);
    this.isPlaying = false;
  }

  toggle() {
    if (this.isPlaying) {
      this.stop();
      return false;
    } else {
      this.start();
      return true;
    }
  }

  setChannelVolume(channelName, val) {
    if (!this.channels[channelName] || !this.ctx) return;
    this.channels[channelName].value = val;
    if (this.channels[channelName].active) {
      const g = this.channels[channelName].gain.gain;
      g.cancelScheduledValues(this.ctx.currentTime);
      g.linearRampToValueAtTime(Math.max(0.0001, val), this.ctx.currentTime + 0.08);
    }
  }

  toggleChannelMute(channelName) {
    if (!this.channels[channelName] || !this.ctx) return false;
    const ch = this.channels[channelName];
    ch.active = !ch.active;
    const target = ch.active ? ch.value : 0.0001;
    ch.gain.gain.cancelScheduledValues(this.ctx.currentTime);
    ch.gain.linearRampToValueAtTime(target, this.ctx.currentTime + 0.1);
    return ch.active;
  }

  setMasterVolume(val) {
    if (!this.masterGain || !this.ctx) return;
    this.masterGain.gain.cancelScheduledValues(this.ctx.currentTime);
    this.masterGain.gain.linearRampToValueAtTime(Math.max(0.0001, val), this.ctx.currentTime + 0.05);
  }

  applyPreset(presetName) {
    const preset = this.presets[presetName];
    if (!preset) return;
    Object.keys(preset).forEach(key => {
      this.setChannelVolume(key, preset[key]);
    });
  }

  getFrequencyData(array) {
    if (this.analyser && this.isPlaying) {
      this.analyser.getByteFrequencyData(array);
    } else {
      array.fill(0);
    }
  }
}

window.soundEngine = new SoundEngine();
