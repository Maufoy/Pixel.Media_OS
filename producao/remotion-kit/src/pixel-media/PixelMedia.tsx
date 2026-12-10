import { loadFont } from "@remotion/google-fonts/DMSans";
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";

// PIXEL MEDIA · produtora de vídeos em motion (Pixel Motion: 5 vídeos sem gravar, prontos em 3 dias úteis).
// Identidade: marca/guia-da-marca.md. Tinta #0A0909, Papel #F8F7F6, Ouro #C4962A; DM Sans; o símbolo é um
// pixel dourado de cantos 18%. Logo: public/marca/logo-negativo.svg (cópia de marca/logo/).
// Estrutura, ritmo e movimento seguem a referência 085 (o número como fio condutor). Aqui o fio é o vídeo:
// o celular que trava na gravação → o vídeo pronto → 5 vídeos em 3 dias → para quem → preço → WhatsApp.
// Contraste: em cima do ouro (pílulas, botões, fundos) o texto e os ícones são Tinta, nunca branco.
// Tempos em segundos de "cena" (t = 0 no começo); a versão final passa por mapa-v2.json (PixelMediaV2).

const { fontFamily: F } = loadFont("normal", { weights: ["500", "700", "800"], subsets: ["latin", "latin-ext"] });

export const PM_FPS = 30;
const LEAD = 0.25;
export const PM_FRAMES = Math.round(34.5 * PM_FPS);

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const SOFT = Easing.out(Easing.back(0.7));
const INOUT = Easing.bezier(0.65, 0, 0.35, 1);
const k = (t: number, a: number, d = 0.45) => interpolate(t, [a, a + d], [0, 1], { ...cl, easing: OUT });
const pop = (t: number, a: number, d = 0.45) => interpolate(t, [a, a + d], [0, 1], { ...cl, easing: SOFT });
const lin = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], cl);
const io = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], { ...cl, easing: INOUT });
const f2 = (x: number) => x.toFixed(2);

const BG = "#0F0B08"; // Tinta quente
const INK = "#0A0909";
const PAPER = "#F8F7F6";
const GOLD = "#C4962A";
const GOLDL = "#E4C98C";
const GOLDD = "#A07820";
const LINE = "#E6E5E3";
const GRAY = "#8C8984";
const WHITE = PAPER;
const GOLD_RGB = "196,150,42";
const PILL = `linear-gradient(90deg, #D9AE48 0%, #B4872A 100%)`;

// Trocas de cena (tempo de cena)
const T2 = 3.45, T3 = 7.98, T4 = 13.3, T5 = 18.2, T6 = 22.02, T7 = 25.0, T8 = 29.05;

// ───────── texto pela máscara: cada palavra nasce de baixo de uma linha invisível e fica parada ─────────
type W = { w: string; at: number; hl?: boolean };
const Title: React.FC<{ t: number; lines: W[][]; size: number; top: number; color?: string; out?: number; pill?: string; pillText?: string; gap?: number }> = ({ t, lines, size, top, color = WHITE, out, pill = PILL, pillText = INK, gap = 0.1 }) => {
  const first = lines[0][0].at;
  if (t < first - 0.05) return null;
  const o = out === undefined ? 0 : lin(t, out, out + 0.14);
  if (o >= 1) return null;
  return (
    <div style={{ position: "absolute", left: 100, right: 100, top, display: "flex", flexDirection: "column", alignItems: "center", gap: size * gap, opacity: 1 - o, filter: o > 0 ? `blur(${f2(o * 10)}px)` : undefined }}>
      {lines.map((ln, i) => (
        <div key={i} style={{ display: "flex", gap: size * 0.26, justifyContent: "center" }}>
          {ln.map(({ w, at, hl }, j) => {
            const e = k(t, at, 0.5);
            return (
              <div key={j} style={{ overflow: "hidden", padding: `0 ${size * 0.04}px ${size * 0.06}px`, ...(hl ? { transform: `scale(${(0.92 + 0.08 * pop(t, at, 0.5)).toFixed(4)})` } : {}) }}>
                <div style={{ fontFamily: F, fontWeight: 800, fontSize: size, lineHeight: 1.12, letterSpacing: "-0.035em", whiteSpace: "nowrap", color: hl ? pillText : color, transform: `translateY(${f2((1 - e) * 115)}%)`, ...(hl ? { background: pill, padding: `${size * 0.02}px ${size * 0.24}px ${size * 0.08}px`, borderRadius: size * 0.26 } : {}) }}>
                  {w}
                </div>
              </div>
            );
          })}
        </div>
      ))}
    </div>
  );
};

// Câmera: impulso na entrada da cena + aproximação reta e lenta (sem balanço)
const Cam: React.FC<{ t: number; a: number; b: number; s0?: number; s1?: number; kick?: number; ox?: number; oy?: number; dy?: number; children: React.ReactNode }> = ({ t, a, b, s0 = 1, s1 = 1.05, kick = 0.08, ox = 50, oy = 50, dy = 0, children }) => {
  const p = lin(t, a, b + 0.5);
  const imp = (1 - k(t, a, 0.7)) * kick * 1.6; // impulso mais forte: versão dinâmica
  return <AbsoluteFill style={{ transformOrigin: `${ox}% ${oy}%`, transform: `scale(${(s0 + (s1 - s0) * p + imp).toFixed(4)})` }}><AbsoluteFill style={{ transform: `translateY(${dy}px)` }}>{children}</AbsoluteFill></AbsoluteFill>;
};
const Glow: React.FC<{ y?: number; a?: number; c?: string }> = ({ y = 50, a = 0.22, c = GOLD_RGB }) => (
  <AbsoluteFill style={{ background: `radial-gradient(circle at 50% ${y}%, rgba(${c},${a}) 0%, rgba(${c},0) 58%)` }} />
);

