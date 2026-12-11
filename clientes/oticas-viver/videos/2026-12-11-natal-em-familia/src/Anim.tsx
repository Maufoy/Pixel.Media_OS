import { Lottie, LottieAnimationData } from "@remotion/lottie";
import React from "react";
import { Easing, Freeze, interpolate } from "remotion";
import { newOf } from "./tempo";

// Animações do LottieFiles (gratuitas, Lottie Simple License) — lista e fontes em public/marca/lottie/CREDITOS.md
import caixaNatal from "../public/marca/lottie/1-abertura-caixa-natal-abrindo.json";
import brilhoLuz from "../public/marca/lottie/geral-brilho-luz.json";
import confete from "../public/marca/lottie/geral-confete.json";

import neve from "../public/marca/lottie/geral-neve-caindo.json";
import exame from "../public/marca/lottie/2-vista-exame-de-vista.json";
import olho from "../public/marca/lottie/2-vista-olho-dourado.json";
import ampulhetaL from "../public/marca/lottie/3-problemas-ampulheta-laranja.json";
import ampulheta from "../public/marca/lottie/5-depois-ampulheta.json";
import familia from "../public/marca/lottie/4-familia-familia-abraco.json";
import cupom from "../public/marca/lottie/4-familia-cupom-desconto.json";
import carteira from "../public/marca/lottie/4-familia-carteira-dinheiro.json";
import moedas from "../public/marca/lottie/4-familia-moedas.json";
import fogosDourados from "../public/marca/lottie/6-revelacao-fogos-dourados.json";
import fogos from "../public/marca/lottie/6-revelacao-fogos.json";
import brilhos from "../public/marca/lottie/6-revelacao-brilhos.json";
import arvore from "../public/marca/lottie/6-revelacao-arvore-de-natal.json";
import sino from "../public/marca/lottie/6-revelacao-sino.json";
import presentes from "../public/marca/lottie/7-oferta-presentes.json";
import meias from "../public/marca/lottie/7-oferta-meias-de-natal.json";
import cartao from "../public/marca/lottie/7-oferta-cartao-credito.json";
import noelDanca from "../public/marca/lottie/7-oferta-papai-noel-dancando.json";
import coracoes from "../public/marca/lottie/8-direct-coracoes-subindo.json";
import joinha from "../public/marca/lottie/8-direct-joinha.json";
import curtida from "../public/marca/lottie/8-direct-curtida.json";
import noelPresente from "../public/marca/lottie/9-final-papai-noel-com-presente.json";
import arvoreNeve from "../public/marca/lottie/9-final-arvore-boneco-de-neve.json";

export const L = { caixaNatal, brilhoLuz, confete, neve, exame, olho, ampulhetaL, ampulheta, familia, cupom, carteira, moedas, fogosDourados, fogos, brilhos, arvore, sino, presentes, meias, cartao, noelDanca, coracoes, joinha, curtida, noelPresente, arvoreNeve } as unknown as Record<string, LottieAnimationData>;

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const BACK = Easing.out(Easing.back(1.6));
const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const pop = (t: number, a: number, d = 0.45) => interpolate(t, [a, a + d], [0, 1], { ...cl, easing: BACK });
const k = (t: number, a: number, d = 0.5) => interpolate(t, [a, a + d], [0, 1], { ...cl, easing: OUT });
const VO = 0.15;
const v = (s: number) => s + VO;

// Toca uma animação Lottie no tempo do roteiro.
// t e at estão no "tempo antigo"; a animação anda no tempo real da narração (velocidade natural).
// pre: mostra o 1º quadro parado antes de "at". hold: quadro em que congela no fim. loop: repete.
type LotProps = { a: LottieAnimationData; t: number; at: number; x: number; y: number; w: number; h?: number; rate?: number; loop?: boolean; hold?: number; pre?: boolean; until?: number; enter?: boolean; style?: React.CSSProperties; startFrame?: number };
export const Lot: React.FC<LotProps> = ({ a, t, at, x, y, w, h, rate = 1, loop, hold, pre, until = 1e9, enter = true, style, startFrame = 0 }) => {
  if (t < at && !pre) return null;
  if (t > until + 0.3) return null;
  const meta = a as unknown as { op: number; ip?: number; fr: number };
  const total = Math.floor(meta.op - (meta.ip ?? 0));
  const el = Math.max(0, newOf(t) - newOf(at));
  let f = startFrame + el * meta.fr * rate;
  f = loop ? f % total : Math.min(f, hold ?? total - 1);
  const dim = a as unknown as { w: number; h: number };
  const hh = h ?? (w * dim.h) / dim.w;
  const sc = (enter && !pre ? pop(t, at, 0.45) : 1) * (1 - k(t, until, 0.3));
  return (
    <div style={{ position: "absolute", left: x - w / 2, top: y - hh / 2, width: w, height: hh, transform: `scale(${sc.toFixed(3)})`, ...style }}>
      <Freeze frame={f}>
        <Lottie animationData={a} style={{ width: "100%", height: "100%" }} />
      </Freeze>
    </div>
  );
};

