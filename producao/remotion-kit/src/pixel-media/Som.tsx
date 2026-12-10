import React, { useMemo } from "react";
import { Audio, Sequence, staticFile, useVideoConfig } from "remotion";

// Efeitos sonoros do motion da Pixel Media. Cada evento está no tempo de CENA (o mesmo dos
// k(t, ...) em PixelMedia.tsx); o componente acha o quadro do vídeo em que aquele tempo acontece.
// Os arquivos ficam em public/sfx/ (gerados por ferramentas/gerar-sfx.mjs; troque por outros
// com o mesmo nome se quiser).
type Ev = [t: number, som: string, vol?: number];
const VOL_SFX = 0.7; // todos os efeitos juntos, abaixo da narração

const T2 = 3.45, T3 = 7.98, T4 = 13.3, T5 = 18.2, T6 = 22.02, T7 = 25.0, T8 = 29.05;
const MSG_LEN = 19;

const EVENTOS: Ev[] = [
  // cena 1 · celular, gravação, trava
  [-0.25, "whoosh", 0.7],
  [0, "tick", 0.5], [0.24, "tick", 0.4], [0.54, "tick", 0.5], [0.8, "tick", 0.4],
  ...[0, 1, 2, 3, 4].map((i): Ev => [0.35 + i * 0.2, "tap", 0.55]),
  [2.2, "tick", 0.5], [2.42, "erro", 0.6], [2.55, "pop-grave", 0.8], [2.84, "pop", 0.75],
  // cena 2 · marca e vídeo pronto
  [T2 - 0.05, "whoosh-grande", 0.85], [T2 + 0.05, "hit", 0.8], [3.6, "brilho", 0.55], [4.3, "swish", 0.6],
  [4.75, "whoosh", 0.5], [5.12, "whoosh", 0.6], [5.88, "tick", 0.5], [5.98, "tick", 0.4], [6.7, "pop", 0.8],
  // cena 3 · 5 vídeos, 3 dias, sem câmera
  [T3 - 0.05, "swish", 0.8], [8.38, "catraca", 0.6], [8.38, "tick", 0.4], [8.72, "pop", 0.75],
  [9.6, "catraca", 0.6], [9.6, "tick", 0.4], [10.02, "pop", 0.75],
  [10.95, "swish", 0.5], [11.04, "tick", 0.5], [11.1, "whoosh", 0.6],
  [11.98, "tick", 0.5], [12.3, "tick", 0.4], [12.75, "risco", 0.7], [12.82, "pop", 0.7], [12.95, "risco", 0.7],
  // cena 4 · para quem
  [T4 - 0.05, "whoosh-grande", 0.75], [T4 + 0.1, "hit", 0.6], [13.62, "tick", 0.5], [14.1, "tick", 0.4],
  ...[14.42, 15.16, 16.18, 17.02, 17.76].flatMap((a): Ev[] => [[a, "pop", 0.7], [a + 0.12, "tick", 0.35]]),
  // cena 5 · postar, anunciar, aparecer
  [T5 - 0.05, "whoosh", 0.8], [18.5, "tick", 0.5], [19.18, "tick", 0.4], [19.5, "pop-grave", 0.8],
  [19.62, "swish", 0.5], [20.36, "swish", 0.6], [20.36, "pop", 0.5], [21.48, "swish", 0.6], [21.48, "pop", 0.5],
  // cena 6 · preço
  [T6 - 0.05, "whoosh-grande", 0.8], [T6 + 0.05, "hit", 0.7], [22.46, "tick", 0.5], [22.7, "tick", 0.5], [22.96, "tick", 0.5],
  [23.4, "pop", 0.75], [23.78, "pop-grave", 0.7], [24.18, "contador", 0.75], [24.7, "sino", 0.6],
  // cena 7 · WhatsApp
  [T7 - 0.2, "subida", 0.55], [T7, "whoosh-grande", 0.7], [25.4, "tick", 0.5], [25.45, "whoosh", 0.5],
  [26.08, "tick", 0.4], [26.2, "tick", 0.4], [26.4, "pop", 0.7],
  ...Array.from({ length: MSG_LEN }, (_, i): Ev => [26.78 + (i * 1.82) / MSG_LEN, `tecla-${(i % 3) + 1}`, 0.45]),
  [28.3, "swish", 0.35], [28.92, "clique", 0.8], [28.95, "enviar", 0.7],
  // cena 8 · marca e chamada
  [T8 - 0.6, "subida", 0.6], [T8 - 0.05, "impacto", 0.95], [29.2, "brilho", 0.6], [29.6, "whoosh", 0.6],
  [30.9, "tick", 0.5], [31.3, "tick", 0.5], [31.58, "pop", 0.8], [32.4, "notificacao", 0.7], [32.7, "tick", 0.4],
];

export const Som: React.FC<{ tempoDeCena: (frame: number) => number; frames: number }> = ({ tempoDeCena, frames }) => {
  const { fps } = useVideoConfig();
  const lista = useMemo(() => {
    const ts = Array.from({ length: frames }, (_, f) => tempoDeCena(f));
    return EVENTOS.flatMap(([t, som, vol = 0.6], i) => {
      const f = ts.findIndex((x) => x >= t);
      return f < 0 ? [] : [{ f, som, vol, key: i }];
    });
  }, [tempoDeCena, frames]);
  return (
    <>
      {lista.map(({ f, som, vol, key }) => (
        <Sequence key={key} from={f} durationInFrames={Math.round(1.5 * fps)} layout="none">
          <Audio src={staticFile(`sfx/${som}.wav`)} volume={vol * VOL_SFX} />
        </Sequence>
      ))}
    </>
  );
};
