/**
 * Shared 2D pieces for every shot type, copied from the approved DC-02 pilot (DC02_Pilot.tsx) so episodes match it:
 * lemon JetBrains Mono labels with a warm glow, Barlow Condensed titles wiping on at the top right, a plain white
 * credit line touching the top edge, the "Illustration" tag, the near-black 2D ground and the film grain.
 */
import React, { useEffect, useState } from 'react';
import { AbsoluteFill, continueRender, delayRender, interpolate } from 'remotion';
import '@fontsource/barlow-condensed/800.css';
import '@fontsource/jetbrains-mono/500.css';
import { GH, GW } from '../episodes/dc02_mercury/MercuryGlobe';
import { clamp, type ShotCtx } from './time';
import type { Common, LabelSpec, XY } from './types';

export const LEMON = '#E2EA2C';
export const MONO = '"JetBrains Mono"';
export const COND = '"Barlow Condensed"';
export const CREDIT_FONT = '"Segoe UI", "Open Sans", Arial, sans-serif';

export const useFonts = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all([document.fonts.load(`800 80px ${COND}`), document.fonts.load(`500 40px ${MONO}`)])
      .then(() => continueRender(handle))
      .catch(() => continueRender(handle));
  }, [handle]);
};

export const SvgDefs: React.FC = () => (
  <defs>
    <filter id="pgGlow" x="-20%" y="-40%" width="140%" height="180%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="3" result="b" />
      <feColorMatrix in="b" type="matrix" values="1 0 0 0 0.1  0 1 0 0 0.05  0 0 0.4 0 0  0 0 0 0.9 0" result="warm" />
      <feMerge><feMergeNode in="warm" /><feMergeNode in="SourceGraphic" /></feMerge>
    </filter>
    <filter id="pgShadow" x="-10%" y="-30%" width="120%" height="160%">
      <feDropShadow dx="0" dy="2" stdDeviation="4" floodColor="#000" floodOpacity="0.85" />
    </filter>
    {/* wide filter regions: the default 10% margin clips the blur of small glows into a visible square */}
    <filter id="pgSoft6" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="6" /></filter>
    <filter id="pgSoft14" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="14" /></filter>
  </defs>
);

export const Label: React.FC<{ x: number; y: number; text: string; t: number; size?: number; anchor?: 'start' | 'middle' | 'end'; box?: boolean }> = ({
  x: x0In, y: y0In, text, t, size = 40, anchor = 'start', box = false,
}) => {
  let x = x0In;
  let y = y0In;
  const w = text.length * size * 0.6 + 24;
  const x0 = anchor === 'start' ? -12 : anchor === 'middle' ? -w / 2 : -w + 12;
  // keep every key label inside the 96 px safe area (style sheet: at least 96 px from every edge, PDF section 11)
  const SAFE = 96;
  const left = x + x0;
  const dx = left < SAFE ? SAFE - left : left + w > GW - SAFE ? GW - SAFE - (left + w) : 0;
  const top = y - size * 0.95;
  const bottom = top + size * 1.3;
  const dy = top < SAFE ? SAFE - top : bottom > GH - SAFE ? GH - SAFE - bottom : 0;
  x += dx;
  y += dy;
  return (
    <g opacity={t} transform={`translate(${x}, ${y + (1 - t) * 10})`}>
      {box ? <rect x={x0} y={-size * 0.95} width={w} height={size * 1.3} rx={4} fill="rgba(0,0,0,0.62)" /> : null}
      <text x={0} y={0} textAnchor={anchor} fill={LEMON} fontFamily={MONO} fontWeight={500} fontSize={size} filter="url(#pgGlow)"
        stroke="#000" strokeWidth={4} style={{ paintOrder: 'stroke' }}>{text}</text>
    </g>
  );
};

export const Title: React.FC<{ text: string; t: number }> = ({ text, t }) => {
  const id = `tw${text.replace(/[^A-Za-z0-9]/g, '')}`;
  return (
    <>
      <clipPath id={id}><rect x={1824 - 760} y={0} width={760 * t} height={130} /></clipPath>
      <g clipPath={`url(#${id})`}>
        <text x={1824} y={78} textAnchor="end" fill={LEMON} fontFamily={COND} fontWeight={800} fontSize={82}
          stroke={LEMON} strokeWidth={1} style={{ paintOrder: 'stroke' }}>{text}</text>
      </g>
    </>
  );
};

export const Overlay: React.FC<{ children: React.ReactNode; opacity?: number }> = ({ children, opacity }) => (
  <svg width={GW} height={GH} viewBox={`0 0 ${GW} ${GH}`}
    style={{ position: 'absolute', inset: 0, ...(opacity !== undefined && opacity < 1 ? { opacity } : {}) }}>
    <SvgDefs />
    {children}
  </svg>
);

export const Credit: React.FC<{ text: string; opacity?: number; left?: boolean }> = ({ text, opacity, left }) => (
  <svg width={GW} height={GH} style={{ position: 'absolute', inset: 0, ...(opacity !== undefined && opacity < 1 ? { opacity } : {}) }}>
    {/* with a title at the top right, the credit moves to the top left so the two never collide (stills check, 2026-12-18) */}
    <text x={left ? 96 : GW / 2} y={44} textAnchor={left ? 'start' : 'middle'} fill="#FFFFFF" fontFamily={CREDIT_FONT} fontSize={29} stroke="rgba(0,0,0,0.72)" strokeWidth={6} strokeLinejoin="round" paintOrder="stroke">{text}</text>
  </svg>
);

