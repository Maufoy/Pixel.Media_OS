// Gera os efeitos sonoros do motion da Pixel Media em public/sfx/*.wav (48 kHz, mono).
// São sons sintetizados para marcar o ritmo: dá para trocar cada arquivo por um da Epidemic Sound
// com o mesmo nome, sem mexer no código. Os .wav não vão para o Git (regra producao/**/*.wav):
// este script roda sozinho antes do render (npm run render:pixel) e do studio (npm run studio).
import fs from "node:fs";
import path from "node:path";

const SR = 48000;
const OUT = path.join(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1")), "..", "public", "sfx");
fs.mkdirSync(OUT, { recursive: true });

// gerador pseudoaleatório fixo: o som sai igual em toda máquina
let seed = 12345;
const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296) * 2 - 1;

const buf = (sec) => new Float32Array(Math.round(sec * SR));
const env = (i, n, a, r) => { const t = i / SR, d = n / SR; return Math.min(1, t / a) * Math.min(1, Math.max(0, (d - t) / r)); };
// filtro passa-baixa de um polo com corte que muda no tempo
const lowpass = (x, cutAt) => { let y = 0; return x.map((v, i) => { const fc = cutAt(i / SR); const a = 1 - Math.exp((-2 * Math.PI * fc) / SR); y += a * (v - y); return y; }); };
const highpass = (x, fc) => { const lp = lowpass(x, () => fc); return x.map((v, i) => v - lp[i]); };
const norm = (x, peak = 0.89) => { let m = 0; for (const v of x) m = Math.max(m, Math.abs(v)); return m ? x.map((v) => (v / m) * peak) : x; };
const mix = (...xs) => { const n = Math.max(...xs.map((x) => x.length)); const o = new Float32Array(n); for (const x of xs) x.forEach((v, i) => (o[i] += v)); return o; };
const tone = (sec, f0, f1, decay, type = "sin") => {
  const x = buf(sec); let ph = 0;
  for (let i = 0; i < x.length; i++) {
    const t = i / SR, f = f1 + (f0 - f1) * Math.exp(-t * 18);
    ph += (2 * Math.PI * f) / SR;
    const s = type === "tri" ? (2 / Math.PI) * Math.asin(Math.sin(ph)) : Math.sin(ph);
    x[i] = s * Math.exp(-t * decay) * Math.min(1, t / 0.002);
  }
  return x;
};
const noise = (sec) => buf(sec).map(() => rnd());

function wav(name, x) {
  x = norm(x);
  const n = x.length, b = Buffer.alloc(44 + n * 2);
  b.write("RIFF", 0); b.writeUInt32LE(36 + n * 2, 4); b.write("WAVE", 8); b.write("fmt ", 12);
  b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(SR, 24);
  b.writeUInt32LE(SR * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write("data", 36); b.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, x[i])) * 32767), 44 + i * 2);
  fs.writeFileSync(path.join(OUT, `${name}.wav`), b);
}

// whoosh: ruído com o corte subindo e descendo (passagem de ar)
const whoosh = (sec, lo, hi, peakAt = 0.55) => {
  const x = noise(sec);
  const y = lowpass(x, (t) => lo + (hi - lo) * Math.sin(Math.min(1, t / sec) * Math.PI) ** 2);
  return highpass(y, 120).map((v, i) => v * Math.sin(Math.min(1, i / x.length) * Math.PI) ** (1.2 + peakAt));
};
wav("whoosh", whoosh(0.42, 300, 5200));
wav("whoosh-grande", mix(whoosh(0.75, 200, 4200), tone(0.75, 110, 45, 4).map((v) => v * 0.5)));
wav("swish", whoosh(0.22, 800, 9000));

// pop: tom que cai rápido + estalo
wav("pop", mix(tone(0.14, 900, 260, 30), noise(0.01).map((v, i) => v * 0.3 * (1 - i / 480))));
wav("pop-grave", tone(0.22, 420, 120, 18));