// ───────── ícones (traço) ─────────
type Ico = React.FC<{ s: number; c: string; w?: number }>;
const sv = (s: number, c: string, w: number, ch: React.ReactNode) => (
  <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round">{ch}</svg>
);
const IcoStore: Ico = ({ s, c, w = 1.7 }) => sv(s, c, w, <><path d="M3.5 9.5L5 4h14l1.5 5.5" /><path d="M3.5 9.5a2.8 2.8 0 005.67 0 2.8 2.8 0 005.66 0 2.8 2.8 0 005.67 0" /><path d="M5 12v8h14v-8M10 20v-4.5h4V20" /></>);
const IcoClinic: Ico = ({ s, c, w = 1.7 }) => sv(s, c, w, <><rect x="3.5" y="3.5" width="17" height="17" rx="4" /><path d="M12 8v8M8 12h8" /></>);
const IcoFood: Ico = ({ s, c, w = 1.7 }) => sv(s, c, w, <><path d="M7 3.5v17M4.5 3.5v5a2.5 2.5 0 005 0v-5" /><path d="M17 20.5v-17c-2.2 1-3.5 3.6-3.5 7 0 2 1.2 3 3.5 3" /></>);
const IcoHome: Ico = ({ s, c, w = 1.7 }) => sv(s, c, w, <><path d="M3.5 11L12 4l8.5 7" /><path d="M5.5 9.5v11h13v-11M10 20.5v-5.5h4v5.5" /></>);
const IcoSchool: Ico = ({ s, c, w = 1.7 }) => sv(s, c, w, <><path d="M2.5 9.5L12 5l9.5 4.5L12 14z" /><path d="M6.5 11.5v4.5c1.5 1.5 3.5 2.2 5.5 2.2s4-.7 5.5-2.2v-4.5M21.5 9.5v5" /></>);
const IcoPost: Ico = ({ s, c, w = 1.7 }) => sv(s, c, w, <><rect x="3.5" y="3.5" width="17" height="17" rx="4" /><path d="M12 8.5v7M8.5 12h7" /></>);
const IcoMega: Ico = ({ s, c, w = 1.7 }) => sv(s, c, w, <><path d="M4 10v4h3l7 4.5v-13L7 10z" /><path d="M17.5 9.5a3.5 3.5 0 010 5M7 14l1.2 5h2.3l-1-5" /></>);
const IcoEye: Ico = ({ s, c, w = 1.7 }) => sv(s, c, w, <><path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z" /><circle cx="12" cy="12" r="3" /></>);
const IcoChat: Ico = ({ s, c, w = 1.7 }) => sv(s, c, w, <><path d="M12 3.5a8.5 8.5 0 00-7.4 12.7L3.5 20.5l4.4-1.1A8.5 8.5 0 1012 3.5z" /><path d="M8.5 12h.1M12 12h.1M15.5 12h.1" /></>);
const IcoPlay: Ico = ({ s, c, w = 1.7 }) => sv(s, c, w, <path d="M9 7.5v9l7.5-4.5z" />);

// O símbolo: um pixel dourado de cantos 18%. c abre o pixel em leque; f faz o brilho passar por ele.
const Logo: React.FC<{ w: number; c?: number; f?: number }> = ({ w, c = 1, f = 1 }) => {
  const s = w * 0.6;
  return (
    <div style={{ position: "relative", width: s, height: s, borderRadius: s * 0.18, overflow: "hidden", background: `linear-gradient(145deg, #D9AE48 0%, ${GOLD} 55%, ${GOLDD} 100%)`, WebkitMaskImage: `conic-gradient(from 0deg at 50% 50%, #000 ${f2(c * 360)}deg, transparent ${f2(c * 360 + 0.5)}deg)` }}>
      <div style={{ position: "absolute", top: 0, bottom: 0, width: s * 0.35, left: `${f2(-40 + 160 * f)}%`, background: "linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,240,200,0.55) 50%, rgba(255,255,255,0) 100%)", transform: "skewX(-18deg)" }} />
    </div>
  );
};
// O nome: o logo "Pixel Media." (versão negativo) subindo pela máscara
const LOGO_RATIO = 73.7 / 537.5;
const Wordmark: React.FC<{ width: number; t: number; at: number }> = ({ width, t, at }) => {
  const e = k(t, at, 0.55);
  return (
    <div style={{ overflow: "hidden", padding: `${width * 0.02}px ${width * 0.02}px` }}>
      <Img src={staticFile("marca/logo-negativo.svg")} style={{ display: "block", width, height: width * LOGO_RATIO, transform: `translateY(${f2((1 - e) * 130)}%)` }} />
    </div>
  );
};

// ───────── cena 1 · o problema: o vídeo começa a ser gravado e trava ─────────
const DIGITS = ["0", "0", ":", "0", "2"];
const TILES = Array.from({ length: 12 });
const S1: React.FC<{ t: number }> = ({ t }) => {
  const phoneIn = k(t, -0.25, 0.8);
  const typeAt = (i: number) => 0.35 + i * 0.2;
  const forget = k(t, 2.42, 0.6);
  const q = pop(t, 2.55, 0.5);
  return (
    <AbsoluteFill style={{ background: BG }}>
      <Glow y={62} a={0.18} />
      <Cam t={t} a={-0.25} b={T2} s0={1} s1={1.05} kick={0.14} oy={60}>
        <Title t={t} size={96} top={250} out={2.05} lines={[[{ w: "Você", at: 0 }, { w: "quer", at: 0.24 }], [{ w: "postar", at: 0.54 }, { w: "vídeo...", at: 0.8 }]]} />
        <Title t={t} size={96} top={250} lines={[[{ w: "mas", at: 2.2 }, { w: "travou", at: 2.42 }], [{ w: "na câmera.", at: 2.84, hl: true }]]} />
        <div style={{ position: "absolute", left: 300, top: 600, width: 480, height: 880, borderRadius: 72, border: "6px solid rgba(248,247,246,0.88)", background: "rgba(248,247,246,0.03)", transform: `translateY(${f2((1 - phoneIn) * 520)}px)`, opacity: phoneIn }}>
          <div style={{ position: "absolute", left: 180, top: 22, width: 108, height: 22, borderRadius: 11, background: "rgba(248,247,246,0.88)" }} />
          {/* cronômetro da gravação: conta e trava */}
          <div style={{ position: "absolute", left: 0, right: 0, top: 92, height: 120, display: "flex", justifyContent: "center", alignItems: "center", gap: 6 }}>
            <div style={{ width: 26, height: 26, borderRadius: 5, background: GOLD, marginRight: 14, opacity: k(t, 0.3, 0.3) * (1 - forget) * (Math.floor(t * 3) % 2 === 0 ? 1 : 0.35) }} />
            {DIGITS.map((d, i) => {
              const e = pop(t, typeAt(i), 0.25);
              if (t < typeAt(i)) return null;
              const dx = (i - 2) * 40 * forget;
              return (
                <div key={i} style={{ fontFamily: F, fontWeight: 700, fontSize: 70, color: WHITE, fontVariantNumeric: "tabular-nums", transform: `translate(${f2(dx)}px, ${f2(forget * (60 + i * 25))}px) scale(${f2(0.6 + 0.4 * e)})`, opacity: e * (1 - forget), filter: forget > 0 ? `blur(${f2(forget * 14)}px)` : undefined }}>
                  {d}
                </div>
              );
            })}
          </div>
          {t > 2.5 ? (
            <div style={{ position: "absolute", left: 0, right: 0, top: 70, display: "flex", justifyContent: "center" }}>
              <div style={{ width: 150, height: 150, borderRadius: 75, background: PILL, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: F, fontWeight: 800, fontSize: 104, color: INK, transform: `scale(${f2(q)})` }}>?</div>
            </div>
          ) : null}
          {/* feed vazio: cada clique acende um quadrado, que apaga quando trava */}
          <div style={{ position: "absolute", left: 60, top: 250, width: 360, display: "grid", gridTemplateColumns: "repeat(3, 1fr)", rowGap: 22, justifyItems: "center" }}>
            {TILES.map((_, i) => {
              const on = i < 4 && t >= typeAt(i);
              const e = k(t, -0.1 + i * 0.03, 0.4);
              return (
                <div key={i} style={{ width: 96, height: 96, borderRadius: 18, border: `3px ${on ? "solid" : "dashed"} rgba(248,247,246,${on ? 0 : 0.28})`, background: on ? `rgba(${GOLD_RGB},${f2(1 - 0.8 * forget)})` : "transparent", display: "flex", alignItems: "center", justifyContent: "center", opacity: e * (1 - 0.45 * forget), transform: `scale(${f2(0.7 + 0.3 * e)})` }}>
                  <IcoPlay s={46} c={on ? INK : "rgba(248,247,246,0.35)"} w={2} />
                </div>
              );
            })}
          </div>
          {/* botão de gravar */}
          <div style={{ position: "absolute", left: 186, top: 742, width: 108, height: 108, borderRadius: 54, background: GOLD, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${f2(k(t, 0.1, 0.5))})` }}>
            <div style={{ width: 44, height: 44, borderRadius: 22 - 12 * forget, background: INK }} />
          </div>
        </div>
      </Cam>
    </AbsoluteFill>
  );
};

// ───────── cena 2 · a solução: a marca e o vídeo pronto (ilha de edição no lugar do mascote) ─────────
const VideoCard: React.FC<{ t: number }> = ({ t }) => {
  const p = lin(t, 5.1, 8.0);
  const bounce = Math.abs(Math.sin(t * 4.2));
  return (
    <div style={{ width: 580, height: 580, background: "#1A1410", position: "relative" }}>
      {/* prévia do vídeo */}
      <div style={{ position: "absolute", left: 34, top: 34, width: 512, height: 340, borderRadius: 24, background: `radial-gradient(circle at 50% 40%, #3A2C1C 0%, ${INK} 75%)`, overflow: "hidden" }}>
        <div style={{ position: "absolute", left: 228, top: 70 + 60 * (1 - bounce), width: 56, height: 56, borderRadius: 10, background: GOLD }} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 200, display: "flex", justifyContent: "center" }}>
          <div style={{ fontFamily: F, fontWeight: 800, fontSize: 52, color: WHITE, letterSpacing: "-0.03em", transform: `translateY(${f2((1 - k(t, 5.5, 0.5)) * 40)}px)`, opacity: k(t, 5.5, 0.5) }}>Sua marca aqui</div>
        </div>
        <div style={{ position: "absolute", left: 24, top: 22, fontFamily: F, fontWeight: 700, fontSize: 32, color: GOLDL }}>● prévia</div>
      </div>
      {/* linha do tempo */}
      <div style={{ position: "absolute", left: 34, top: 410, width: 512, height: 130 }}>
        {[[0, 150, GOLD], [160, 140, "#6B6B6B"], [310, 202, GOLDL]].map(([x, w, c], i) => (
          <div key={i} style={{ position: "absolute", left: x as number, top: 20 + (i % 2) * 52, width: w as number, height: 40, borderRadius: 10, background: c as string, opacity: 0.9 }} />
        ))}
        <div style={{ position: "absolute", left: 8 + 496 * p, top: 0, width: 4, height: 130, background: WHITE, borderRadius: 2 }} />
        <div style={{ position: "absolute", left: 8 + 496 * p - 10, top: -8, width: 24, height: 16, borderRadius: 4, background: WHITE }} />
      </div>
    </div>
  );
};
const S2: React.FC<{ t: number }> = ({ t }) => {
  const up = io(t, 4.75, 5.2); // a marca sobe para dar lugar ao vídeo
  const card = k(t, 5.12, 0.7);
  const logoW = 400 - 210 * up;
  const logoTop = 560 - 380 * up;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, #3A2C1C 0%, #1C150F 45%, ${BG} 100%)` }}>
      <Cam t={t} a={T2} b={T3} s0={1.04} s1={1} kick={0.06} dy={150}>
        <div style={{ position: "absolute", left: 0, right: 0, top: logoTop, display: "flex", flexDirection: "column", alignItems: "center", gap: 40 - 26 * up }}>
          <div style={{ transform: `scale(${f2(0.85 + 0.15 * k(t, 3.6, 0.6))})` }}>
            <Logo w={logoW} c={io(t, 3.6, 4.2)} f={k(t, 4.25, 0.7)} />
          </div>
          <div style={{ transform: `scale(${f2(1 - 0.45 * up)})`, transformOrigin: "50% 0%" }}>
            <Wordmark width={600} t={t} at={4.3} />
          </div>
        </div>
        {t > 5.1 ? (
          <div style={{ position: "absolute", left: 250, top: 470, width: 580, height: 580, borderRadius: 56, overflow: "hidden", boxShadow: "0 40px 90px rgba(0,0,0,0.5)", border: `3px solid rgba(${GOLD_RGB},0.35)`, transform: `translateY(${f2((1 - card) * 260)}px) scale(${f2(0.8 + 0.2 * card)})`, opacity: card }}>
            <VideoCard t={t} />
          </div>
        ) : null}
        <Title t={t} size={84} top={1110} lines={[[{ w: "Vídeo", at: 5.88 }, { w: "pronto", at: 5.98 }], [{ w: "sem você gravar", at: 6.7, hl: true }]]} pill={WHITE} pillText={INK} />
      </Cam>
    </AbsoluteFill>
  );
};

