import { loadFont as loadDM } from "@remotion/google-fonts/DMSans";
import { loadFont as loadOutfit } from "@remotion/google-fonts/Outfit";
import { AbsoluteFill, Audio, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";

// ÓTICAS VI&VER — campanha "Natal em Família". Anúncio de 45 s, 9:16.
// Oferta (dos posts de 30/11 do @oticasviver): 1º óculos 30% de desconto, 2º 40%, 3º 60%;
// parcela em até 10x sem entrada; "Comente QUERO e nossa equipe te chama no Direct".
// Identidade: vinho quase preto, dourado/amarelo da marca, texto creme. Estrutura e ritmo do motion 004
// (títulos Outfit pesada com uma linha em itálico dourado, rótulos com traço, cartões escuros, posts reais).
// Sem locução: os tempos são os da referência; o som é a trilha "Noite Feliz" e efeitos sonoros (narracao/trilha.py e narracao/sfx.py).

const { fontFamily: OUT_F } = loadOutfit("normal", { weights: ["600", "800"], subsets: ["latin", "latin-ext"] });
const { fontFamily: DM } = loadDM("normal", { weights: ["500", "700"], subsets: ["latin", "latin-ext"] });

export const VV_FPS = 30;
const VO = 0.15;
// sem narração: o vídeo usa os tempos originais da referência (45 s) e a trilha + efeitos sonoros
export const DURACAO = 45;
export const VV_FRAMES = DURACAO * VV_FPS;
const BG = "#140304";
const GOLD = "#FFC61A";
const WHITE = "#FFF5E6";
const GRAY = "#C7A8A3";
const CARD = "#22090B";
const EDGE = "#40171B";
const WARN = "#FF6B5B";
const INK = "#1A0406";
const WINE = "#6E060E";
const GOLD_A = (a: number) => `rgba(255,198,26,${a})`;
const asset = (f: string) => staticFile(`marca/${f}`);
const POSTS = ["post-descontos.jpg", "post-natal.jpg", "post-familia.jpg"];
const post = (n: number) => asset(POSTS[n % 3]);

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const IN_OUT = Easing.bezier(0.65, 0, 0.35, 1);
const BACK = Easing.out(Easing.back(1.4));
const k = (t: number, a: number, d = 0.5) => interpolate(t, [a, a + d], [0, 1], { ...cl, easing: OUT });
const io = (t: number, a: number, d = 0.5) => interpolate(t, [a, a + d], [0, 1], { ...cl, easing: IN_OUT });
const pop = (t: number, a: number, d = 0.45) => interpolate(t, [a, a + d], [0, 1], { ...cl, easing: BACK });
const lin = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], cl);
const mix = (a: number, b: number, p: number) => a + (b - a) * p;
const v = (s: number) => s + VO;
const bump = (t: number, at: number, amt = 0.05, d = 0.4) => (t >= at ? amt * (1 - k(t, at, d)) : 0);
const glow = (c: string, s = 1) => `0 0 ${(5 * s).toFixed(1)}px ${c}, 0 0 ${(20 * s).toFixed(1)}px ${c}`;

// ───────── óculos desenhado ─────────
const Glasses: React.FC<{ w: number; color?: string; sw?: number; style?: React.CSSProperties; lens?: string }> = ({ w, color = GOLD, sw = 4, style, lens = "none" }) => (
  <svg width={w} height={w * 0.42} viewBox="0 0 100 42" fill="none" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" style={style}>
    <rect x={6} y={10} width={36} height={26} rx={11} fill={lens} />
    <rect x={58} y={10} width={36} height={26} rx={11} fill={lens} />
    <path d="M42 19 Q50 12 58 19" />
    <path d="M6 16 L1 12" />
    <path d="M94 16 L99 12" />
  </svg>
);

// ───────── fundo: vinho escuro, clarão dourado, o símbolo em marca-d'água e "neve" ─────────
const Back: React.FC<{ t: number; warm?: number }> = ({ t, warm = 0 }) => (
  <AbsoluteFill style={{ background: BG, overflow: "hidden" }}>
    <div style={{ position: "absolute", left: 540 - 700 + Math.sin(t * 0.5) * 120, top: 760 - 700 + Math.cos(t * 0.4) * 160, width: 1400, height: 1400, borderRadius: 700, background: `radial-gradient(circle, ${GOLD_A(0.11 * (1 - warm))} 0%, ${GOLD_A(0)} 62%)` }} />
    <div style={{ position: "absolute", left: 540 - 800, top: 1300 - 800, width: 1600, height: 1600, borderRadius: 800, background: "radial-gradient(circle, rgba(170,12,24,0.35) 0%, rgba(170,12,24,0) 60%)" }} />
    {warm > 0 ? <div style={{ position: "absolute", left: 540 - 700, top: 900 - 700, width: 1400, height: 1400, borderRadius: 700, background: `radial-gradient(circle, rgba(255,107,91,${0.08 * warm}) 0%, rgba(255,107,91,0) 62%)` }} /> : null}
    <Img src={asset("logo-mark.png")} style={{ position: "absolute", left: 540 - 420 + Math.sin(t * 0.3) * 60, top: 1150 + Math.cos(t * 0.35) * 50, width: 840, opacity: 0.035, transform: `rotate(${(Math.sin(t * 0.5) * 6).toFixed(2)}deg) scale(${(1 + Math.sin(t * 0.7) * 0.06).toFixed(3)})` }} />
    <div style={{ position: "absolute", inset: -100, backgroundImage: "radial-gradient(rgba(255,245,230,0.08) 2px, transparent 2px)", backgroundSize: "54px 54px", backgroundPosition: `${(t * 12) % 54}px ${(t * 20) % 54}px` }} />
    {[0, 1, 2].map((i) => {
      const u = ((t * 0.38 + i * 0.37) % 1) * 2 - 0.5;
      return <div key={i} style={{ position: "absolute", left: -500 + u * 1600, top: 380 + i * 560, width: 620, height: 4, borderRadius: 2, background: `linear-gradient(90deg, ${GOLD_A(0)} 0%, ${GOLD_A(0.55)} 70%, rgba(255,245,230,0.7) 100%)`, transform: "rotate(-18deg)" }} />;
    })}
    {Array.from({ length: 34 }, (_, i) => {
      const s = 6 + ((i * 37) % 4) * 4;
      const y = -100 + ((t * (50 + ((i * 53) % 8) * 18) + i * 311) % 2100);
      const x = ((i * 197) % 1080) + Math.sin(t * 0.9 + i) * 40;
      return <div key={i} style={{ position: "absolute", left: x, top: y, width: s, height: s, borderRadius: s, background: i % 3 === 0 ? GOLD : WHITE, opacity: 0.16 + ((i * 29) % 7) / 28 }} />;
    })}
    <AbsoluteFill style={{ background: "radial-gradient(95% 75% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)" }} />
  </AbsoluteFill>
);
// troca de cena: uma cortina dourada arredondada sobe e leva a anterior
const Wipe: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  if (t < at - 0.34 || t > at + 0.38) return null;
  const p = interpolate(t, [at - 0.32, at + 0.34], [0, 1], { ...cl, easing: IN_OUT });
  return (
    <AbsoluteFill style={{ overflow: "hidden", zIndex: 30 }}>
      <div style={{ position: "absolute", left: -100, right: -100, top: 2100 - p * 4500, height: 2300, background: GOLD, borderRadius: 160 }} />
      <div style={{ position: "absolute", left: -100, right: -100, top: 2260 - p * 4500, height: 2300, background: BG, borderRadius: 160 }} />
    </AbsoluteFill>
  );
};
const Stage: React.FC<{ children: React.ReactNode; origin?: string; depth?: number }> = ({ children, origin = "50% 50%", depth = 1500 }) => (
  <AbsoluteFill style={{ perspective: depth, perspectiveOrigin: origin }}>{children}</AbsoluteFill>
);

// ───────── texto: Outfit apertada, palavra por palavra; "it" = linha em itálico dourado ─────────
type W = [string, number, string?];
const T0: React.FC<{ t: number; words: W[]; size: number; color?: string; it?: boolean; weight?: number }> = ({ t, words, size, color = WHITE, it, weight = 800 }) => (
  <div style={{ display: "flex", justifyContent: "center", alignItems: "baseline", gap: size * 0.22, whiteSpace: "nowrap", fontFamily: OUT_F, fontWeight: weight, fontSize: size, lineHeight: 1.06, letterSpacing: "-0.04em", color: it && color === WHITE ? GOLD : color, transform: it ? "skewX(-9deg)" : undefined }}>
    {words.map(([w, at, c], i) => {
      const e = k(t, v(at) - 0.05, 0.42);
      return (
        <span key={i} style={{ display: "inline-block", opacity: k(t, v(at) - 0.05, 0.14), transform: `translateY(${((1 - e) * size * 0.5).toFixed(1)}px) scale(${(0.86 + 0.14 * pop(t, v(at) - 0.05, 0.45)).toFixed(3)})`, color: c, textShadow: (it && color === WHITE) || c === GOLD ? glow(GOLD_A(0.5), 0.8) : undefined }}>{w}</span>
      );
    })}
  </div>
);
const T: React.FC<{ t: number; words: W[]; size: number; color?: string; it?: boolean; weight?: number }> = (p) => <T0 {...p} size={p.size * 1.18} />;
const Col: React.FC<{ top: number; gap?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ top, gap = 0, children, style }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top, display: "flex", flexDirection: "column", alignItems: "center", gap, ...style }}>{children}</div>
);
const Label: React.FC<{ children: React.ReactNode; e: number; color?: string }> = ({ children, e, color = GOLD }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 18, fontFamily: DM, fontWeight: 700, fontSize: 30, letterSpacing: "0.22em", color, opacity: e, whiteSpace: "nowrap" }}>
    <span style={{ width: 44 * e, height: 5, borderRadius: 3, background: color }} />
    {children}
  </div>
);
const Avatar: React.FC<{ s: number; ring?: string; fill?: string; children?: React.ReactNode }> = ({ s, ring = EDGE, fill = "#2E0E11", children }) => (
  <div style={{ width: s, height: s, borderRadius: s, border: `${Math.max(3, s * 0.05)}px solid ${ring}`, boxSizing: "border-box", background: fill, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0, overflow: "hidden" }}>{children}</div>
);