// tick e tap: cliques curtos
wav("tick", highpass(noise(0.03), 3000).map((v, i) => v * Math.exp(-i / 140)));
wav("tap", mix(tone(0.06, 1400, 1100, 70), highpass(noise(0.01), 2500).map((v, i) => v * 0.4 * Math.exp(-i / 60))));

// tecla de teclado (três variações)
for (let k = 0; k < 3; k++) {
  const c = highpass(noise(0.05), 1500 + k * 700).map((v, i) => v * Math.exp(-i / (180 + k * 40)));
  wav(`tecla-${k + 1}`, mix(c, tone(0.04, 260 + k * 40, 180, 90).map((v) => v * 0.4)));
}

// clique de mouse: dois estalos
const clk = highpass(noise(0.02), 2000).map((v, i) => v * Math.exp(-i / 80));
const mouse = buf(0.12); clk.forEach((v, i) => { mouse[i] += v; mouse[i + Math.round(0.07 * SR)] += v * 0.6; });
wav("clique", mouse);

// erro: tom serrilhado caindo, com degraus (bitcrush)
wav("erro", (() => { const x = tone(0.4, 520, 140, 5, "tri"); return x.map((v, i) => Math.round(v * 6) / 6 * env(i, x.length, 0.005, 0.12)); })());

// brilho: notas agudas subindo, com tremolo
wav("brilho", (() => { const x = buf(0.9); const fs_ = [1568, 2093, 2637, 3136]; fs_.forEach((f, j) => { for (let i = 0; i < x.length; i++) { const t = i / SR - j * 0.08; if (t < 0) continue; x[i] += Math.sin(2 * Math.PI * f * t) * Math.exp(-t * 5) * (0.6 + 0.4 * Math.sin(2 * Math.PI * 14 * t)); } }); return x; })());

// catraca: cliques acelerando e freando (o rolo de números)
wav("catraca", (() => { const x = buf(0.7); let t = 0, dt = 0.018; while (t < 0.65) { const s = Math.round(t * SR); clk.forEach((v, i) => { if (s + i < x.length) x[s + i] += v * (1 - t); }); t += dt; dt *= 1.12; } return x; })());

// contador de dinheiro: ticks rápidos
wav("contador", (() => { const x = buf(0.55); for (let t = 0; t < 0.52; t += 0.03) { const s = Math.round(t * SR); clk.forEach((v, i) => { if (s + i < x.length) x[s + i] += v * 0.8; }); } return x; })());

// caixa registradora / sino
wav("sino", mix(tone(1.2, 1568, 1568, 4), tone(1.2, 2093, 2093, 5).map((v) => v * 0.6), tone(1.2, 3136, 3136, 7).map((v) => v * 0.3)));

// risco de caneta
wav("risco", (() => { const x = noise(0.3); const y = lowpass(highpass(x, 1800), () => 6000); return y.map((v, i) => v * env(i, x.length, 0.02, 0.08) * (0.7 + 0.3 * Math.sin(i / 300))); })());

// subida (riser)
wav("subida", (() => { const x = noise(0.9); const y = lowpass(x, (t) => 300 + 7000 * (t / 0.9) ** 2); return highpass(y, 150).map((v, i) => v * (i / x.length) ** 1.6); })());

// impacto: grave caindo + ruído
wav("impacto", mix(tone(1.0, 140, 40, 3.5).map((v) => v * 1.0), lowpass(noise(0.5), (t) => 2500 * Math.exp(-t * 8)).map((v, i) => v * 0.8 * Math.exp(-i / 5000))));

// notificação: duas notas
wav("notificacao", (() => { const a = tone(0.5, 1319, 1319, 7), b = tone(0.5, 1760, 1760, 6); const x = buf(0.6); a.forEach((v, i) => (x[i] += v)); b.forEach((v, i) => { const j = i + Math.round(0.1 * SR); if (j < x.length) x[j] += v; }); return x; })());

// enviar: swish curto subindo
wav("enviar", whoosh(0.25, 1500, 11000, 0.2));

console.log("SFX gerados em", OUT);