export const IllustrationTag: React.FC = () => (
  <svg width={GW} height={GH} style={{ position: 'absolute', inset: 0 }}>
    <text x={GW - 96} y={GH - 60} textAnchor="end" fill="rgba(255,255,255,0.8)" fontFamily={CREDIT_FONT} fontSize={26} stroke="rgba(0,0,0,0.72)" strokeWidth={6} strokeLinejoin="round" paintOrder="stroke">Illustration</text>
  </svg>
);

export const Ground2D: React.FC = () => (
  <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 40% 70%, #08080B 0%, #050507 45%, #020203 100%)' }} />
);

/** A faint moving grain over the frame (hides banding in soft glows). Seeded by the frame number. */
export const Grain: React.FC<{ frame: number; opacity?: number }> = ({ frame, opacity = 0.05 }) => (
  <svg width={GW} height={GH} style={{ position: 'absolute', inset: 0, mixBlendMode: 'overlay', opacity, pointerEvents: 'none' }}>
    <filter id="pgGrain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={1} seed={frame % 97} />
      <feColorMatrix type="saturate" values="0" />
    </filter>
    <rect width={GW} height={GH} filter="url(#pgGrain)" />
  </svg>
);

/** Label opacity: pop in at `at`, fade out from `outAt`. */
export const labelT = (ctx: ShotCtx, l: Pick<LabelSpec, 'at' | 'dur' | 'outAt' | 'outDur'>): number => {
  const p = ctx.pop(l.at, l.dur);
  if (l.outAt === undefined) return p;
  const o = ctx.T(l.outAt);
  return p * interpolate(ctx.t, [o, o + (l.outDur ?? 0.3)], [1, 0], clamp);
};

/** Labels (with optional pointer lines) as SVG children; `mapPoint` moves pointer ends with a pushed picture. */
export const LabelItems: React.FC<{ ctx: ShotCtx; labels: LabelSpec[]; mapPoint?: (p: XY) => XY }> = ({ ctx, labels, mapPoint }) => (
  <>
    {labels.map((l, i) => {
      const t = labelT(ctx, l);
      const to = l.pointer ? (mapPoint ? mapPoint(l.pointer.to) : l.pointer.to) : null;
      return (
        <React.Fragment key={i}>
          {l.pointer && to ? (
            <g opacity={t}>
              {l.pointer.ring ? (
                // a reticle: the line stops at a ring drawn around `to`, so a tiny subject stays visible
                (() => {
                  const ring = l.pointer.ring;
                  const dx = l.pointer.from[0] - to[0];
                  const dy = l.pointer.from[1] - to[1];
                  const d = Math.max(1e-6, Math.hypot(dx, dy));
                  return (
                    <>
                      <line x1={l.pointer.from[0]} y1={l.pointer.from[1]} x2={to[0] + (dx / d) * ring} y2={to[1] + (dy / d) * ring} stroke={LEMON} strokeWidth={3} filter="url(#pgGlow)" />
                      <circle cx={to[0]} cy={to[1]} r={ring} fill="none" stroke={LEMON} strokeWidth={4} filter="url(#pgGlow)" />
                    </>
                  );
                })()
              ) : (
                <>
                  <line x1={l.pointer.from[0]} y1={l.pointer.from[1]} x2={to[0]} y2={to[1]} stroke={LEMON} strokeWidth={3} filter="url(#pgGlow)" />
                  <circle cx={to[0]} cy={to[1]} r={7} fill={LEMON} />
                </>
              )}
            </g>
          ) : null}
          <Label x={l.x} y={l.y} text={l.text} t={t} size={l.size} anchor={l.anchor} box={l.box} />
        </React.Fragment>
      );
    })}
  </>
);

/** The common top layers of any shot: labels, title, bottom note, then the credit line and the tag. Credit, note and tag
 * carry a dark outline (chunk check 2026-12-18: thin white text over bright craters was unreadable). */
export const Decor: React.FC<{ ctx: ShotCtx; spec: Common; mapPoint?: (p: XY) => XY; tag?: boolean }> = ({ ctx, spec, mapPoint, tag }) => {
  const has = (spec.labels && spec.labels.length) || spec.title || spec.note;
  return (
    <>
      {has && (ctx.labelAlpha ?? 1) > 0 ? (
        <Overlay opacity={ctx.labelAlpha}>
          {spec.labels ? <LabelItems ctx={ctx} labels={spec.labels} mapPoint={mapPoint} /> : null}
          {spec.title ? <Title text={spec.title.text} t={ctx.pop(spec.title.at)} /> : null}
          {spec.note ? (
            <text x={GW / 2} y={GH - 70} textAnchor="middle" fill="rgba(255,255,255,0.88)" fontFamily={CREDIT_FONT} fontSize={28} stroke="rgba(0,0,0,0.72)" strokeWidth={6} strokeLinejoin="round" paintOrder="stroke">{spec.note}</text>
          ) : null}
        </Overlay>
      ) : null}
      {spec.credit && (ctx.creditAlpha ?? 1) > 0 ? <Credit text={spec.credit} opacity={ctx.creditAlpha} left={!!spec.title} /> : null}
      {(tag ?? spec.tag) ? <IllustrationTag /> : null}
    </>
  );
};