// ───────── caixa de presente que abre (a tampa leva o laço) ─────────
const Gift: React.FC<{ t: number; box: string; ribbon: string; open?: number; style?: React.CSSProperties }> = ({ t, box, ribbon, open = 0, style }) => (
  <div style={{ position: "absolute", left: 470, top: 1120, width: 780, height: 700, transform: "scale(0.64)", transformOrigin: "0 0", ...style }}>
    {/* corpo */}
    <div style={{ position: "absolute", left: 40, right: 40, top: 150, bottom: 0, borderRadius: "0 0 18px 18px", background: box, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: -80 + ((t * 300) % 900), top: -20, width: 80, height: 700, background: "rgba(255,255,255,0.12)", transform: "skewX(-20deg)" }} />
    </div>
    <div style={{ position: "absolute", left: 390 - 45, width: 90, top: 150, bottom: 0, background: ribbon }} />
    <div style={{ position: "absolute", left: 40, right: 40, top: 330, height: 80, background: ribbon }} />
    {/* tampa + laço */}
    <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 150, transform: `translate(${(open * 260).toFixed(1)}px, ${(-open * 520 + open * open * 260).toFixed(1)}px) rotate(${(open * 38).toFixed(2)}deg)`, opacity: 1 - lin(open, 0.75, 1) }}>
      <div style={{ position: "absolute", left: 390 - 190, top: -150, width: 180, height: 150, borderRadius: "90px 90px 20px 90px", border: `26px solid ${ribbon}`, boxSizing: "border-box", transform: `rotate(${(-12 + Math.sin(t * 3) * 3).toFixed(2)}deg)`, transformOrigin: "100% 100%" }} />
      <div style={{ position: "absolute", left: 390 + 10, top: -150, width: 180, height: 150, borderRadius: "90px 90px 90px 20px", border: `26px solid ${ribbon}`, boxSizing: "border-box", transform: `rotate(${(12 - Math.sin(t * 3) * 3).toFixed(2)}deg)`, transformOrigin: "0% 100%" }} />
      <div style={{ position: "absolute", inset: 0, borderRadius: 18, background: box, filter: "brightness(1.15)" }} />
      <div style={{ position: "absolute", left: 390 - 45, width: 90, top: 0, bottom: 0, background: ribbon }} />
      <div style={{ position: "absolute", left: 390 - 55, top: -30, width: 110, height: 70, borderRadius: 30, background: ribbon }} />
    </div>
  </div>
);

// ───────── a personagem: mãe de gorro de Natal, abre o presente ─────────
const Character: React.FC<{ t: number; reach: number; cheer: number; happy: number; style?: React.CSSProperties }> = ({ t, reach, cheer, happy, style }) => {
  const SK = "#F2C29B";
  const SW = "#B3121B";
  const HAIR = "#4A2416";
  const breath = Math.sin(t * 3) * 4;
  const rA = mix(-22, -96, reach) + mix(0, -40, happy); // braço direito: desce → alcança a tampa → sobe
  const lA = mix(24, 150, cheer); // braço esquerdo: comemora
  const arm = (sx: number, sy: number, a: number) => (
    <g transform={`rotate(${a.toFixed(2)} ${sx} ${sy})`}>
      <path d={`M${sx} ${sy} L${sx} ${sy + 200}`} stroke={SW} strokeWidth={50} strokeLinecap="round" />
      <path d={`M${sx} ${sy + 150} L${sx} ${sy + 168}`} stroke={GOLD} strokeWidth={52} />
      <circle cx={sx} cy={sy + 222} r={27} fill={SK} />
    </g>
  );
  return (
    <svg width={380} height={760} viewBox="0 0 380 760" style={{ position: "absolute", left: 80, top: 830, overflow: "visible", ...style }}>
      {/* pernas e sapatos */}
      <rect x={128} y={560} width={48} height={170} rx={20} fill="#2A0B0E" />
      <rect x={204} y={560} width={48} height={170} rx={20} fill="#2A0B0E" />
      <ellipse cx={146} cy={736} rx={44} ry={20} fill="#120304" />
      <ellipse cx={236} cy={736} rx={44} ry={20} fill="#120304" />
      <g transform={`translate(0 ${breath.toFixed(1)})`}>
        {/* cabelo atrás */}
        <path d="M95 210 Q90 330 130 360 L250 360 Q290 330 285 210 Z" fill={HAIR} />
        {/* blusa de Natal */}
        {arm(282, 330, rA)}
        <path d="M100 340 Q190 290 280 340 L300 590 Q190 615 80 590 Z" fill={SW} />
        <path d="M92 440 Q190 420 290 440 L292 478 Q190 458 88 478 Z" fill={GOLD} />
        {[0, 1, 2, 3, 4].map((i) => (
          <circle key={i} cx={120 + i * 36} cy={512} r={7} fill={WHITE} />
        ))}
        {arm(98, 330, lA)}
        {/* rosto */}
        <rect x={168} y={262} width={44} height={50} rx={14} fill={SK} />
        <circle cx={190} cy={205} r={82} fill={SK} />
        <path d="M108 200 Q112 120 190 118 Q268 120 272 200 Q240 160 190 162 Q140 160 108 200 Z" fill={HAIR} />
        {/* olhos: abertos → fechados de alegria */}
        {happy > 0.5 ? (
          <>
            <path d="M150 210 Q162 198 174 210" stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" />
            <path d="M206 210 Q218 198 230 210" stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" />
          </>
        ) : (
          <>
            <ellipse cx={162} cy={208} rx={9} ry={Math.abs(Math.sin(t * 1.3)) < 0.06 ? 2 : 12} fill={INK} />
            <ellipse cx={218} cy={208} rx={9} ry={Math.abs(Math.sin(t * 1.3)) < 0.06 ? 2 : 12} fill={INK} />
          </>
        )}
        <circle cx={140} cy={240} r={14} fill="#F08A86" opacity={0.6} />
        <circle cx={240} cy={240} r={14} fill="#F08A86" opacity={0.6} />
        <path d={`M166 246 Q190 ${(262 + happy * 14).toFixed(1)} 214 246`} stroke={INK} strokeWidth={6} fill={happy > 0.5 ? "#7A1018" : "none"} strokeLinecap="round" />
        {/* gorro de Natal */}
        <g transform={`rotate(${(-8 + Math.sin(t * 2.2) * 3).toFixed(2)} 190 140)`}>
          <path d="M112 150 Q150 40 250 60 Q300 80 318 150 L262 132 Q240 100 210 104 Q160 108 112 150 Z" fill={SW} />
          <path d="M104 150 Q190 112 276 146 L272 176 Q190 142 108 180 Z" fill={WHITE} />
          <circle cx={318} cy={156} r={24} fill={WHITE} />
        </g>
      </g>
    </svg>
  );
};

// o presente aberto: luz saindo da caixa e os óculos subindo
const Reveal3: React.FC<{ t: number; open: number; up: number; color?: string }> = ({ t, open, up, color = GOLD }) => (
  <>
    {open > 0 ? (
      <div style={{ position: "absolute", left: 470 + 250 - 260, top: 1120 + 96 - 520, width: 520, height: 520, background: `conic-gradient(from 160deg at 50% 100%, ${GOLD_A(0)} 0deg, ${GOLD_A(0.55 * open)} 20deg, ${GOLD_A(0)} 40deg)`, filter: "blur(6px)", opacity: open }} />
    ) : null}
    {open > 0
      ? Array.from({ length: 10 }, (_, i) => {
          const u = ((t - 3.3) * 0.9 + i * 0.1) % 1;
          return <div key={i} style={{ position: "absolute", left: 720 + Math.sin(i * 2.3) * (60 + u * 160), top: 1180 - u * 420, width: 14, height: 14, borderRadius: 7, background: i % 2 ? WHITE : GOLD, opacity: open * Math.sin(u * Math.PI), boxShadow: glow(GOLD_A(0.8), 0.6) }} />;
        })
      : null}
    {up > 0 ? (
      <Glasses w={300} sw={5} color={color} style={{ position: "absolute", left: 720 - 150, top: 1160 - up * 300, transform: `rotate(${(Math.sin(t * 4) * 6).toFixed(2)}deg) scale(${(0.5 + up * 0.5).toFixed(3)})`, filter: `drop-shadow(0 0 16px ${GOLD_A(0.8)})` }} />
    ) : null}
  </>
);
const OPEN_AT = 3.3;
const openState = (t: number) => ({
  reach: io(t, 2.7, 0.4),
  open: k(t, OPEN_AT, 0.55),
  up: pop(t, OPEN_AT + 0.1, 0.6),
  cheer: pop(t, OPEN_AT + 0.05, 0.45),
  happy: k(t, OPEN_AT + 0.1, 0.2),
});

