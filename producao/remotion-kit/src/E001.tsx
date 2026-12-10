// Kit de Efeitos · Fábrica de Motion
// #001 · Contador de dinheiro (Números)
// Um valor sobe de 0 até o número final com desaceleração no fim, um rótulo entra embaixo e o brilho pulsa quando o número chega.
// Como usar: salve em src/, registre <Composition id="E001" component={E001} durationInFrames={150} fps={30} width={1080} height={1080} />.
// Edite as constantes abaixo (valor, prefixo, rótulo e cores).
import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont} from '@remotion/google-fonts/Montserrat';

const {fontFamily} = loadFont('normal', {weights: ['500', '800']});
const VALOR = 18000;
const PREFIXO = 'R$ ';
const ROTULO = 'faturados com motion';
const COR_A = '#B9ADFF', COR_B = '#FF8AC8', FUNDO = '#0A0A0C';
export const E001_DURACAO = 150;

const ease = Easing.bezier(0.16, 1, 0.3, 1);
const k = (f: number, a: number, b: number, de = 0, ate = 1) => interpolate(f, [a, b], [de, ate], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});

export const E001: React.FC = () => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  // 9:16 (Reels): sobe o bloco para o centro da zona segura (168px a 1330px de altura),
  // longe da legenda e dos botões do Instagram.
  const vertical = height > width;
  const centroY = vertical ? 749 : height / 2;
  const sobe = k(f, 8, 70);
  const valor = Math.round(VALOR * sobe);
  const chegou = k(f, 66, 80) * (1 - k(f, 80, 110));
  const rot = k(f, 55, 75);
  const sai = k(f, 135, 150); // volta ao começo para o loop
  return (
    <AbsoluteFill style={{background: `radial-gradient(${vertical ? '85% 40%' : '60% 50%'} at 50% ${vertical ? (centroY / height) * 100 : 45}%, rgba(97,66,240,${0.28 + 0.25 * chegou}), transparent 70%), ${FUNDO}`, alignItems: 'center', justifyContent: 'center', paddingBottom: height - 2 * centroY, opacity: 1 - sai}}>
      <div style={{fontFamily, fontWeight: 800, fontSize: 170, letterSpacing: -6, lineHeight: 1, scale: String(0.85 + 0.15 * k(f, 0, 20) + 0.05 * chegou),
        backgroundImage: `linear-gradient(90deg, ${COR_A}, ${COR_B})`, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', fontVariantNumeric: 'tabular-nums'}}>
        {PREFIXO}{valor.toLocaleString('pt-BR')}
      </div>
      <div style={{marginTop: 26, fontFamily, fontWeight: 500, fontSize: 52, color: '#D9D9E3', opacity: rot, translate: `0px ${(1 - rot) * 24}px`}}>{ROTULO}</div>
    </AbsoluteFill>
  );
};