// ───────── cena 3 · os números: 5 vídeos, 3 dias, sem câmera ─────────
const Reel: React.FC<{ t: number; seq: { at: number; d: number }[]; i: number }> = ({ t, seq, i }) => {
  // rolo de um dígito: gira passando pelos números até assentar no alvo
  let pos = 0;
  for (const s of seq) {
    const e = k(t, s.at + i * 0.07, 0.55);
    if (t >= s.at + i * 0.07) pos = s.d + 10 * (1 - e) * (1 + i * 0.3);
  }
  const H = 220;
  return (
    <div style={{ width: 168, height: H, borderRadius: 30, background: `rgba(${GOLD_RGB},0.14)`, border: `3px solid rgba(${GOLD_RGB},0.45)`, overflow: "hidden", position: "relative" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, transform: `translateY(${f2(-((pos % 10) + 10) * H)}px)` }}>
        {Array.from({ length: 30 }).map((_, n) => (
          <div key={n} style={{ height: H, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: F, fontWeight: 800, fontSize: 170, color: WHITE, lineHeight: 1, fontVariantNumeric: "tabular-nums" }}>{n % 10}</div>
        ))}
      </div>
    </div>
  );
};
const S3: React.FC<{ t: number }> = ({ t }) => {
  const tilesOut = io(t, 10.95, 11.2);
  const note = k(t, 11.1, 0.55);
  const strike = io(t, 12.75, 13.15);
  const capA = k(t, 8.75, 0.5) * (1 - lin(t, 9.45, 9.58));
  const capB = k(t, 9.95, 0.5);
  return (
    <AbsoluteFill style={{ background: BG }}>
      <Glow y={52} a={0.2} />
      <Cam t={t} a={T3} b={T4} s0={1} s1={1.05} kick={0.07} oy={55} dy={130}>
        <Title t={t} size={104} top={470} out={9.42} lines={[[{ w: "São", at: 8.38 }], [{ w: "5 vídeos", at: 8.72, hl: true }]]} />
        <Title t={t} size={104} top={470} out={10.9} lines={[[{ w: "Prontos", at: 9.6 }, { w: "em", at: 9.8 }], [{ w: "3 dias úteis", at: 10.02, hl: true }]]} />
        <Title t={t} size={96} top={470} lines={[[{ w: "Ninguém", at: 11.98 }, { w: "precisa", at: 12.3 }], [{ w: "gravar", at: 12.82, hl: true }]]} />
        <Title t={t} size={104} top={530} out={11.9} lines={[[{ w: "Sem", at: 11.04 }, { w: "câmera", at: 11.2 }]]} />
        {tilesOut < 1 ? (
          <div style={{ position: "absolute", left: 0, right: 0, top: 820, display: "flex", flexDirection: "column", alignItems: "center", gap: 34, opacity: 1 - tilesOut, transform: `scale(${f2(1 - 0.12 * tilesOut)})`, filter: tilesOut > 0 ? `blur(${f2(tilesOut * 12)}px)` : undefined }}>
            <div style={{ display: "flex", gap: 22, transform: `scale(${f2(0.7 + 0.3 * k(t, 8.3, 0.5))})`, opacity: k(t, 8.3, 0.3) }}>
              {[0, 1].map((i) => (
                <Reel key={i} t={t} i={i} seq={[{ at: 8.38, d: i === 0 ? 0 : 5 }, { at: 9.6, d: i === 0 ? 0 : 3 }]} />
              ))}
            </div>
            <div style={{ position: "relative", height: 80, width: 880 }}>
              <div style={{ position: "absolute", inset: 0, display: "flex", justifyContent: "center", alignItems: "center", fontFamily: F, fontWeight: 700, fontSize: 56, color: GOLDL, opacity: capA }}>com a sua logo e cores</div>
              <div style={{ position: "absolute", inset: 0, display: "flex", justifyContent: "center", alignItems: "center", fontFamily: F, fontWeight: 700, fontSize: 56, color: GOLDL, opacity: capB }}>prontos pra postar</div>
            </div>
          </div>
        ) : null}
        {t > 11.05 ? (
          <div style={{ position: "absolute", left: 220, top: 800, width: 640, height: 440, borderRadius: 36, background: PAPER, boxShadow: "0 40px 90px rgba(0,0,0,0.4)", transform: `translateY(${f2((1 - note) * 300)}px)`, opacity: note, overflow: "hidden" }}>
            {[0, 1, 2, 3].map((r) => (
              <div key={r} style={{ position: "absolute", left: 60, right: 60, top: 150 + r * 72, height: 3, background: LINE }} />
            ))}
            <div style={{ position: "absolute", left: 60, top: 60, fontFamily: F, fontWeight: 700, fontSize: 40, color: GRAY }}>pra gravar:</div>
            <div style={{ position: "absolute", left: 60, top: 160, fontFamily: F, fontWeight: 500, fontSize: 52, color: "#333333", fontStyle: "italic" }}>câmera, luz, microfone</div>
            <div style={{ position: "absolute", left: 60, top: 248, fontFamily: F, fontWeight: 500, fontSize: 52, color: "#333333", fontStyle: "italic", opacity: 0.55 }}>decorar o texto...</div>
            <svg width={640} height={440} style={{ position: "absolute", inset: 0 }}>
              <path d="M70 90 L570 360" stroke={GOLD} strokeWidth={22} strokeLinecap="round" pathLength={1} strokeDasharray={`${strike} 1`} fill="none" />
              <path d="M570 90 L70 360" stroke={GOLD} strokeWidth={22} strokeLinecap="round" pathLength={1} strokeDasharray={`${io(t, 12.95, 13.25)} 1`} fill="none" />
            </svg>
          </div>
        ) : null}
      </Cam>
    </AbsoluteFill>
  );
};