// ───────── cena 1: o melhor presente não cabe na caixa — é ver bem quem você ama ─────────
// abertura com as cores invertidas: fundo dourado e tudo em vinho escuro ("Neste Natal," gigante, um presente).
const FLIP = 2.88;
const Flip: React.FC<{ t: number }> = ({ t }) => {
  if (t > FLIP + 0.55) return null;
  const hole = interpolate(t, [FLIP, FLIP + 0.5], [0, 1500], { ...cl, easing: IN_OUT });
  const big = k(t, 0, 0.3);
  const up = io(t, 0.5, 0.36);
  const rise = pop(t, 0.56, 0.7);
  const mask = hole > 0 ? `radial-gradient(circle at 540px 1140px, transparent ${hole.toFixed(0)}px, #000 ${(hole + 4).toFixed(0)}px)` : undefined;
  return (
    <AbsoluteFill style={{ background: GOLD, overflow: "hidden", WebkitMaskImage: mask, maskImage: mask }}>
      <div style={{ position: "absolute", left: 540 - 800 + Math.sin(t * 0.9) * 120, top: 900 - 800, width: 1600, height: 1600, borderRadius: 800, background: "radial-gradient(circle, rgba(255,255,255,0.5) 0%, rgba(255,255,255,0) 60%)" }} />
      <div style={{ position: "absolute", inset: -100, backgroundImage: "radial-gradient(rgba(26,4,6,0.16) 2.5px, transparent 2.5px)", backgroundSize: "54px 54px", backgroundPosition: `${(t * 26) % 54}px ${(t * 40) % 54}px` }} />
      {[0, 1, 2].map((i) => {
        const u = ((t * 0.6 + i * 0.37) % 1) * 2 - 0.5;
        return <div key={i} style={{ position: "absolute", left: -500 + u * 1600, top: 420 + i * 520, width: 620, height: 6, borderRadius: 3, background: "linear-gradient(90deg, rgba(26,4,6,0) 0%, rgba(26,4,6,0.7) 100%)", transform: "rotate(-18deg)" }} />;
      })}
      <Stage depth={1400} origin="50% 58%">
        <div style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `translateZ(${(lin(t, 1.0, 5.3) * 200).toFixed(1)}px) rotateY(${mix(-14, 14, lin(t, 0.4, 5.3)).toFixed(2)}deg) rotateX(4deg)` }}>
          <div style={{ position: "absolute", inset: 0, transform: `translateY(${((1 - rise) * 1100).toFixed(1)}px)` }}>
            <Gift t={t} box={INK} ribbon={WINE} open={openState(t).open} />
            <Character t={t} {...openState(t)} />
            <Reveal3 t={t} open={openState(t).open} up={openState(t).up} color={INK} />
          </div>
        </div>
      </Stage>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #FFC61A 0%, rgba(255,198,26,0.94) 30%, rgba(255,198,26,0) 40%)", opacity: k(t, 0.6, 0.4) }} />
      {t < 1.25 ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: mix(640, 140, up), textAlign: "center", fontFamily: OUT_F, fontWeight: 800, fontSize: 250, letterSpacing: "-0.05em", lineHeight: 1.0, color: INK, transform: `scale(${((1.4 - 0.4 * big) * mix(1, 0.1, up)).toFixed(3)}) rotate(${((1 - big) * -6).toFixed(2)}deg)`, opacity: 1 - lin(t, 0.8, 0.92) }}>
          Neste
          <br />
          Natal,
        </div>
      ) : null}
      <Col top={210}>
        <Label e={k(t, 0.84, 0.3)} color={INK}>NESTE NATAL</Label>
      </Col>
      <Col top={280} gap={2}>
        <T t={t} size={92} color={INK} words={[["O", 0.79], ["melhor", 0.89]]} />
        <T t={t} size={132} it color={INK} words={[["presente", 1.55]]} />
        <T t={t} size={84} color={INK} words={[["da", 1.97], ["sua", 2.11], ["família", 2.23]]} />
      </Col>
    </AbsoluteFill>
  );
};

// óculos grande com a foto da família nas lentes
const LensGlasses: React.FC<{ w: number; style?: React.CSSProperties }> = ({ w, style }) => {
  const lw = w * 0.36;
  const lh = w * 0.27;
  const lens = (x: number, ox: number, oy: number) => (
    <div style={{ position: "absolute", left: x, top: w * 0.1, width: lw, height: lh, borderRadius: lh * 0.42, overflow: "hidden", background: "#2A0A0D" }}>
      <Img src={post(2)} style={{ position: "absolute", width: w * 1.05, left: -ox, top: -oy }} />
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(130deg, rgba(255,255,255,0.35) 0%, rgba(255,255,255,0) 40%)" }} />
    </div>
  );
  return (
    <div style={{ position: "absolute", width: w, height: w * 0.42, ...style }}>
      {lens(w * 0.06, w * 0.26, w * 0.265)}
      {lens(w * 0.58, w * 0.51, w * 0.305)}
      <Glasses w={w} sw={3.2} style={{ position: "absolute", left: 0, top: 0, filter: `drop-shadow(0 0 18px ${GOLD_A(0.6)})` }} />
    </div>
  );
};

const Vitrine: React.FC<{ t: number }> = ({ t }) => {
  const st = openState(t);
  const sw = k(t, v(3.97) - 0.2, 0.75);
  return (
    <>
      <Back t={t} />
      <Stage depth={1400} origin="50% 58%">
        <div style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `translateZ(${(lin(t, 1.0, 5.3) * 200).toFixed(1)}px) rotateY(${mix(-14, 14, lin(t, 0.4, 5.3)).toFixed(2)}deg) rotateX(4deg)` }}>
          <div style={{ position: "absolute", inset: 0, opacity: 1 - sw * 0.7, transform: `translateZ(${(-sw * 500).toFixed(1)}px) scale(${(1 - sw * 0.1).toFixed(3)})` }}>
            <Gift t={t} box="#8E0C16" ribbon={GOLD} open={st.open} />
            <Character t={t} {...st} />
            <Reveal3 t={t} open={st.open} up={st.up * (1 - sw)} />
          </div>
          {t > v(3.97) - 0.25 ? <LensGlasses w={760} style={{ left: 160, top: 930, transform: `translateZ(${mix(-700, 140, sw).toFixed(1)}px) rotateY(${mix(50, -6, sw).toFixed(2)}deg)`, opacity: Math.min(1, sw * 3) }} /> : null}
        </div>
      </Stage>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #140304 0%, rgba(20,3,4,0.92) 30%, rgba(20,3,4,0) 40%)" }} />
      <Col top={210}>
        <Label e={1}>NESTE NATAL</Label>
      </Col>
      {t < v(2.85) - 0.12 ? (
        <Col top={280} gap={2}>
          <T t={t} size={92} words={[["O", 0.79], ["melhor", 0.89]]} />
          <T t={t} size={132} it words={[["presente", 1.55]]} />
          <T t={t} size={84} words={[["da", 1.97], ["sua", 2.11], ["família", 2.23]]} />
        </Col>
      ) : t < v(3.97) - 0.12 ? (
        <Col top={320} gap={2}>
          <T t={t} size={88} color={GRAY} words={[["cabe", 2.85], ["numa", 3.05]]} />
          <T t={t} size={140} it words={[["caixinha.", 3.19]]} />
        </Col>
      ) : (
        <Col top={320} gap={2}>
          <T t={t} size={88} words={[["É", 3.97], ["ver", 4.05], ["bem", 4.13]]} />
          <T t={t} size={100} it words={[["quem", 4.25], ["você", 4.35], ["ama.", 4.45]]} />
        </Col>
      )}
      <Flip t={t} />
    </>
  );
};

