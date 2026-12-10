import React from "react";
import { useCurrentFrame } from "remotion";
import { PixelMediaScenes } from "./PixelMedia";
import { Som } from "./Som";
import MAPA from "./mapa-v2.json";

// Versão sem pausas (29,4 s): uma tabela converte o tempo novo no tempo das cenas
// (mapa-v2.json: [início novo, início antigo, duração]). Em cada corte o salto é
// distribuído nos 0,45 s antes dele, e a transição corre um pouco mais rápido.
export const PM2_FPS = 30;
const LEAD = 0.25;
export const PM2_FRAMES = Math.round(29.4 * PM2_FPS);
const M = MAPA as [number, number, number][];
const W1 = 0.45, W2 = 0.075;

export const novoParaAntigo = (t: number) => {
  for (let i = 1; i < M.length; i++) {
    const b = M[i][0];
    if (t >= b - W1 && t < b + W2) {
      const e = M[i - 1][1] + M[i - 1][2]; // fim do trecho anterior (tempo antigo)
      const J = M[i][1] - e;
      return e - W1 + (t - (b - W1)) * (W1 + W2 + J) / (W1 + W2);
    }
  }
  let seg = M[0];
  for (const s of M) if (t >= s[0]) seg = s;
  return seg[1] + (t - seg[0]);
};

const tempoDeCena = (f: number) => novoParaAntigo(f / PM2_FPS - LEAD);

export const PixelMediaV2: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <>
      <PixelMediaScenes t={tempoDeCena(frame)} />
      <Som tempoDeCena={tempoDeCena} frames={PM2_FRAMES} />
    </>
  );
};
