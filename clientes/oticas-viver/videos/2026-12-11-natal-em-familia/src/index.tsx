import React from "react";
import { Composition, registerRoot } from "remotion";
import { VV_FPS, VV_FRAMES, ViverNatal } from "./ViverNatal";

const Root: React.FC = () => (
  <>
    <Composition id="ViverNatalEmFamilia" component={ViverNatal} durationInFrames={VV_FRAMES} fps={VV_FPS} width={1080} height={1920} />
  </>
);
registerRoot(Root);