// ───────── cena 2: quem da sua família está forçando a vista? ─────────
const CHART = ["E", "F P", "T O Z", "L P E D", "P E C F D", "E D F C Z P"];
const Chart: React.FC<{ sharp?: boolean }> = ({ sharp }) => (
  <div style={{ width: 600, height: 760, borderRadius: 40, background: WHITE, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 18, filter: sharp ? undefined : "blur(7px)" }}>
    {CHART.map((r, i) => (
      <div key={i} style={{ fontFamily: OUT_F, fontWeight: 800, fontSize: [190, 130, 96, 74, 58, 46][i], letterSpacing: "0.12em", color: INK, lineHeight: 1 }}>{r}</div>
    ))}
  </div>
);
const Judge: React.FC<{ t: number }> = ({ t }) => {
  const a = 5.28;
  const c0 = v(7.26);
  const left = 1 - lin(t, c0, c0 + 1.05);
  const swipe = io(t, c0 + 1.02, 0.4);
  const lx = 300 + Math.sin(t * 2.3) * 170;
  const ly = 380 + Math.cos(t * 1.7) * 230;
  return (
    <>
      <Back t={t} />
      <Stage depth={1400} origin="50% 58%">
        <div style={{ position: "absolute", inset: 0, transform: `translateZ(${(mix(-300, 0, k(t, a, 0.8)) + lin(t, a, 8.6) * 190).toFixed(1)}px) rotateY(${mix(18, -14, lin(t, a, 8.6)).toFixed(2)}deg) rotateX(5deg)` }}>
          <div style={{ position: "absolute", left: 240, top: 760, transform: `translateX(${(-swipe * 1100).toFixed(1)}px) rotate(${(-swipe * 14).toFixed(2)}deg)`, opacity: 1 - swipe * 0.6, boxShadow: "0 50px 100px rgba(0,0,0,0.7)", borderRadius: 40 }}>
            <Chart />
            {/* a lente: onde ela passa, tudo fica nítido */}
            <div style={{ position: "absolute", inset: 0, clipPath: `circle(130px at ${lx.toFixed(1)}px ${ly.toFixed(1)}px)`, opacity: k(t, v(6.16), 0.3) }}>
              <Chart sharp />
            </div>
            <div style={{ position: "absolute", left: lx - 140, top: ly - 140, width: 280, height: 280, borderRadius: 140, border: `14px solid ${GOLD}`, boxSizing: "border-box", opacity: k(t, v(6.16), 0.3), boxShadow: glow(GOLD_A(0.6), 1) }} />
          </div>
        </div>
      </Stage>
      {t > c0 - 0.3 ? (
        <div style={{ position: "absolute", left: 770, top: 680, width: 250, height: 250, transform: `scale(${pop(t, c0 - 0.3, 0.45).toFixed(3)})`, opacity: 1 - swipe }}>
          <svg width={250} height={250} viewBox="-125 -125 250 250" style={{ transform: "rotate(-90deg)" }}>
            <circle r={104} fill={CARD} stroke={EDGE} strokeWidth={14} />
            <circle r={104} fill="none" stroke={left < 0.5 ? WARN : GOLD} strokeWidth={14} strokeLinecap="round" pathLength={1} strokeDasharray="1" strokeDashoffset={1 - (0.4 + 0.6 * left)} />
          </svg>
          <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", fontFamily: OUT_F, fontWeight: 800, fontSize: 76, color: WHITE, letterSpacing: "-0.04em", lineHeight: 1 }}>
            {Math.round(40 + 60 * left)}%
            <span style={{ fontFamily: DM, fontWeight: 700, fontSize: 22, letterSpacing: "0.16em", color: GRAY, marginTop: 6 }}>VISÃO</span>
          </div>
        </div>
      ) : null}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #140304 0%, rgba(20,3,4,0.92) 28%, rgba(20,3,4,0) 37%)" }} />
      <Col top={240} gap={2}>
        <T t={t} size={66} color={GRAY} words={[["Quem", 5.21], ["da", 5.39], ["sua", 5.59], ["família", 6.0]]} />
        <T t={t} size={96} words={[["está", 6.16], ["forçando", 6.52]]} />
        <T t={t} size={110} it words={[["a", 7.26], ["vista?", 7.46]]} />
      </Col>
    </>
  );
};

// ───────── cena 3: lente riscada, armação com fita, grau vencido ─────────
const PROB = ["RISCADO", "COM FITA", "TORTO", "EMBAÇADO", "GRAU ANTIGO", "SEM PLAQUETA", "RISCADO", "FORA DE MODA", "APERTADO"];
const TILE_BG = ["#3A1B1D", "#2B2523", "#4A2124", "#312A2A", "#3E1416", "#2A2026", "#46302B", "#33191C", "#3B2A22"];
const BadTile: React.FC<{ i: number; s: number }> = ({ i, s }) => {
  const kind = i % 3;
  return (
    <div style={{ width: s, height: s, background: TILE_BG[i], borderRadius: s * 0.06, position: "relative", overflow: "hidden", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: s * 0.08 }}>
      <div style={{ position: "relative", transform: `rotate(${kind === 2 ? -11 : (i % 2) * 4}deg)` }}>
        <Glasses w={s * 0.78} color="#B9A59B" sw={4.5} lens="rgba(220,210,200,0.15)" />
        {kind === 0 ? (
          <svg width={s * 0.78} height={s * 0.33} viewBox="0 0 100 42" style={{ position: "absolute", left: 0, top: 0 }} stroke="rgba(255,255,255,0.75)" strokeWidth={1.4} fill="none">
            <path d="M12 14 L30 30 M18 12 L36 26 M64 30 L86 14 M70 32 L80 22" />
          </svg>
        ) : null}
        {kind === 1 ? <div style={{ position: "absolute", left: s * 0.33, top: s * 0.02, width: s * 0.12, height: s * 0.11, background: "#EDE4D3", transform: "rotate(8deg)", borderRadius: 3 }} /> : null}
      </div>
      <div style={{ fontFamily: DM, fontWeight: 700, fontSize: s * 0.075, letterSpacing: "0.12em", color: "#B9A59B", whiteSpace: "nowrap" }}>{PROB[i]}</div>
    </div>
  );
};
const Mess: React.FC<{ t: number }> = ({ t }) => {
  const a = 8.6;
  const p2 = v(9.92) - 0.1;
  const p3 = v(11.34) - 0.1;
  const n = t < p2 ? 0 : t < p3 ? 1 : 2;
  const dead = io(t, p3, 0.6);
  return (
    <>
      <Back t={t} warm={0.6} />
      <Stage depth={1400} origin="50% 56%">
        <div style={{ position: "absolute", left: 90, top: 720, width: 900, transformStyle: "preserve-3d", transform: `translateZ(${(lin(t, a, 13.1) * 170 + bump(t, p2, 60) + bump(t, p3, 60)).toFixed(1)}px) rotateY(${mix(18, -16, lin(t, a, 13.1)).toFixed(2)}deg) rotateX(${(8 + Math.sin(t * 1.2) * 2).toFixed(2)}deg)` }}>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 288px)", gap: 18, filter: `grayscale(${dead}) brightness(${mix(1, 0.55, dead)})` }}>
            {Array.from({ length: 9 }, (_, i) => {
              const e = pop(t, a + 0.05 + i * 0.05, 0.4);
              const jit = n === 0 ? Math.sin(t * 40 + i * 3) * 4 : 0;
              return (
                <div key={i} style={{ transform: `scale(${e.toFixed(3)}) translate(${jit.toFixed(1)}px, ${(n === 0 ? Math.cos(t * 37 + i) * 4 : 0).toFixed(1)}px) rotate(${(n === 0 ? Math.sin(t * 9 + i) * 2 : 0).toFixed(2)}deg)`, borderRadius: 18, outline: n === 1 ? `8px solid ${i % 2 ? WARN : GOLD}` : undefined, opacity: Math.min(1, e * 3) }}>
                  <BadTile i={i} s={288} />
                </div>
              );
            })}
          </div>
          {n === 2 ? (
            <>
              <svg width={320} height={320} viewBox="0 0 100 100" fill="none" stroke="rgba(255,245,230,0.7)" strokeWidth={1.2} style={{ position: "absolute", left: -20, top: -20, opacity: dead }}>
                {[0, 22, 45, 68, 90].map((d) => (
                  <path key={d} d={`M0 0 L${Math.cos((d * Math.PI) / 180) * 100} ${Math.sin((d * Math.PI) / 180) * 100}`} />
                ))}
                {[26, 50, 74].map((r) => (
                  <path key={r} d={`M${r} 0 Q${r * 0.78} ${r * 0.78} 0 ${r}`} />
                ))}
              </svg>
              <div style={{ position: "absolute", left: 100, top: 380, width: 700, textAlign: "center", whiteSpace: "nowrap", fontFamily: DM, fontWeight: 700, fontSize: 38, letterSpacing: "0.1em", color: WHITE, background: "rgba(20,3,4,0.92)", border: `3px solid ${GRAY}`, borderRadius: 60, padding: "22px 0", transform: `translateZ(60px) scale(${pop(t, p3 + 0.2, 0.45).toFixed(3)}) rotate(-4deg)` }}>ÚLTIMO EXAME: HÁ ANOS</div>
            </>
          ) : null}
        </div>
      </Stage>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #140304 0%, rgba(20,3,4,0.92) 26%, rgba(20,3,4,0) 35%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 216, display: "flex", justifyContent: "center", gap: 14 }}>
        {[0, 1, 2].map((i) => (
          <div key={i} style={{ width: i === n ? 96 : 40, height: 10, borderRadius: 5, background: i <= n ? WHITE : EDGE }} />
        ))}
      </div>
      {n === 0 ? (
        <Col top={270} gap={2}>
          <T t={t} size={96} words={[["Lente", 8.54], ["riscada,", 8.96]]} />
          <T t={t} size={124} it words={[["embaçada", 9.34]]} />
        </Col>
      ) : n === 1 ? (
        <Col top={270} gap={2}>
          <T t={t} size={96} words={[["armação", 9.92], ["torta", 10.24]]} />
          <T t={t} size={124} it words={[["com", 10.5], ["fita", 10.66]]} />
        </Col>
      ) : (
        <Col top={270} gap={2}>
          <T t={t} size={96} words={[["grau", 11.34], ["vencido", 11.7]]} />
          <T t={t} size={124} it words={[["há", 12.02], ["anos…", 12.14]]} />
        </Col>
      )}
    </>
  );
};

