import React from 'react';
import {Composition} from 'remotion';
import {E001, E001_DURACAO} from './E001';
import {PM2_FPS, PM2_FRAMES, PixelMediaV2} from './pixel-media/PixelMediaV2';

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="E001" component={E001} durationInFrames={E001_DURACAO} fps={30} width={1080} height={1080} />
    <Composition id="E001-Reels" component={E001} durationInFrames={E001_DURACAO} fps={30} width={1080} height={1920} />
    <Composition id="PixelMedia" component={PixelMediaV2} durationInFrames={PM2_FRAMES} fps={PM2_FPS} width={1080} height={1920} />
  </>
);
