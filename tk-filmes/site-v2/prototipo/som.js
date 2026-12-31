// Som do site da TK (protótipo, 11/12/2026): tudo sintetizado no navegador (Web Audio), sem arquivo nenhum.
// Regra da casa: efeitos FORTES e GRAVES, refinados; nada agudo e fininho.
// O navegador só libera áudio depois de um gesto (toque, clique, tecla): som.ligar() no primeiro gesto.
export class Som {
  constructor() { this.ctx = null; this.ligado = false; }
  ligar() {
    if (this.ctx) { this.ctx.resume(); this.ligado = true; return; }
    const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
    const ctx = this.ctx = new C();
    this.ligado = true;
    // cadeia final: compressor suave + limitador, pra ficar encorpado sem estourar
    this.saida = ctx.createDynamicsCompressor();
    Object.assign(this.saida, {}); this.saida.threshold.value = -14; this.saida.ratio.value = 3.5; this.saida.attack.value = 0.004; this.saida.release.value = 0.25;
    this.mestre = ctx.createGain(); this.mestre.gain.value = 0.9;
    this.saida.connect(this.mestre).connect(ctx.destination);
    // reverb curto (sala escura): resposta ao impulso sintetizada
    this.reverb = ctx.createConvolver(); this.reverb.buffer = this._impulso(2.6, 2.4);
    this.rev = ctx.createGain(); this.rev.gain.value = 0.32; this.reverb.connect(this.rev).connect(this.saida);
    this._ruido = this._bufRuido(2);
    this._ambiente(); this._agua();
  }
  // enquanto um vídeo com som está aberto, o som do site quase some
  abaixar(sim) { if (!this.ctx) return; this.mestre.gain.setTargetAtTime(sim ? 0.08 : (this.ligado ? 0.9 : 0), this.ctx.currentTime, 0.2); }
  silenciar(s) { if (!this.ctx) return; this.mestre.gain.setTargetAtTime(s ? 0 : 0.9, this.ctx.currentTime, 0.15); this.ligado = !s; }
  get t() { return this.ctx.currentTime; }
  _bufRuido(seg) { const b = this.ctx.createBuffer(1, this.ctx.sampleRate * seg, this.ctx.sampleRate), d = b.getChannelData(0); let ult = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; ult = (ult + 0.02 * w) / 1.02; d[i] = w * 0.6 + ult * 3; } return b; }
  _impulso(seg, dec) { const ctx = this.ctx, n = ctx.sampleRate * seg, b = ctx.createBuffer(2, n, ctx.sampleRate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, dec); } return b; }
  _env(g, t, a, pico, d) { g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(pico, t + a); g.gain.exponentialRampToValueAtTime(0.0001, t + a + d); }
  _paraSaida(no, rev = 0.3) { no.connect(this.saida); if (rev) { const r = this.ctx.createGain(); r.gain.value = rev; no.connect(r).connect(this.reverb); } }
  _ruidoFonte() { const s = this.ctx.createBufferSource(); s.buffer = this._ruido; s.loop = true; return s; }

  // grave que cai: o "boom" refinado (corpo + golpe)
  boom(forca = 1, quando = 0) {
    if (!this.ligado) return; const ctx = this.ctx, t = this.t + quando;
    const o = ctx.createOscillator(); o.type = 'sine'; o.frequency.setValueAtTime(95, t); o.frequency.exponentialRampToValueAtTime(34, t + 0.9);
    const g = ctx.createGain(); this._env(g, t, 0.006, 0.9 * forca, 1.4); o.connect(g); this._paraSaida(g, 0.25); o.start(t); o.stop(t + 1.6);
    const n = this._ruidoFonte(), lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 220;
    const gn = ctx.createGain(); this._env(gn, t, 0.002, 0.7 * forca, 0.12); n.connect(lp).connect(gn); this._paraSaida(gn, 0.1); n.start(t); n.stop(t + 0.3);
  }
  // clique refinado: golpe surdo + corpo curto, sem agudo fino
  clique() {
    if (!this.ligado) return; const ctx = this.ctx, t = this.t;
    const o = ctx.createOscillator(); o.type = 'triangle'; o.frequency.setValueAtTime(420, t); o.frequency.exponentialRampToValueAtTime(140, t + 0.06);
    const g = ctx.createGain(); this._env(g, t, 0.002, 0.45, 0.09); o.connect(g); this._paraSaida(g, 0.15); o.start(t); o.stop(t + 0.15);
    const n = this._ruidoFonte(), bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 1200; bp.Q.value = 1.2;
    const gn = ctx.createGain(); this._env(gn, t, 0.001, 0.35, 0.025); n.connect(bp).connect(gn); this._paraSaida(gn, 0.1); n.start(t); n.stop(t + 0.06);
    this.boom(0.35);
  }
  // sopro grave (whoosh), com o filtro descendo
  sopro(dur = 0.7, forca = 1, de = 900, ate = 160) {
    if (!this.ligado) return; const ctx = this.ctx, t = this.t;
    const n = this._ruidoFonte(), bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.Q.value = 0.9;
    bp.frequency.setValueAtTime(de, t); bp.frequency.exponentialRampToValueAtTime(ate, t + dur);
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.8 * forca, t + dur * 0.45); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    n.connect(bp).connect(g); this._paraSaida(g, 0.35); n.start(t); n.stop(t + dur + 0.1);
  }
  // abrir o vídeo: inspiração (sopro subindo) + impacto grave + brilho quente
  abrir() {
    if (!this.ligado) return; const ctx = this.ctx, t = this.t;
    const n = this._ruidoFonte(), bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.Q.value = 1.1;
    bp.frequency.setValueAtTime(180, t); bp.frequency.exponentialRampToValueAtTime(1400, t + 0.45);
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.6, t + 0.42); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.5);
    n.connect(bp).connect(g); this._paraSaida(g, 0.3); n.start(t); n.stop(t + 0.6);
    this.boom(1, 0.45);
    [220, 330, 440].forEach((f, i) => { const o = ctx.createOscillator(); o.type = 'sine'; o.frequency.value = f; const go = ctx.createGain(); this._env(go, t + 0.46 + i * 0.03, 0.01, 0.07, 1.6); o.connect(go); this._paraSaida(go, 0.6); o.start(t + 0.45); o.stop(t + 2.4); });
  }
  // portal (entrar na logo): sopro longo subindo + impacto grave
  portal() { if (!this.ligado) return; this.sopro(1.1, 1, 200, 2200); this.boom(1.2, 0.9); }
  // giro do celular: atrito metálico grave, proporcional à velocidade (chamar a cada quadro)
  giro(vel) {
    if (!this.ligado) return; const ctx = this.ctx;
    if (!this._giro) {
      const n = this._ruidoFonte(), bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.Q.value = 2.2; bp.frequency.value = 380;
      const g = ctx.createGain(); g.gain.value = 0; n.connect(bp).connect(g); this._paraSaida(g, 0.25); n.start();
      this._giro = { g, bp };
    }
    const v = Math.min(1, Math.abs(vel) * 6);
    this._giro.g.gain.setTargetAtTime(v * 0.5, this.t, 0.05);
    this._giro.bp.frequency.setTargetAtTime(260 + v * 520, this.t, 0.08);
  }
  // entrada na câmera: sobe com a aproximação (0–1) e explode grave na saída
  travessia(p) {
    if (!this.ligado) return; const ctx = this.ctx;
    if (!this._trav) {
      const n = this._ruidoFonte(), bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.Q.value = 1.4;
      const o = ctx.createOscillator(); o.type = 'sawtooth'; o.frequency.value = 55; const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 200;
      const g = ctx.createGain(); g.gain.value = 0; n.connect(bp).connect(g); o.connect(lp).connect(g); this._paraSaida(g, 0.45); n.start(); o.start();
      this._trav = { g, bp, o, lp, ultimo: 0 };
    }
    const T = this._trav;
    T.g.gain.setTargetAtTime(p > 0.02 && p < 0.99 ? 0.12 + p * 0.55 : 0, this.t, 0.08);
    T.bp.frequency.setTargetAtTime(200 + p * 1600, this.t, 0.1);
    T.o.frequency.setTargetAtTime(45 + p * 40, this.t, 0.1); T.lp.frequency.setTargetAtTime(160 + p * 700, this.t, 0.1);
    if (p > 0.97 && T.ultimo <= 0.97) this.boom(1.2);
    T.ultimo = p;
  }
  // fundo da sala: zumbido grave quente, quase imperceptível
  _ambiente() {
    const ctx = this.ctx, g = ctx.createGain(); g.gain.value = 0.05;
    [55, 82.5, 110.3].forEach((f) => { const o = ctx.createOscillator(); o.type = 'sine'; o.frequency.value = f; const lfo = ctx.createOscillator(), lg = ctx.createGain(); lfo.frequency.value = 0.07 + Math.random() * 0.05; lg.gain.value = 0.6; lfo.connect(lg).connect(o.detune); o.connect(g); o.start(); lfo.start(); });
    this._paraSaida(g, 0.6); this._amb = g;
  }
  ambiente(nivel) { if (this._amb) this._amb.gain.setTargetAtTime(0.05 * nivel, this.t, 0.4); }
  // água: o corredor tem lâmina d'água. Leito contínuo (marulho) + passos que espirram conforme a velocidade de caminhada.
  _agua() {
    const ctx = this.ctx;
    const n = this._ruidoFonte(), lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 700; lp.Q.value = 0.7;
    const g = ctx.createGain(); g.gain.value = 0;
    const lfo = ctx.createOscillator(), lg = ctx.createGain(); lfo.frequency.value = 0.23; lg.gain.value = 260; lfo.connect(lg).connect(lp.frequency); lfo.start();
    n.connect(lp).connect(g); this._paraSaida(g, 0.4); n.start();
    this._ag = { g, lp, proxPasso: 0 };
  }
  agua(nivel, vel) {
    if (!this.ligado || !this._ag) return; const A = this._ag, t = this.t;
    A.g.gain.setTargetAtTime(nivel * (0.05 + Math.min(1, vel) * 0.22), t, 0.2);
    if (nivel > 0.5 && vel > 0.08 && t > A.proxPasso) { this._passo(Math.min(1, vel)); A.proxPasso = t + 0.55 - Math.min(0.25, vel * 0.25); }
  }
  _passo(f) { // espirro suave: ruído com filtro passa-baixa varrendo + bolhas graves
    const ctx = this.ctx, t = this.t;
    const n = this._ruidoFonte(), lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.Q.value = 3;
    lp.frequency.setValueAtTime(1600, t); lp.frequency.exponentialRampToValueAtTime(220, t + 0.35);
    const g = ctx.createGain(); this._env(g, t, 0.02, 0.35 * f, 0.4); n.connect(lp).connect(g); this._paraSaida(g, 0.5); n.start(t); n.stop(t + 0.5);
    for (let k = 0; k < 3; k++) { const o = ctx.createOscillator(), go = ctx.createGain(), tt = t + 0.05 + Math.random() * 0.2; o.type = 'sine'; o.frequency.setValueAtTime(180 + Math.random() * 160, tt); o.frequency.exponentialRampToValueAtTime(420 + Math.random() * 200, tt + 0.05); this._env(go, tt, 0.004, 0.06 * f, 0.06); o.connect(go); this._paraSaida(go, 0.5); o.start(tt); o.stop(tt + 0.1); }
  }
}