// ───────── cena 4 · para quem: um ícone grande por palavra, a fileira vai se completando ─────────
const WHO: { w: string; at: number; I: Ico }[] = [
  { w: "lojas", at: 14.42, I: IcoStore },
  { w: "clínicas", at: 15.16, I: IcoClinic },
  { w: "restaurantes", at: 16.18, I: IcoFood },
  { w: "imobiliárias", at: 17.02, I: IcoHome },
  { w: "escolas", at: 17.76, I: IcoSchool },
];
const S4: React.FC<{ t: number }> = ({ t }) => {
  return (
    <AbsoluteFill style={{ background: PAPER }}>
      <Glow y={45} a={0.14} />
      <Cam t={t} a={T4} b={T5} s0={1.05} s1={1} kick={0.05} dy={60}>
        <Title t={t} size={84} top={470} color={INK} lines={[[{ w: "Feito", at: 13.62 }, { w: "pra", at: 14.1 }]]} />
        {WHO.map(({ w, at, I }, i) => {
          const next = WHO[i + 1]?.at ?? 99;
          if (t < at - 0.02 || t > next) return null;
          const e = pop(t, at, 0.45);
          const o = lin(t, next - 0.12, next);
          return (
            <React.Fragment key={w}>
              <div style={{ position: "absolute", left: 390, top: 620, width: 300, height: 300, borderRadius: 150, background: PILL, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${f2(0.6 + 0.4 * e)})`, opacity: Math.min(1, e * 2) * (1 - o), boxShadow: `0 30px 70px rgba(${GOLD_RGB},0.35)` }}>
                <div style={{ transform: `translateY(${f2((1 - k(t, at, 0.4)) * 40)}px)` }}><I s={160} c={INK} /></div>
              </div>
              <div style={{ position: "absolute", left: 100, right: 100, top: 966, display: "flex", justifyContent: "center", opacity: 1 - o }}>
                <div style={{ overflow: "hidden", padding: "0 10px 12px" }}>
                  <div style={{ fontFamily: F, fontWeight: 800, fontSize: 116, lineHeight: 1.1, letterSpacing: "-0.04em", color: INK, transform: `translateY(${f2((1 - k(t, at, 0.45)) * 115)}%)` }}>{w}</div>
                </div>
              </div>
            </React.Fragment>
          );
        })}
        <div style={{ position: "absolute", left: 0, right: 0, top: 1210, display: "flex", justifyContent: "center", gap: 24 }}>
          {WHO.map(({ w, at, I }) => {
            const e = pop(t, at + 0.12, 0.4);
            return (
              <div key={w} style={{ width: 120, height: 120, borderRadius: 60, background: "#FFFFFF", border: `4px solid ${t > at ? GOLD : LINE}`, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${f2(0.75 + 0.25 * e)})`, opacity: 0.35 + 0.65 * e }}>
                <I s={64} c={t > at ? INK : "#C9C6C1"} />
              </div>
            );
          })}
        </div>
      </Cam>
    </AbsoluteFill>
  );
};

