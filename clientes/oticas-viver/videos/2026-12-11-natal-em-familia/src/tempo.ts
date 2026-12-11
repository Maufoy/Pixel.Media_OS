import MAPA from "./mapa-voz.json";

// mapa-voz.json liga o tempo de cada palavra no código (0–45 s, "tempo antigo") ao tempo falado na narração ("tempo novo")
const ANCH = MAPA.anchors as [number, number][];
export const DURACAO = MAPA.duration;
const interp = (x: number, a: 0 | 1, b: 0 | 1) => {
  if (x <= ANCH[0][a]) return ANCH[0][b];
  for (let i = 1; i < ANCH.length; i++) {
    const p = ANCH[i - 1];
    const q = ANCH[i];
    if (x <= q[a]) return p[b] + ((x - p[a]) / (q[a] - p[a])) * (q[b] - p[b]);
  }
  return ANCH[ANCH.length - 1][b];
};
export const oldOf = (n: number) => interp(n, 1, 0);
export const newOf = (o: number) => interp(o, 0, 1);