// ───────── cena 4: comprar sozinho sai caro; junto com a família, o desconto cresce ─────────
const OfferCard: React.FC<{ w: number; title: string; n: number; tag: string; tagColor: string; style?: React.CSSProperties; ring?: string; children?: React.ReactNode }> = ({ w, title, n, tag, tagColor, style, ring = EDGE, children }) => (
  <div style={{ position: "absolute", width: w, height: 600, borderRadius: 48, background: CARD, border: `4px solid ${ring}`, boxSizing: "border-box", boxShadow: "0 50px 100px rgba(0,0,0,0.7)", ...style }}>
    <div style={{ padding: "34px 30px 0", fontFamily: DM, fontWeight: 700, fontSize: 28, letterSpacing: "0.16em", color: GRAY, textAlign: "center", whiteSpace: "nowrap" }}>{title}</div>
    <div style={{ position: "absolute", left: 0, right: 0, top: 110, bottom: 140, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 18 }}>
      {Array.from({ length: n }, (_, i) => (
        <Glasses key={i} w={n === 1 ? 300 : 230} sw={n === 1 ? 4 : 5} color={[GOLD, WHITE, "#FF9FB0"][i]} />
      ))}
    </div>
    <div style={{ position: "absolute", left: 30, right: 30, bottom: 40, textAlign: "center", fontFamily: OUT_F, fontWeight: 800, fontSize: 50, letterSpacing: "-0.02em", color: tagColor, whiteSpace: "nowrap" }}>{tag}</div>
    {children}
  </div>
);
const Rival: React.FC<{ t: number }> = ({ t }) => {
  const a = 13.1;
  const go = io(t, v(15.38) - 0.15, 0.55);
  const big = io(t, v(16.6) - 0.1, 0.7);
  const pay = io(t, v(13.8), 0.8);
  const ph = t < v(15.2) - 0.1 ? 0 : t < v(16.48) - 0.1 ? 1 : t < v(17.72) - 0.1 ? 2 : 3;
  return (
    <>
      <Back t={t} warm={0.4 * (1 - go)} />
      <Stage depth={1500} origin="50% 56%">
        <div style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `translateZ(${(mix(-260, 0, k(t, a, 0.9)) + lin(t, a, 19.45) * 50 + Math.sin(t * 1.4) * 40).toFixed(1)}px) rotateY(${(mix(-13, 11, lin(t, a, 19.45)) + Math.sin(t * 2.1) * 6).toFixed(2)}deg) rotateX(${(5 + Math.sin(t * 1.5) * 3.5).toFixed(2)}deg)` }}>
          <OfferCard w={440} title="UM DE CADA VEZ" n={1} tag="PREÇO CHEIO" tagColor={WARN} style={{ left: 70, top: 840, transform: `translateZ(${(-big * 120).toFixed(1)}px) scale(${mix(1, 0.86, big).toFixed(3)})`, filter: `grayscale(${go * 0.8}) brightness(${mix(1, 0.6, go)})`, transformOrigin: "0% 40%" }}>
            <div style={{ position: "absolute", left: 30, right: 30, bottom: -92, opacity: k(t, v(13.8) - 0.1, 0.3) }}>
              <div style={{ fontFamily: DM, fontWeight: 700, fontSize: 24, letterSpacing: "0.16em", color: GRAY }}>VOCÊ PAGA</div>
              <div style={{ marginTop: 8, height: 22, borderRadius: 11, background: "#2E1214", overflow: "hidden" }}>
                <div style={{ width: `${(30 + pay * 70).toFixed(1)}%`, height: "100%", borderRadius: 11, background: WARN }} />
              </div>
            </div>
          </OfferCard>
          <OfferCard w={440} title="A FAMÍLIA JUNTA" n={3} tag="ATÉ 60% OFF" tagColor={GOLD} ring={go > 0.5 ? GOLD : EDGE} style={{ left: 570, top: 840, transform: `scale(${(mix(1, 1.1, big) * (1 + bump(t, v(15.38) + 0.35, 0.04))).toFixed(3)})`, transformOrigin: "100% 40%", boxShadow: `0 50px 100px rgba(0,0,0,0.7), 0 0 70px ${GOLD_A(0.3 * go)}` }}>
            <div style={{ position: "absolute", left: 40, right: 40, bottom: -34, textAlign: "center", fontFamily: OUT_F, fontWeight: 800, fontSize: 42, color: INK, background: GOLD, borderRadius: 50, padding: "10px 0", transform: `scale(${pop(t, v(15.38) + 0.35, 0.45).toFixed(3)})`, boxShadow: glow(GOLD_A(0.6), 0.8), whiteSpace: "nowrap" }}>ECONOMIZOU ✓</div>
          </OfferCard>
          <div style={{ position: "absolute", left: mix(210, 710, go), top: mix(1100, 1060, go) - Math.sin(go * Math.PI) * 180 + Math.sin(t * 4) * 8, transform: `translateZ(${260}px) scale(${(pop(t, v(13.3) - 0.1, 0.45) * (1 + bump(t, v(15.38) + 0.35, 0.2))).toFixed(3)})` }}>
            <Avatar s={150} ring={GOLD} fill={CARD}>
              <div style={{ width: 76, height: 48, borderRadius: "40px 40px 0 0", background: GOLD, position: "relative", marginTop: 60 }}>
                <div style={{ position: "absolute", left: 15, top: -52, width: 46, height: 46, borderRadius: 23, background: GOLD }} />
              </div>
            </Avatar>
            <div style={{ marginTop: 8, textAlign: "center", fontFamily: DM, fontWeight: 700, fontSize: 24, letterSpacing: "0.16em", color: GOLD }}>VOCÊ</div>
          </div>
        </div>
      </Stage>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #140304 0%, rgba(20,3,4,0.92) 27%, rgba(20,3,4,0) 36%)" }} />
      {ph === 0 ? (
        <Col top={260} gap={2}>
          <T t={t} size={92} words={[["Comprar", 13.06], ["sozinho", 13.3]]} />
          <T t={t} size={84} color={GRAY} words={[["sai", 13.8], ["mais", 14.04]]} />
          <T t={t} size={116} color={WARN} words={[["caro", 14.3]]} />
        </Col>
      ) : ph === 1 ? (
        <Col top={290} gap={2}>
          <T t={t} size={88} words={[["mas", 15.2], ["junto", 15.38], ["com", 15.7]]} />
          <T t={t} size={118} it words={[["a", 15.8], ["família", 15.95]]} />
        </Col>
      ) : ph === 2 ? (
        <Col top={290} gap={2}>
          <T t={t} size={88} color={GRAY} words={[["o", 16.48], ["desconto", 16.6]]} />
          <T t={t} size={150} words={[["cresce", 16.96]]} />
        </Col>
      ) : (
        <Col top={270} gap={2}>
          <T t={t} size={70} color={GRAY} words={[["quanto", 17.72], ["mais", 17.9], ["gente", 18.16]]} />
          <T t={t} size={124} it words={[["participa.", 18.38]]} />
        </Col>
      )}
    </>
  );
};

// ───────── cena 5: deixar pra depois não é economia — é Natal embaçado ─────────
const Lost: React.FC<{ t: number }> = ({ t }) => {
  const a = 19.45;
  const hit = v(22.13) - 0.06;
  const sh = t > hit && t < hit + 0.3 ? 7 * (1 - (t - hit) / 0.3) : 0;
  return (
    <>
      <Back t={t} warm={0.7 * (1 - k(t, hit, 0.4))} />
      {Array.from({ length: 14 }, (_, i) => {
        const u = (t * (0.3 + (i % 4) * 0.06) + i * 0.0714) % 1;
        return (
          <div key={i} style={{ position: "absolute", left: -180 + u * 1460, top: 140 + ((i * 131) % 1620) + Math.sin(u * 8 + i) * 30, opacity: 0.45 * Math.sin(u * Math.PI), transform: `rotate(${(u * 40 - 20).toFixed(1)}deg)`, filter: "blur(3px)" }}>
            <Glasses w={170} color={GRAY} sw={3} />
          </div>
        );
      })}
      <Stage depth={1300} origin="50% 44%">
        <div style={{ position: "absolute", inset: 0, transform: `translate3d(${(Math.sin(t * 80) * sh).toFixed(1)}px, ${(Math.cos(t * 67) * sh).toFixed(1)}px, ${(lin(t, a, 23.7) * 170).toFixed(1)}px) rotateY(${mix(-14, 11, lin(t, a, 23.7)).toFixed(2)}deg)` }}>
          <Col top={480} gap={6}>
            <T t={t} size={86} words={[["Deixar", 19.41], ["pra", 19.75], ["depois", 19.95]]} />
            <div style={{ position: "relative", marginTop: 14 }}>
              <T t={t} size={92} color={GRAY} words={[["não", 20.81], ["é", 21.03], ["economia:", 21.15]]} />
              <div style={{ position: "absolute", left: -18, right: -18, top: "54%", height: 10, borderRadius: 5, background: WHITE, transform: `scaleX(${io(t, v(21.15) + 0.45, 0.3)})`, transformOrigin: "0 50%" }} />
            </div>
            <div style={{ marginTop: 26 }}>
              <T t={t} size={96} words={[["é", 21.93]]} />
            </div>
            <T t={t} size={140} it words={[["Natal", 22.13]]} />
            <div style={{ filter: `blur(${(Math.max(0, Math.sin(t * 2.4)) * 4 * k(t, v(22.63), 0.4)).toFixed(1)}px)` }}>
              <T t={t} size={140} it words={[["embaçado.", 22.63]]} />
            </div>
          </Col>
        </div>
      </Stage>
    </>
  );
};

