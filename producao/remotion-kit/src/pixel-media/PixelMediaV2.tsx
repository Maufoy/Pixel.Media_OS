import React from "react";
import { Audio, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { PixelMediaScenes } from "./PixelMedia";
import { Som } from "./Som";
import NARRACAO from "./narracao.json";

// Versão narrada: cada cena dura o tempo da sua fala (narracao.json, gerado por
// ferramentas/gerar-narracao.py) e nunca menos que 85% do tempo original da cena.
// A tabela abaixo converte o tempo do vídeo no tempo de cena (o tempo dos k(t, ...) em PixelMedia.tsx).
export const PM2_FPS = 30;
const CORTES = [-0.25, 3.45, 7.98, 13.3, 18.2, 22.02, 25.0, 29.05, 34.3]; // trocas de cena (tempo de cena)
const FOLGA = 0.6; // respiro depois de cada fala
const ATRASO_FALA = 0.15; // a fala entra logo depois do corte

const dur = NARRACAO.duracoes as number[];
const JANELAS = CORTES.slice(0, -1).map((a, i) => {
  const cena = CORTES[i + 1] - a;
  return { a, cena, video: Math.max(dur[i] + ATRASO_FALA + FOLGA, cena * 0.85) };
});
const INICIO_VIDEO = JANELAS.reduce<number[]>((acc, j, i) => [...acc, i === 0 ? 0 : acc[i - 1] + JANELAS[i - 1].video], []);
export const PM2_FRAMES = Math.round((INICIO_VIDEO[JANELAS.length - 1] + JANELAS[JANELAS.length - 1].video) * PM2_FPS);

export const tempoDeCena = (f: number) => {
  const tv = f / PM2_FPS;
  let i = 0;
  while (i < JANELAS.length - 1 && tv >= INICIO_VIDEO[i + 1]) i++;
  const j = JANELAS[i];
  return j.a + ((tv - INICIO_VIDEO[i]) * j.cena) / j.video;
};

// trilha: entra suave, abaixa embaixo da voz e sobe no final
const VOL_TRILHA = 0.32, VOL_DUCK = 0.16;
const volumeTrilha = (f: number) => {
  const tv = f / PM2_FPS, fim = PM2_FRAMES / PM2_FPS;
  const fala = JANELAS.some((j, i) => {
    const a = INICIO_VIDEO[i] + ATRASO_FALA - 0.15, b = INICIO_VIDEO[i] + ATRASO_FALA + dur[i] + 0.1;
    return tv > a && tv < b;
  });
  const base = fala ? VOL_DUCK : VOL_TRILHA;
  const entra = interpolate(tv, [0, 1.2], [0, 1], { extrapolateRight: "clamp" });
  const sai = interpolate(tv, [fim - 1.5, fim], [1, 0], { extrapolateLeft: "clamp" });
  return base * entra * sai;
};

export const PixelMediaV2: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <>
      <PixelMediaScenes t={tempoDeCena(frame)} />
      <Audio src={staticFile("trilha/esperanca.wav")} volume={volumeTrilha} />
      {JANELAS.map((_, i) => (
        <Sequence key={i} from={Math.round((INICIO_VIDEO[i] + ATRASO_FALA) * PM2_FPS)} layout="none">
          <Audio src={staticFile(`narracao/cena-${i + 1}.wav`)} volume={1} />
        </Sequence>
      ))}
      <Som tempoDeCena={tempoDeCena} frames={PM2_FRAMES} />
    </>
  );
};