// ───────── cena 5 · mais fácil de postar, anunciar, aparecer (a pílula muda de largura) ─────────
const BEN: { w: string; at: number; I: Ico }[] = [
  { w: "postar", at: 19.62, I: IcoPost },
  { w: "anunciar", at: 20.36, I: IcoMega },
  { w: "aparecer", at: 21.48, I: IcoEye },
];
const PW = (w: string) => w.length * 64 + 120;
const S5: React.FC<{ t: number }> = ({ t }) => {
  let width = PW(BEN[0].w);
  for (let i = 1; i < BEN.length; i++) width += (PW(BEN[i].w) - PW(BEN[i - 1].w)) * k(t, BEN[i].at - 0.05, 0.4);
  const pillIn = pop(t, 19.5, 0.45);
  return (
    <AbsoluteFill style={{ background: BG }}>
      <Glow y={50} a={0.22} />
      <Cam t={t} a={T5} b={T6} s0={1} s1={1.06} kick={0.07} oy={52} dy={80}>
        {BEN.map(({ w, at, I }, i) => {
          const next = BEN[i + 1]?.at ?? 99;
          if (t < at - 0.02 || t > next) return null;
          const e = pop(t, at, 0.45);
          const o = lin(t, next - 0.12, next);
          return (
            <div key={w} style={{ position: "absolute", left: 420, top: 560, width: 240, height: 240, borderRadius: 120, border: `5px solid ${GOLD}`, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${f2(0.6 + 0.4 * e)})`, opacity: Math.min(1, e * 2) * (1 - o) }}>
              <I s={130} c={WHITE} />
            </div>
          );
        })}
        <Title t={t} size={108} top={870} lines={[[{ w: "Mais", at: 18.5 }, { w: "fácil", at: 19.18 }, { w: "de", at: 19.5 }]]} />
        <div style={{ position: "absolute", left: 540 - width / 2, top: 1030, width, height: 170, borderRadius: 85, background: PILL, transform: `scale(${f2(pillIn)})`, overflow: "hidden", boxShadow: `0 0 50px rgba(${GOLD_RGB},0.35)` }}>
          {BEN.map(({ w, at }, i) => {
            const next = BEN[i + 1]?.at ?? 99;
            if (t < at - 0.02 || t > next) return null;
            const e = k(t, at, 0.45);
            const o = lin(t, next - 0.1, next);
            return (
              <div key={w} style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: F, fontWeight: 800, fontSize: 106, letterSpacing: "-0.035em", color: INK, transform: `translateY(${f2((1 - e) * 100 - o * 100)}%)`, paddingBottom: 12 }}>{w}</div>
            );
          })}
        </div>
      </Cam>
    </AbsoluteFill>
  );
};

// ───────── cena 6 · o preço: contador de R$ 499 até R$ 299 e barra que se desenha ─────────
const S6: React.FC<{ t: number }> = ({ t }) => {
  const c = io(t, 24.18, 24.7);
  const n = Math.round(499 - 200 * c);
  const show = k(t, 23.78, 0.4);
  return (
    <AbsoluteFill style={{ background: `linear-gradient(160deg, ${GOLDL} 0%, ${GOLD} 48%, ${GOLDD} 100%)` }}>
      <Cam t={t} a={T6} b={T7} s0={1} s1={1.07} kick={0.06} oy={55} dy={65}>
        <Title t={t} size={100} top={500} color={INK} lines={[[{ w: "Os", at: 22.46 }, { w: "5", at: 22.7 }, { w: "por", at: 22.96 }]]} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 660, display: "flex", justifyContent: "center" }}>
          <div style={{ fontFamily: F, fontWeight: 800, fontSize: 60, color: GOLD, background: INK, borderRadius: 40, padding: "6px 40px 12px", letterSpacing: "0.06em", transform: `scale(${f2(pop(t, 23.4, 0.4))})` }}>OFERTA</div>
        </div>
        <div style={{ position: "absolute", left: 0, right: 0, top: 780, display: "flex", justifyContent: "center", alignItems: "flex-start", gap: 18, opacity: show, transform: `scale(${f2(0.7 + 0.3 * pop(t, 23.78, 0.45))})` }}>
          <div style={{ fontFamily: F, fontWeight: 800, fontSize: 110, lineHeight: 1, marginTop: 60, color: INK }}>R$</div>
          <div style={{ fontFamily: F, fontWeight: 800, fontSize: 340, lineHeight: 1.05, letterSpacing: "-0.04em", color: INK, fontVariantNumeric: "tabular-nums" }}>{n}</div>
        </div>
        <div style={{ position: "absolute", left: 160, width: 760, top: 1220, opacity: k(t, 23.7, 0.4) }}>
          <div style={{ height: 22, borderRadius: 11, background: "rgba(10,9,9,0.18)", overflow: "hidden" }}>
            <div style={{ height: 22, width: `${f2(4 + 96 * c)}%`, borderRadius: 11, background: INK }} />
          </div>
          <div style={{ display: "flex", justifyContent: "space-between", marginTop: 18, fontFamily: F, fontWeight: 700, fontSize: 48, color: INK }}>
            <span style={{ textDecoration: c > 0.5 ? "line-through" : "none", opacity: 1 - 0.4 * c }}>R$ 499</span>
            <span style={{ opacity: 0.4 + 0.6 * c }}>R$ 299</span>
          </div>
          <div style={{ marginTop: 34, textAlign: "center", fontFamily: F, fontWeight: 700, fontSize: 44, color: INK, opacity: k(t, 24.6, 0.4) }}>para os 10 primeiros clientes</div>
        </div>
      </Cam>
    </AbsoluteFill>
  );
};

// ───────── cena 7 · o WhatsApp: mensagem digitada, conversa assentando, clique em enviar ─────────
const MSG = "Quero meus 5 vídeos";
const ChatScreen: React.FC = () => (
  <div style={{ width: 840, height: 521, background: "#17120E", position: "relative", fontFamily: F }}>
    <div style={{ height: 110, background: "#211913", display: "flex", alignItems: "center", gap: 22, padding: "0 34px" }}>
      <div style={{ width: 70, height: 70, borderRadius: 35, background: INK, display: "flex", alignItems: "center", justifyContent: "center", border: `2px solid rgba(${GOLD_RGB},0.5)` }}>
        <div style={{ width: 26, height: 26, borderRadius: 5, background: GOLD }} />
      </div>
      <div>
        <div style={{ fontWeight: 800, fontSize: 40, color: WHITE, letterSpacing: "-0.02em" }}>Pixel Media</div>
        <div style={{ fontWeight: 500, fontSize: 32, color: GOLDL }}>online</div>
      </div>
    </div>
    <div style={{ position: "absolute", left: 34, top: 150, maxWidth: 620, background: "#2A211A", borderRadius: "8px 28px 28px 28px", padding: "18px 28px 22px", fontWeight: 500, fontSize: 38, color: WHITE, lineHeight: 1.25 }}>
      Oi! Manda sua logo, fotos e a ideia.
    </div>
    <div style={{ position: "absolute", right: 34, top: 330, background: GOLD, borderRadius: "28px 8px 28px 28px", padding: "18px 28px 22px", fontWeight: 700, fontSize: 38, color: INK }}>
      A gente monta os 5 vídeos.
    </div>
  </div>
);
const S7: React.FC<{ t: number }> = ({ t }) => {
  const typed = Math.floor(interpolate(t, [26.78, 28.6], [0, MSG.length], cl));
  const card = k(t, 25.45, 0.8);
  const zoom = io(t, 26.6, 27.3);
  const cx = interpolate(t, [28.3, 28.85], [900, 862], { ...cl, easing: OUT });
  const cy = interpolate(t, [28.3, 28.85], [1320, 668], { ...cl, easing: OUT });
  const click = t > 28.92 && t < 29.06 ? 0.88 : 1;
  return (
    <AbsoluteFill style={{ background: BG }}>
      <Glow y={55} a={0.2} />
      <Cam t={t} a={T7} b={T8} s0={1} s1={1.03} kick={0.05} oy={40} dy={100}>
        <AbsoluteFill style={{ transformOrigin: "50% 36%", transform: `scale(${f2(1 + 0.1 * zoom)})` }}>
          <Title t={t} size={100} top={410} lines={[[{ w: "Chama", at: 25.4 }, { w: "a", at: 26.08 }, { w: "gente", at: 26.2 }]]} />
          <div style={{ position: "absolute", left: 120, top: 600, width: 840, height: 130, borderRadius: 65, background: PAPER, display: "flex", alignItems: "center", gap: 22, padding: "0 20px 0 40px", boxSizing: "border-box", transform: `scale(${f2(pop(t, 26.4, 0.45) * click)})` }}>
            <IcoChat s={58} c={GOLDD} w={2} />
            <div style={{ flex: 1, fontFamily: F, fontWeight: 800, fontSize: 54, color: INK, letterSpacing: "-0.02em", whiteSpace: "nowrap", paddingBottom: 6 }}>
              {MSG.slice(0, typed)}
              {typed < MSG.length && Math.floor(t * 3) % 2 === 0 ? <span style={{ color: GOLD }}>|</span> : null}
            </div>
            <div style={{ width: 96, height: 96, borderRadius: 48, background: GOLD, display: "flex", alignItems: "center", justifyContent: "center" }}>
              <svg width={48} height={48} viewBox="0 0 24 24" fill={INK}><path d="M3.5 20.5l17-8.5-17-8.5 2.5 7 8 1.5-8 1.5z" /></svg>
            </div>
          </div>
          <div style={{ position: "absolute", left: 120, top: 790, width: 840, height: 521, perspective: 1600 }}>
            <div style={{ width: 840, height: 521, borderRadius: 34, overflow: "hidden", border: `3px solid rgba(${GOLD_RGB},0.4)`, boxShadow: "0 50px 100px rgba(0,0,0,0.55)", transformOrigin: "50% 0%", transform: `translateY(${f2((1 - card) * 360)}px) rotateX(${f2((1 - card) * 38)}deg)`, opacity: Math.min(1, card * 1.6) }}>
              <ChatScreen />
            </div>
          </div>
          {t > 28.25 ? (
            <svg width={70} height={70} viewBox="0 0 24 24" style={{ position: "absolute", left: cx, top: cy, transform: `scale(${click})` }}>
              <path d="M5 3l14 8-6 1.5L10 19z" fill={WHITE} stroke={INK} strokeWidth={1.4} strokeLinejoin="round" />
            </svg>
          ) : null}
        </AbsoluteFill>
      </Cam>
    </AbsoluteFill>
  );
};

// ───────── cena 8 · a marca, a assinatura e a chamada ─────────
const S8: React.FC<{ t: number }> = ({ t }) => {
  return (
    <AbsoluteFill style={{ background: BG }}>
      <Glow y={36} a={0.28} />
      <Cam t={t} a={T8} b={34.3} s0={1} s1={1.05} kick={0.08} oy={45} dy={65}>
        <div style={{ position: "absolute", left: 0, right: 0, top: 470, display: "flex", justifyContent: "center", transform: `scale(${f2(0.85 + 0.15 * k(t, 29.2, 0.7))})` }}>
          <Logo w={400} c={io(t, 29.2, 29.75)} f={k(t, 29.58, 0.8)} />
        </div>
        <div style={{ position: "absolute", left: 0, right: 0, top: 790, display: "flex", justifyContent: "center" }}>
          <Wordmark width={640} t={t} at={29.6} />
        </div>
        <Title t={t} size={84} top={1000} gap={0.16} lines={[[{ w: "Você", at: 30.9 }, { w: "manda.", at: 31.3 }], [{ w: "A gente monta.", at: 31.58, hl: true }]]} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 1290, display: "flex", justifyContent: "center", opacity: k(t, 32.4, 0.6), transform: `translateY(${f2((1 - k(t, 32.4, 0.6)) * 30)}px)` }}>
          <div style={{ fontFamily: F, fontWeight: 700, fontSize: 50, color: GOLDL, display: "flex", alignItems: "center", gap: 16 }}>
            <IcoChat s={54} c={GOLDL} w={2} /> Chama no WhatsApp
          </div>
        </div>
        <div style={{ position: "absolute", left: 0, right: 0, top: 1380, display: "flex", justifyContent: "center", opacity: 0.8 * k(t, 32.7, 0.6) }}>
          <div style={{ fontFamily: F, fontWeight: 500, fontSize: 44, color: WHITE }}>@pixel.media_ai</div>
        </div>
      </Cam>
    </AbsoluteFill>
  );
};

// ───────── dinâmica global ─────────
const PUNCH = [2.84, 6.7, 8.72, 10.02, 12.82, 14.42, 15.16, 16.18, 17.02, 17.76, 19.5, 20.36, 21.48, 23.78, 24.7, 26.4, 28.92, 29.05, 31.58];
const punch = (t: number) => {
  let p = 0;
  for (const a of PUNCH) { const x = t - a; if (x >= 0 && x < 0.4) p = Math.max(p, Math.min(1, x / 0.05) * (1 - x / 0.4) ** 2); }
  return p;
};
const shake = (t: number) => {
  let s = 0;
  for (const [a, amp] of [[2.42, 10], [T8, 14]] as const) { const x = t - a; if (x >= 0 && x < 0.3) s = Math.max(s, amp * (1 - x / 0.3)); }
  return s;
};
const flash = (t: number) => {
  let f = 0;
  for (const a of [T2, T3, T4, T5, T6, T7, T8]) { const x = t - a; if (x >= 0 && x < 0.16) f = Math.max(f, 1 - x / 0.16); }
  return f;
};
// pixels dourados subindo devagar no fundo (posições fixas, o render sai sempre igual)
const PX = Array.from({ length: 22 }, (_, i) => {
  const r = (n: number) => { const x = Math.sin(i * 127.1 + n * 311.7) * 43758.5453; return x - Math.floor(x); };
  return { x: 60 + r(1) * 960, y: r(2) * 1920, s: 8 + r(3) * 18, v: 40 + r(4) * 90, o: 0.12 + r(5) * 0.3, ph: r(6) * 6.28 };
});
const Pixels: React.FC<{ t: number }> = ({ t }) => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    {PX.map((p, i) => {
      const y = (((p.y - t * p.v) % 2020) + 2020) % 2020 - 50;
      return <div key={i} style={{ position: "absolute", left: p.x + 18 * Math.sin(t * 0.8 + p.ph), top: y, width: p.s, height: p.s, borderRadius: p.s * 0.18, background: GOLD, opacity: p.o * (0.6 + 0.4 * Math.sin(t * 2 + p.ph)) }} />;
    })}
  </AbsoluteFill>
);

// ───────── montagem: cada cena nasce da anterior ─────────
const circle = (t: number, a: number, x: number, y: number, d = 0.45) => `circle(${f2(io(t, a, a + d) * 160)}% at ${x}px ${y}px)`;
export const PixelMediaScenes: React.FC<{ t: number }> = ({ t }) => {
  // 3→4: o bilhete claro cresce e vira o fundo claro
  const m = io(t, T4, T4 + 0.42);
  const ins = `inset(${f2(925 * (1 - m))}px ${f2(204 * (1 - m))}px ${f2(535 * (1 - m))}px ${f2(204 * (1 - m))}px round ${f2(36 * (1 - m))}px)`;
  // 4→5: duas metades se abrem
  const sp = io(t, T5, T5 + 0.4);
  // 6→7: cortina subindo
  const cu = io(t, T7, T7 + 0.42);
  // 2→3: faixa inclinada
  const d = io(t, T3, T3 + 0.38);
  const band = `polygon(${f2(-60 + 260 * d)}% 0%, 200% 0%, 200% 100%, ${f2(-160 + 260 * d)}% 100%)`;
  // dinâmica: soco de zoom nos destaques, tremida no erro e no impacto, flash nos cortes
  const p = punch(t);
  const sh = shake(t);
  const fl = flash(t);
  return (
    <AbsoluteFill style={{ background: BG }}>
      <AbsoluteFill style={{ transform: `translate(${f2(sh * Math.sin(t * 97))}px, ${f2(sh * Math.cos(t * 83))}px) scale(${(1 + 0.045 * p).toFixed(4)})` }}>
      {t < T2 + 0.5 ? <S1 t={t} /> : null}
      {t >= T2 && t < T3 + 0.4 ? <AbsoluteFill style={{ clipPath: t < T2 + 0.46 ? circle(t, T2, 540, 1452) : undefined }}><S2 t={t} /></AbsoluteFill> : null}
      {t >= T3 && t < T4 + 0.45 ? <AbsoluteFill style={{ clipPath: t < T3 + 0.38 ? band : undefined }}><S3 t={t} /></AbsoluteFill> : null}
      {t >= T5 && t < T6 + 0.5 ? <S5 t={t} /> : null}
      {t >= T4 && t < T5 + 0.42 ? (
        t < T5 ? (
          <AbsoluteFill style={{ clipPath: t < T4 + 0.42 ? ins : undefined }}><S4 t={t} /></AbsoluteFill>
        ) : (
          <>
            <AbsoluteFill style={{ clipPath: "inset(0 50% 0 0)", transform: `translateX(${f2(-600 * sp)}px)` }}><S4 t={t} /></AbsoluteFill>
            <AbsoluteFill style={{ clipPath: "inset(0 0 0 50%)", transform: `translateX(${f2(600 * sp)}px)` }}><S4 t={t} /></AbsoluteFill>
          </>
        )
      ) : null}
      {t >= T6 && t < T7 + 0.45 ? <AbsoluteFill style={{ clipPath: t < T6 + 0.46 ? circle(t, T6, 540, 1200) : undefined, transform: `translateY(${f2(-380 * cu)}px)` }}><S6 t={t} /></AbsoluteFill> : null}
      {t >= T7 && t < T8 + 0.5 ? <AbsoluteFill style={{ transform: `translateY(${f2(1920 * (1 - cu))}px)` }}><S7 t={t} /></AbsoluteFill> : null}
      {t >= T8 ? <AbsoluteFill style={{ clipPath: t < T8 + 0.5 ? circle(t, T8, 540, 772, 0.5) : undefined }}><S8 t={t} /></AbsoluteFill> : null}
      </AbsoluteFill>
      {(t >= T4 && t < T5) || (t >= T6 && t < T7) ? null : <Pixels t={t} />}
      {fl > 0 ? <AbsoluteFill style={{ background: `rgba(248,240,220,${f2(fl * 0.32)})` }} /> : null}
    </AbsoluteFill>
  );
};

export const PixelMedia: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / PM_FPS - LEAD;
  return <PixelMediaScenes t={t} />;
};