// ───────── cena 6: Óticas Vi&Ver traz o Natal em Família ─────────
const Reveal: React.FC<{ t: number }> = ({ t }) => {
  const a = 23.7;
  const hit = v(23.73) - 0.02;
  const e = k(t, hit, 0.7);
  const TAG = "VER BEM. VIVER MELHOR.";
  return (
    <>
      <Back t={t} />
      {[0, 0.16].map((dl) => {
        const u = k(t, hit + dl, 1.1);
        return u > 0 && u < 1 ? <div key={dl} style={{ position: "absolute", left: 540 - 330, top: 420 - 330, width: 660, height: 660, borderRadius: 330, border: `${(8 * (1 - u)).toFixed(1)}px solid ${GOLD}`, boxSizing: "border-box", transform: `scale(${(0.4 + u * 2).toFixed(3)})`, opacity: (1 - u) * 0.8 }} /> : null;
      })}
      <Stage depth={1300} origin="50% 40%">
        <div style={{ position: "absolute", inset: 0, transform: `translateZ(${(mix(-300, 0, k(t, a, 0.8)) + lin(t, a, 27.1) * 150).toFixed(1)}px) rotateY(${mix(13, -11, lin(t, a, 27.1)).toFixed(2)}deg)` }}>
          <Col top={320}>
            <Img src={asset("logo.png")} style={{ width: 600, transform: `scale(${(0.5 + 0.5 * pop(t, hit, 0.6)).toFixed(3)}) rotate(${((1 - e) * -12).toFixed(1)}deg)`, opacity: k(t, hit, 0.15), filter: `drop-shadow(0 0 ${(14 + 10 * Math.abs(Math.sin(t * 3))).toFixed(0)}px ${GOLD_A(0.45)})` }} />
            <div style={{ display: "flex", marginTop: 34, fontFamily: OUT_F, fontWeight: 600, fontSize: 38, letterSpacing: "0.22em", color: WHITE, whiteSpace: "pre" }}>
              {TAG.split("").map((c, i) => (
                <span key={i} style={{ opacity: k(t, hit + 0.15 + i * 0.025, 0.2), transform: `translateY(${((1 - k(t, hit + 0.15 + i * 0.025, 0.4)) * 30).toFixed(1)}px)`, display: "inline-block" }}>{c}</span>
              ))}
            </div>
            <div style={{ marginTop: 70 }}>
              <T t={t} size={76} color={GRAY} words={[["traz", 24.51], ["o", 24.73]]} />
            </div>
            <T t={t} size={160} it words={[["Natal", 24.85]]} />
            <T t={t} size={100} words={[["em", 25.43], ["Família", 25.61]]} />
            <div style={{ marginTop: 14 }}>
              <T t={t} size={58} color={GRAY} words={[["com", 26.17], ["desconto", 26.29], ["progressivo.", 26.43]]} />
            </div>
          </Col>
        </div>
      </Stage>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1560, display: "flex", justifyContent: "center", gap: 18 }}>
        {["1º  30% OFF", "2º  40% OFF", "3º  60% OFF"].map((s, i) => (
          <div key={s} style={{ fontFamily: DM, fontWeight: 700, fontSize: 32, letterSpacing: "0.06em", color: i === 2 ? INK : WHITE, border: `3px solid ${i === 2 ? GOLD : EDGE}`, background: i === 2 ? GOLD : CARD, borderRadius: 50, padding: "18px 24px", transform: `scale(${pop(t, v(25.0) + i * 0.3, 0.45).toFixed(3)}) translateY(${(Math.sin(t * 3 + i * 2) * 6).toFixed(1)}px)`, whiteSpace: "pre" }}>{s}</div>
        ))}
      </div>
    </>
  );
};