// ───────── efeitos por cena (por cima da cena, fora da área do texto) ─────────
export const OPEN_AT = 3.3;
export const FxVitrine: React.FC<{ t: number }> = ({ t }) => (
  <>
    <Lot a={L.confete} t={t} at={OPEN_AT} x={720} y={1080} w={900} enter={false} until={v(3.97) - 0.1} />
    <Lot a={L.fogosDourados} t={t} at={v(3.97)} x={540} y={1100} w={1000} enter={false} until={5.25} />
    <Lot a={L.neve} t={t} at={3.0} x={540} y={1100} w={1500} loop enter={false} until={5.25} style={{ opacity: 0.7 }} />
  </>
);
export const FxJudge: React.FC<{ t: number }> = ({ t }) => <Lot a={L.olho} t={t} at={v(6.16)} x={150} y={1660} w={210} loop until={8.4} />;
export const FxMess: React.FC<{ t: number }> = ({ t }) => <Lot a={L.ampulhetaL} t={t} at={v(11.7)} x={930} y={1680} w={240} loop until={12.95} />;
export const FxRival: React.FC<{ t: number }> = ({ t }) => {
  const go = v(15.38) + 0.35;
  return (
    <>
      <Lot a={L.carteira} t={t} at={v(13.8)} x={170} y={1680} w={260} until={v(15.2)} />
      <Lot a={L.familia} t={t} at={v(15.95)} x={800} y={630} w={280} loop until={19.3} />
      <Lot a={L.confete} t={t} at={go} x={790} y={1100} w={800} enter={false} until={go + 1.6} />
      <Lot a={L.cupom} t={t} at={v(16.6)} x={930} y={1690} w={260} loop until={19.3} />
      <Lot a={L.moedas} t={t} at={v(16.96)} x={200} y={1680} w={300} loop until={19.3} />
    </>
  );
};
export const FxLost: React.FC<{ t: number }> = ({ t }) => (
  <>
    <Lot a={L.ampulheta} t={t} at={v(19.95)} x={540} y={1560} w={340} loop until={23.55} />
    <Lot a={L.neve} t={t} at={19.45} x={540} y={960} w={1900} loop enter={false} until={23.55} style={{ opacity: 0.55 }} />
  </>
);
export const FxRevealBack: React.FC<{ t: number }> = ({ t }) => (
  <Lot a={L.fogosDourados} t={t} at={v(23.73) - 0.02} x={540} y={430} w={1100} enter={false} loop until={26.95} />
);
export const FxReveal: React.FC<{ t: number }> = ({ t }) => {
  const hit = v(23.73) - 0.02;
  return (
    <>
      <Lot a={L.arvore} t={t} at={hit + 0.25} x={140} y={1330} w={300} hold={40} until={26.95} />
      <Lot a={L.arvore} t={t} at={hit + 0.35} x={940} y={1330} w={300} hold={40} until={26.95} />
      <Lot a={L.sino} t={t} at={hit + 0.5} x={975} y={250} w={190} loop until={26.95} />
      <Lot a={L.brilhos} t={t} at={hit} x={130} y={260} w={200} loop until={26.95} />
    </>
  );
};
export const FxDoes: React.FC<{ t: number }> = ({ t }) => {
  const b = v(28.3) - 0.12;
  const c = v(30.98) - 0.12;
  return (
    <>
      <Lot a={L.confete} t={t} at={28.2} x={540} y={1100} w={1000} enter={false} until={b - 0.05} />
      <Lot a={L.meias} t={t} at={27.4} x={150} y={1640} w={240} loop until={b - 0.05} />
      <Lot a={L.noelDanca} t={t} at={b + 0.2} x={170} y={1745} w={290} loop until={c - 0.05} />
      <Lot a={L.presentes} t={t} at={b + 0.4} x={870} y={1740} w={340} loop until={c - 0.05} />
      <Lot a={L.cartao} t={t} at={c + 0.3} x={175} y={1640} w={300} loop until={33.3} />
      <Lot a={L.confete} t={t} at={v(32.61)} x={540} y={700} w={900} enter={false} until={33.3} />
    </>
  );
};
export const FxHuman: React.FC<{ t: number }> = ({ t }) => (
  <>
    <Lot a={L.curtida} t={t} at={v(34.25)} x={930} y={300} w={170} until={39.05} loop />
    <Lot a={L.coracoes} t={t} at={v(34.4)} x={960} y={1500} w={260} loop enter={false} until={39.05} />
    <Lot a={L.joinha} t={t} at={v(37.58) + 0.2} x={150} y={1740} w={200} until={39.05} />
  </>
);
export const FxCta: React.FC<{ t: number }> = ({ t }) => (
  <>
    <Lot a={L.confete} t={t} at={v(39.18)} x={540} y={1150} w={1100} enter={false} />
    <Lot a={L.fogos} t={t} at={v(41.45)} x={540} y={760} w={900} enter={false} loop />
    <Lot a={L.noelPresente} t={t} at={39.6} x={200} y={1720} w={330} loop />
    <Lot a={L.arvoreNeve} t={t} at={39.8} x={880} y={1710} w={360} loop />
  </>
);
