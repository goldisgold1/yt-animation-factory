import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { CinemaTheme, HeroGpsSatellite3D, HeroSpacetimeWell3D } from './ThreeHeroAssets';
import { HeroOpticalAsset } from './OpticalHeroAssets';

// 9 frames = 3 non-blue luxury cinema palettes x 3 iconic hero scenes + frame 9 = Obsidian-Gold 3D GPS Satellite!
export const DizzyAssetShowcase: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const themes: CinemaTheme[] = ['gold', 'editorial', 'violet'];
  if (frame < 9) {
    const tIdx = Math.floor(frame / 3);
    const sIdx = frame % 3;
    const themeId = themes[tIdx];
    if (sIdx === 0) return <HeroSpacetimeWell3D width={width} height={height} frame={18} themeId={themeId} />;
    if (sIdx === 1) return <HeroOpticalAsset kind="elevator_mug" width={width} height={height} themeId={themeId} />;
    return <HeroOpticalAsset kind="nist_clocks" width={width} height={height} themeId={themeId} />;
  }
  const satTheme = themes[(frame - 9) % 3];
  return <HeroGpsSatellite3D width={width} height={height} frame={18} themeId={satTheme} />;
};