// ───────── cena 7: cada óculos mais barato, a família toda, 10x sem entrada ─────────
const LADDER: [string, number][] = [["1º ÓCULOS", 30], ["2º ÓCULOS", 40], ["3º ÓCULOS", 60]];
const Phone: React.FC<{ w: number; name: string; t: number; style?: React.CSSProperties; ring?: string; children?: React.ReactNode }> = ({ w, name, style, ring, children }) => {
  const s = (w - 44 - 16) / 3;
  return (
    <div style={{ position: "absolute", width: w, borderRadius: w * 0.11, background: "#070102", border: `4px solid ${EDGE}`, padding: 18, boxSizing: "border-box", boxShadow: "0 50px 100px rgba(0,0,0,0.7)", ...style }}>
      <div style={{ borderRadius: w * 0.085, background: "#12070A", overflow: "hidden", padding: "26px 0 22px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: w * 0.04, padding: `0 ${w * 0.05}px ${w * 0.04}px` }}>
          <Avatar s={w * 0.2} ring={ring ?? EDGE} fill={WINE}>
            <Img src={asset("logo-mark.png")} style={{ width: "60%" }} />
          </Avatar>
          <div style={{ flex: 1 }}>
            <div style={{ fontFamily: DM, fontWeight: 700, fontSize: w * 0.058, color: WHITE, whiteSpace: "nowrap" }}>{name}</div>
            <div style={{ display: "flex", gap: w * 0.03, marginTop: w * 0.025 }}>
              {[0, 1, 2].map((i) => (
                <div key={i} style={{ width: w * 0.12, height: w * 0.022, borderRadius: w, background: "#3E2326" }} />
              ))}
            </div>
          </div>
        </div>
        <div style={{ display: "flex", justifyContent: "center" }}>
          <div style={{ display: "grid", gridTemplateColumns: `repeat(3, ${s}px)`, gap: 8 }}>
            {Array.from({ length: 9 }, (_, i) => (
              <Img key={i} src={post([0, 1, 2, 2, 0, 1, 1, 2, 0][i])} style={{ width: s, height: s, objectFit: "cover", borderRadius: s * 0.04 }} />
            ))}
          </div>
        </div>
      </div>
      {children}
    </div>
  );
};
const Does: React.FC<{ t: number }> = ({ t }) => {
  const a = 27.1;
  const b = v(28.3) - 0.12;
  const c = v(30.98) - 0.12;
  const n = t < b ? 0 : t < c ? 1 : 2;
  const starts = [a, b, c];
  const slide = k(t, starts[n], 0.5);
  return (
    <>
      <Back t={t} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 216, display: "flex", justifyContent: "center", gap: 14 }}>
        {[0, 1, 2].map((i) => (
          <div key={i} style={{ width: i === n ? 96 : 40, height: 10, borderRadius: 5, background: i <= n ? GOLD : EDGE }} />
        ))}
      </div>
      <Stage depth={1400} origin="50% 56%">
        <div key={n} style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `translate3d(0px, ${((1 - slide) * 260).toFixed(1)}px, ${(lin(t, starts[n], starts[n] + 2.8) * 170).toFixed(1)}px) rotateY(${mix(n % 2 ? -16 : 16, n % 2 ? 10 : -10, lin(t, starts[n], starts[n] + 2.8)).toFixed(2)}deg) rotateX(6deg)`, opacity: Math.min(1, slide * 2.5) }}>
          {n === 0 ? (
            <div style={{ position: "absolute", left: 90, top: 800, width: 900, height: 560, borderRadius: 44, background: CARD, border: `3px solid ${EDGE}`, padding: "40px 40px", boxSizing: "border-box", boxShadow: "0 40px 90px rgba(0,0,0,0.6)" }}>
              <Label e={1}>DESCONTO PROGRESSIVO</Label>
              <div style={{ marginTop: 50, display: "flex", flexDirection: "column", gap: 52 }}>
                {LADDER.map(([name, pct], i) => {
                  const e = k(t, [27.9, 28.03, 28.15][i], 0.1);
                  return (
                    <div key={name} style={{ display: "flex", alignItems: "center", gap: 22 }}>
                      <Glasses w={120} sw={5} color={i === 2 ? GOLD : WHITE} />
                      <div style={{ width: 200, fontFamily: DM, fontWeight: 700, fontSize: 31, letterSpacing: "0.08em", color: WHITE, whiteSpace: "nowrap" }}>{name}</div>
                      <div style={{ flex: 1, height: 34, borderRadius: 17, background: "#371417", overflow: "hidden" }}>
                        <div style={{ width: `${((pct / 60) * 100 * e).toFixed(1)}%`, height: "100%", borderRadius: 17, background: i === 2 ? GOLD : `rgba(255,198,26,${0.45 + i * 0.2})`, boxShadow: i === 2 ? glow(GOLD_A(0.5), 0.6) : undefined }} />
                      </div>
                      <div style={{ width: 140, textAlign: "right", fontFamily: OUT_F, fontWeight: 800, fontSize: 64, letterSpacing: "-0.03em", color: i === 2 ? GOLD : WHITE }}>{Math.round(pct * e)}%</div>
                    </div>
                  );
                })}
              </div>
            </div>
          ) : n === 1 ? (
            <>
              {[0, 1, 2].map((p, i) => {
                const at = b + 0.08 + i * 0.18;
                const e = pop(t, at, 0.5);
                const fan = io(t, v(29.48), 0.6);
                return t < at ? null : (
                  <Img key={p} src={post([1, 2, 0][i])} style={{ position: "absolute", left: mix(320, [40, 320, 600][i], fan), top: mix(820, [880, 800, 880][i], fan), width: 440, height: 440, objectFit: "cover", borderRadius: 26, border: `3px solid ${EDGE}`, boxShadow: "0 40px 80px rgba(0,0,0,0.65)", transform: `translateZ(${(i === 1 ? 120 : 0) + (1 - Math.min(1, e)) * 320}px) rotate(${mix([-3, 0, 3][i], [-10, 0, 10][i], fan).toFixed(2)}deg) scale(${(0.9 + 0.1 * e).toFixed(3)})`, opacity: Math.min(1, Math.max(0, e - 0.1) * 3), zIndex: i === 1 ? 3 : 1 }} />
                );
              })}
            </>
          ) : (
            <Phone w={600} name="oticasviver" t={t} ring={GOLD} style={{ left: 240, top: 730, boxShadow: `0 50px 100px rgba(0,0,0,0.7), 0 0 70px ${GOLD_A(0.22)}` }}>
              <div style={{ position: "absolute", right: -80, top: 30, display: "flex", alignItems: "center", gap: 12, fontFamily: DM, fontWeight: 700, fontSize: 28, letterSpacing: "0.1em", color: INK, background: GOLD, borderRadius: 40, padding: "12px 24px", transform: `translateZ(80px) scale(${pop(t, c + 0.35, 0.45).toFixed(3)})`, boxShadow: glow(GOLD_A(0.6), 0.8), whiteSpace: "nowrap" }}>
                <span style={{ width: 16, height: 16, borderRadius: 8, background: INK, opacity: 0.5 + 0.5 * Math.abs(Math.sin(t * 5)) }} />
                10X SEM ENTRADA
              </div>
              {[0, 1, 2, 3, 4].map((i) => {
                const u = t > c + 0.5 ? ((t - c - 0.5) * 0.7 + i * 0.2) % 1 : -1;
                return u < 0 ? null : (
                  <svg key={i} width={70} height={70} viewBox="0 0 24 24" style={{ position: "absolute", left: [-60, 520, -40, 540, 500][i], top: 760 - u * 560, opacity: Math.sin(u * Math.PI), transform: `translateZ(100px) scale(${(0.7 + u * 0.6).toFixed(3)}) rotate(${[-14, 12, 8, -10, 16][i]}deg)` }}>
                    <path d="M12 21s-8-5-8-11a4.500 4.500 0 0 1 8-2.800A4.500 4.500 0 0 1 20 10c0 6-8 11-8 11z" fill={i % 2 ? "#E5323F" : GOLD} />
                  </svg>
                );
              })}
            </Phone>
          )}
        </div>
      </Stage>
      {n === 1 && t >= v(28.86) + 0.25 ? (
        <div style={{ position: "absolute", left: 120, right: 60, top: 1500, height: 100, borderRadius: 50, background: GOLD, display: "flex", alignItems: "center", paddingLeft: 44, fontFamily: DM, fontWeight: 700, fontSize: 36, letterSpacing: "0.08em", color: INK, boxShadow: glow(GOLD_A(0.5), 0.8), transform: `translateX(${((1 - k(t, v(28.86) + 0.15, 0.5)) * 1100).toFixed(1)}px)`, whiteSpace: "nowrap" }}>+ MAIOR É O DESCONTO!</div>
      ) : null}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #140304 0%, rgba(20,3,4,0.92) 27%, rgba(20,3,4,0) 35%)" }} />
      {n === 0 ? (
        <Col top={270} gap={2}>
          <T t={t} size={88} words={[["Cada", 27.08], ["óculos", 27.22]]} />
          <T t={t} size={128} it words={[["mais", 27.6], ["barato", 27.72]]} />
        </Col>
      ) : n === 1 ? (
        <Col top={250} gap={2}>
          <T t={t} size={84} words={[["Pai,", 28.3], ["mãe", 28.6]]} />
          <T t={t} size={104} it words={[["e", 28.86], ["as", 28.96], ["crianças", 29.06]]} />
          <T t={t} size={60} color={GRAY} words={[["todo", 29.48], ["mundo", 29.58], ["economiza", 29.72], ["junto", 29.96]]} />
        </Col>
      ) : (
        <Col top={250} gap={2}>
          <T t={t} size={74} words={[["e", 30.98], ["ainda", 31.09], ["parcela", 31.41]]} />
          <T t={t} size={116} it words={[["em", 32.29], ["até", 32.45], ["10x", 32.61]]} />
          <T t={t} size={60} color={GRAY} words={[["sem", 32.9], ["entrada.", 33.0]]} />
        </Col>
      )}
    </>
  );
};

// ───────── cena 8: comente QUERO e a equipe te chama no Direct ─────────
const Bubble: React.FC<{ me?: boolean; t: number; at: number; children: React.ReactNode }> = ({ me, t, at, children }) =>
  t >= at ? (
    <div style={{ alignSelf: me ? "flex-start" : "flex-end", maxWidth: 640, background: me ? "#3A1A1D" : GOLD, color: me ? WHITE : INK, fontFamily: DM, fontWeight: me ? 500 : 700, fontSize: 34, lineHeight: 1.25, borderRadius: 34, [me ? "borderBottomLeftRadius" : "borderBottomRightRadius"]: 8, padding: "18px 26px", transform: `scale(${pop(t, at, 0.4).toFixed(3)})`, transformOrigin: me ? "0 100%" : "100% 100%" }}>{children}</div>
  ) : null;
const Typing: React.FC<{ t: number }> = ({ t }) => (
  <div style={{ alignSelf: "flex-end", background: GOLD, borderRadius: 30, borderBottomRightRadius: 8, padding: "22px 28px", display: "flex", gap: 10 }}>
    {[0, 1, 2].map((i) => (
      <div key={i} style={{ width: 16, height: 16, borderRadius: 8, background: INK, opacity: 0.3 + 0.7 * Math.abs(Math.sin(t * 10 - i * 0.8)) }} />
    ))}
  </div>
);
const Human: React.FC<{ t: number }> = ({ t }) => {
  const a = 33.4;
  const two = t >= v(35.74) - 0.12;
  return (
    <>
      <Back t={t} />
      <Stage depth={1400} origin="50% 56%">
        <div style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `translateZ(${(mix(-220, 0, k(t, a, 0.8)) + lin(t, a, 39.2) * 110 + Math.sin(t * 1.5) * 45).toFixed(1)}px) rotateY(${(mix(15, -13, lin(t, a, 39.2)) + Math.sin(t * 2.2) * 6).toFixed(2)}deg) rotateX(${(5 + Math.sin(t * 1.7) * 3.5).toFixed(2)}deg)` }}>
          <div style={{ position: "absolute", left: 110, top: 800, width: 860, height: 860, borderRadius: 48, background: CARD, border: `3px solid ${EDGE}`, overflow: "hidden", boxShadow: "0 40px 90px rgba(0,0,0,0.6)", transform: `translateY(${((1 - k(t, a, 0.6)) * 200).toFixed(1)}px)` }}>
            <div style={{ display: "flex", alignItems: "center", gap: 22, padding: "24px 32px", borderBottom: `3px solid ${EDGE}` }}>
              <Avatar s={96} ring={GOLD} fill={WINE}>
                <Img src={asset("logo-mark.png")} style={{ width: "60%" }} />
              </Avatar>
              <div>
                <div style={{ fontFamily: OUT_F, fontWeight: 800, fontSize: 44, color: WHITE, letterSpacing: "-0.03em" }}>oticasviver</div>
                <div style={{ display: "flex", alignItems: "center", gap: 10, fontFamily: DM, fontWeight: 500, fontSize: 28, color: GRAY }}>
                  <span style={{ width: 14, height: 14, borderRadius: 7, background: GOLD }} />
                  Direct · online
                </div>
              </div>
            </div>
            <div style={{ padding: "28px 30px", display: "flex", flexDirection: "column", gap: 18 }}>
              <Bubble me t={t} at={a + 0.3}>Vi o post do Natal em Família. QUERO!</Bubble>
              {t > a + 0.75 && t < a + 1.15 ? <Typing t={t} /> : null}
              <Bubble t={t} at={a + 1.15}>Oi! Que bom! Quantas pessoas da família vão fazer óculos?</Bubble>
              <Bubble me t={t} at={v(35.74) + 0.2}>Eu, meu marido e as duas crianças.</Bubble>
              {t > v(36.86) + 0.1 && t < v(37.58) ? <Typing t={t} /> : null}
              <Bubble t={t} at={v(37.58)}>Então o 3º óculos já sai com 60% de desconto!</Bubble>
            </div>
          </div>
          {([["QUERO", v(34.25) - 0.05, 120, 742], ["NO DIRECT", v(34.87) - 0.05, 560, 742]] as [string, number, number, number][]).map(([s, at, x, y], i) => (
            <div key={s} style={{ position: "absolute", left: x, top: y, fontFamily: OUT_F, fontWeight: 800, fontSize: 54, color: INK, background: GOLD, borderRadius: 50, padding: "12px 34px", transform: `translateZ(50px) rotate(${i ? 3 : -4}deg) scale(${pop(t, at, 0.45).toFixed(3)})`, boxShadow: glow(GOLD_A(0.55), 0.8), whiteSpace: "nowrap" }}>{s}</div>
          ))}
        </div>
      </Stage>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #140304 0%, rgba(20,3,4,0.92) 27%, rgba(20,3,4,0) 35%)" }} />
      {!two ? (
        <Col top={270} gap={2}>
          <T t={t} size={74} words={[["Comente", 33.37], ["no", 33.75], ["post:", 33.85]]} />
          <T t={t} size={140} it words={[["QUERO", 34.25]]} />
        </Col>
      ) : (
        <Col top={250} gap={2}>
          <T t={t} size={76} color={GRAY} words={[["e", 35.74], ["nossa", 35.98], ["equipe", 36.24]]} />
          <T t={t} size={98} it words={[["te", 36.46], ["chama", 36.74]]} />
          <T t={t} size={60} words={[["no", 37.58], ["Direct", 37.7], ["do", 38.12], ["Instagram.", 38.18]]} />
        </Col>
      )}
    </>
  );
};

// ───────── cena 9: chama no Direct — @oticasviver ─────────
const Cta: React.FC<{ t: number }> = ({ t }) => {
  const a = 39.2;
  const tap = v(39.45) + 0.3;
  const press = t > tap && t < tap + 0.15 ? 0.95 : 1;
  return (
    <>
      <AbsoluteFill style={{ background: BG, overflow: "hidden" }}>
        <Stage depth={1300}>
          <div style={{ position: "absolute", left: 540 - 560, top: -200 - (((t - a) * 110) % 380), width: 1120, display: "grid", gridTemplateColumns: "repeat(3, 360px)", gap: 20, transform: "rotateX(18deg) rotateZ(-7deg) scale(1.25)", filter: "brightness(0.3) saturate(0.9)", opacity: k(t, a, 0.6) }}>
            {Array.from({ length: 24 }, (_, i) => (
              <Img key={i} src={post([0, 1, 2, 2, 0, 1][i % 6])} style={{ width: 360, height: 360, objectFit: "cover", borderRadius: 20 }} />
            ))}
          </div>
        </Stage>
        <AbsoluteFill style={{ background: "radial-gradient(85% 55% at 50% 46%, rgba(20,3,4,0.92) 0%, rgba(20,3,4,0.65) 60%, rgba(20,3,4,0.3) 100%)" }} />
      </AbsoluteFill>
      <Stage depth={1300} origin="50% 36%">
        <div style={{ position: "absolute", inset: 0, transform: `translateZ(${(lin(t, a, 45) * 60).toFixed(1)}px) rotateY(${(Math.sin((t - a) * 0.9) * 4).toFixed(2)}deg)` }}>
          <Col top={290}>
            <Img src={asset("logo.png")} style={{ width: 560, transform: `scale(${pop(t, a + 0.05, 0.55).toFixed(3)})`, filter: `drop-shadow(0 0 14px ${GOLD_A(0.4)})` }} />
            <div style={{ marginTop: 28, fontFamily: DM, fontWeight: 700, fontSize: 28, letterSpacing: "0.22em", color: GRAY, opacity: k(t, a + 0.4, 0.4) }}>VER BEM. VIVER MELHOR.</div>
          </Col>
        </div>
      </Stage>
      <Col top={700} gap={2}>
        <T t={t} size={68} words={[["Neste", 40.27], ["Natal,", 40.53]]} />
        <T t={t} size={112} it words={[["a", 41.17], ["economia", 41.45]]} />
        <T t={t} size={68} words={[["é", 41.83], ["em", 41.95], ["família.", 42.07]]} />
      </Col>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1150, display: "flex", justifyContent: "center" }}>
        <div style={{ position: "relative", transform: `scale(${(pop(t, v(39.18), 0.5) * press * (1 + 0.025 * Math.sin(t * 6))).toFixed(4)})` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 22, background: GOLD, color: INK, fontFamily: DM, fontWeight: 700, fontSize: 44, letterSpacing: "0.12em", borderRadius: 70, padding: "30px 52px", boxShadow: glow(GOLD_A(0.5), 1), whiteSpace: "nowrap" }}>
            <svg width={58} height={58} viewBox="0 0 24 24" fill="none" stroke={INK} strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round">
              <rect x={3} y={3} width={18} height={18} rx={5} />
              <circle cx={12} cy={12} r={4} />
              <circle cx={17.3} cy={6.7} r={0.6} fill={INK} />
            </svg>
            CHAMA NO DIRECT
            <span style={{ fontSize: 48 }}>↗</span>
          </div>
          {[0, 0.6].map((dl) => {
            const u = t > tap ? ((t - tap + dl) % 1.2) / 1.2 : -1;
            return u >= 0 ? <div key={dl} style={{ position: "absolute", inset: -6, borderRadius: 80, border: `5px solid ${GOLD}`, opacity: 0.55 * (1 - u), transform: `scale(${(1 + u * 0.12).toFixed(3)}, ${(1 + u * 0.4).toFixed(3)})` }} /> : null;
          })}
        </div>
      </div>
      <Col top={1340} gap={18}>
        <div style={{ fontFamily: OUT_F, fontWeight: 800, fontSize: 96, letterSpacing: "-0.03em", color: WHITE, opacity: k(t, v(39.45) + 0.2, 0.4), transform: `scale(${pop(t, v(39.45) + 0.2, 0.45).toFixed(3)})`, whiteSpace: "nowrap" }}>@oticasviver</div>
        <div style={{ display: "flex", alignItems: "center", gap: 30, fontFamily: DM, fontWeight: 700, fontSize: 34, color: GRAY, opacity: k(t, v(42.07) + 0.3, 0.5), whiteSpace: "nowrap" }}>
          <span>Comente QUERO</span>
          <span style={{ width: 8, height: 8, borderRadius: 4, background: GOLD }} />
          <span>10x sem entrada</span>
        </div>
      </Col>
    </>
  );
};

// ───────── montagem ─────────
const SCENES: { C: React.FC<{ t: number }>; at: number }[] = [
  { C: Vitrine, at: 0 },
  { C: Judge, at: 5.28 },
  { C: Mess, at: 8.6 },
  { C: Rival, at: 13.1 },
  { C: Lost, at: 19.45 },
  { C: Reveal, at: 23.7 },
  { C: Does, at: 27.1 },
  { C: Human, at: 33.4 },
  { C: Cta, at: 39.2 },
];
// impactos de câmera: momentos fortes ganham um tranco curto (combinam com os efeitos sonoros)
const HITS = [3.3, v(3.97), v(7.46), v(9.34), v(14.3), v(16.96), v(22.13), v(23.73), v(24.85), v(28.3), v(32.61), v(34.25), v(41.45)];
export const ViverNatal: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / VV_FPS;
  const kick = HITS.reduce((m, h) => (t >= h ? Math.max(m, Math.exp(-(t - h) / 0.12)) : m), 0);
  const shake = kick * 7;
  return (
    <AbsoluteFill style={{ background: BG }}>
      <AbsoluteFill style={{ transform: `translate(${(Math.sin(t * 61) * shake).toFixed(2)}px, ${(Math.cos(t * 47) * shake).toFixed(2)}px) scale(${(1 + 0.035 * kick).toFixed(4)})` }}>
        {SCENES.map((s, i) => {
          const next = i + 1 < SCENES.length ? SCENES[i + 1].at : 1e9;
          if (!(t >= s.at && t < next)) return null;
          // entrada: a cena chega com zoom e giro; depois a câmera continua avançando devagar
          const z = i === 0 ? 0 : 1 - k(t, s.at, 0.5);
          const push = 1 + 0.045 * lin(t, s.at, next === 1e9 ? DURACAO : next);
          return (
            <AbsoluteFill key={i} style={{ overflow: "hidden", transform: `scale(${(push + 0.22 * z).toFixed(4)}) rotate(${(z * (i % 2 ? 3 : -3)).toFixed(2)}deg)`, filter: z > 0.02 ? `blur(${(z * 10).toFixed(1)}px)` : undefined }}>
              <s.C t={t} />
            </AbsoluteFill>
          );
        })}
      </AbsoluteFill>
      {kick > 0.02 ? <AbsoluteFill style={{ background: "#FFF5E6", opacity: kick * 0.16, pointerEvents: "none" }} /> : null}
      {SCENES.slice(1).map((s) => (
        <Wipe key={s.at} t={t} at={s.at} />
      ))}
      <Audio src={asset("trilha.wav")} volume={(fr) => interpolate(fr / VV_FPS, [0, 1, DURACAO - 2, DURACAO], [0.75, 0.6, 0.6, 0.8], cl)} />
      <Audio src={asset("sfx.wav")} />
    </AbsoluteFill>
  );
};
