import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, continueRender, delayRender, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import L from './logos.json';

export const RED = '#df081a', YEL = '#f2ec1e', CHAR = '#414244', INK = '#0a0a0b', PAPER = '#f4f3ef';
const h = delayRender('font');
new FontFace('Archivo', `url(${staticFile('Archivo.ttf')})`, {weight: '100 900', stretch: '62% 125%'}).load()
  .then((f) => {document.fonts.add(f); continueRender(h);});

const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const ip = (f: number, a: number[], b: number[], e: (n: number) => number = (x) => x) => interpolate(f, a, b, {...cl, easing: e});
export const OUT = Easing.bezier(0.12, 0.9, 0.18, 1), INN = Easing.bezier(0.8, 0, 0.9, 0.3), IO = Easing.bezier(0.7, 0, 0.2, 1);
export const kick = (f: number, d = 6) => (f < 0 ? 0 : Math.exp(-f / d));

/** Path-traced plate + bloom + impact punch. `from` = first plate frame to show. */
export const Plate: React.FC<{id: string; from?: number; bloom?: number; punch?: number; zoom?: [number, number]; dur?: number; tint?: string; filter?: string; origin?: string}> =
({id, from = 0, bloom = 0.55, punch = 0, zoom = [1, 1], dur = 60, filter = '', origin = '50% 45%'}) => {
  const f = useCurrentFrame();
  const k = punch * kick(f, 5), s = ip(f, [0, dur], zoom) * (1 + k);
  const src = staticFile(`plates/${id}.mp4`);
  const st: React.CSSProperties = {position: 'absolute', width: 1080, height: 1920, objectFit: 'cover'};
  return (
    <AbsoluteFill style={{transform: `scale(${s}) translate(${k * 60 * Math.sin(f * 2.7)}px,${k * 60 * Math.cos(f * 3.3)}px)`, transformOrigin: origin, filter}}>
      <OffthreadVideo muted src={src} trimBefore={from} style={st} />
      {bloom > 0 && <OffthreadVideo muted src={src} trimBefore={from} style={{...st, filter: 'brightness(.95) contrast(1.6) blur(26px)', mixBlendMode: 'screen', opacity: bloom}} />}
    </AbsoluteFill>
  );
};

/** Masked kinetic line. Animates Archivo's width axis as it lands, so the type itself accelerates and settles. */
export const Line: React.FC<{t: string; at?: number; out?: number; size: number; wght?: number; wdth?: [number, number]; color?: string; track?: [number, number]; stagger?: number; style?: React.CSSProperties; by?: 'char' | 'word'}> =
({t, at = 0, out = 9999, size, wght = 850, wdth = [70, 125], color = '#fff', track = [0.02, -0.02], stagger = 1.1, style, by = 'char'}) => {
  const f = useCurrentFrame() - at;
  if (f < -1 || f > out - at + 14) return null;
  const parts = by === 'char' ? [...t] : t.split(/(?= )/);
  const w = ip(f, [0, 26], wdth, OUT), ls = ip(f, [0, 60], track, OUT), o = out - at;
  return (
    <div style={{fontFamily: 'Archivo', fontSize: size, lineHeight: 0.98, whiteSpace: 'pre', color, letterSpacing: `${ls}em`, fontVariationSettings: `"wdth" ${w}, "wght" ${wght}`, ...style}}>
      {parts.map((c, i) => {
        const a = ip(f - i * stagger, [0, 15], [0, 1], OUT), b = ip(f - o - i * 0.35, [0, 9], [0, 1], INN);
        return (
          <span key={i} style={{display: 'inline-block', overflow: 'clip', overflowClipMargin: '0.04em', paddingBottom: '0.03em'}}>
            <span style={{display: 'inline-block', transform: `translateY(${(1 - a) * 108 - b * 108}%) skewX(${(1 - a) * -14}deg)`, filter: a < 0.96 ? `blur(${(1 - a) * 5}px)` : undefined}}>{c}</span>
          </span>
        );
      })}
    </div>
  );
};

export const Flash: React.FC<{at?: number; color?: string; d?: number; o?: number}> = ({at = 0, color = '#fff', d = 5, o = 1}) => {
  const k = kick(useCurrentFrame() - at, d) * o;
  return k < 0.01 ? null : <AbsoluteFill style={{background: color, opacity: k, mixBlendMode: 'screen'}} />;
};
export const Streak: React.FC<{at?: number; y?: number; color?: string; d?: number}> = ({at = 0, y = 800, color = RED, d = 9}) => {
  const f = useCurrentFrame() - at, k = kick(f, d);
  if (k < 0.01) return null;
  return <div style={{position: 'absolute', left: -400, width: 1880, top: y - 70, height: 140, opacity: k, mixBlendMode: 'screen', transform: `scaleX(${0.5 + 0.8 * (1 - k)}) scaleY(${0.35 + k})`,
    background: `radial-gradient(50% 6% at 50% 50%, #fff, ${color} 45%, transparent 100%), radial-gradient(50% 50% at 50% 50%, ${color}99, transparent 70%)`}} />;
};
/** Deterministic drifting dust / embers with depth-of-field. */
export const Dust: React.FC<{n?: number; color?: string; seed?: string; speed?: number; o?: number; burst?: number}> = ({n = 46, color = '#fff', seed = 'd', speed = 1, o = 0.7, burst}) => {
  const f = useCurrentFrame();
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', mixBlendMode: 'screen', opacity: o}}>
      <defs><radialGradient id={'g' + seed}><stop offset="0" stopColor={color} /><stop offset=".35" stopColor={color} stopOpacity=".55" /><stop offset="1" stopColor={color} stopOpacity="0" /></radialGradient></defs>
      {Array.from({length: n}, (_, i) => {
        const r = (k: string) => random(`${seed}${k}${i}`), z = r('z') ** 3, sz = 2.5 + z * 34;
        let x = r('x') * 1200 - 60 + Math.sin(f * 0.02 + i) * 26 * (1 + z * 3), y = (((r('y') * 2100 - f * speed * (0.5 + z * 5)) % 2100) + 2100) % 2100 - 90;
        if (burst !== undefined) {const e = 1 - Math.exp(-Math.max(0, f - burst) / 11), a = r('a') * 6.28, d = (180 + r('d') * 1100) * e; x = 540 + Math.cos(a) * d; y = 860 + Math.sin(a) * d * 1.1 - e * 60 + (f - burst) * 1.2;}
        return <circle key={i} cx={x} cy={y} r={sz} fill={`url(#g${seed})`} opacity={(0.25 + 0.75 * Math.abs(Math.sin(f * 0.05 * (1 + r('b')) + i))) * (z > 0.5 ? 0.35 : 1) * (burst !== undefined ? ip(f - burst, [0, 2, 40], [0, 1, 0]) : 1)} />;
      })}
    </svg>
  );
};
export const Finish: React.FC = () => {
  const f = useCurrentFrame();
  const v = Math.min(1, ip(f, [1000, 1012], [1, 0.12]) + ip(f, [1198, 1202], [0, 1])) * ip(f, [1550, 1562], [1, 0]);
  return (<>
    <AbsoluteFill style={{opacity: v, background: 'radial-gradient(75% 62% at 50% 47%, transparent 55%, rgba(0,0,0,.42) 100%)'}} />
    <AbsoluteFill style={{backgroundImage: `url(${staticFile(`img/grain${f % 3}.png`)})`, backgroundPosition: `${(f * 173) % 512}px ${(f * 311) % 512}px`, mixBlendMode: 'overlay', opacity: 0.20}} />
  </>);
};
// Smooth-stepped scrim. 'up' darkens towards the bottom and holds to the frame edge, 'down' towards the top.
export const Shade: React.FC<{y: [number, number]; o?: number; c?: string; dir?: 'up' | 'down'}> = ({y, o = 0.85, c = '0,0,0', dir = 'up'}) => {
  const up = dir === 'up';
  const stops = Array.from({length: 9}, (_, i) => {const t = i / 8; const a = t * t * (3 - 2 * t) * o; const px = t * (y[1] - y[0]); return `rgba(${c},${a.toFixed(4)}) ${px.toFixed(1)}px`;});
  return <div style={{position: 'absolute', left: 0, right: 0, top: up ? y[0] : 0, height: up ? 1920 - y[0] : y[1], background: `linear-gradient(${up ? 'to bottom' : 'to top'}, ${stops.join(', ')})`}} />;
};
export const LogoGS: React.FC<{w: number; text?: string; sweep?: number}> = ({w, text = '#fff', sweep = -1}) => (
  <svg viewBox="28 76 391 264" width={w} style={{display: 'block', overflow: 'visible'}}>
    <defs><linearGradient id="gs" gradientUnits="userSpaceOnUse" x1={sweep * 460 - 90} x2={sweep * 460 + 60} y1="0" y2="70"><stop offset="0" stopColor="#fff" stopOpacity="0" /><stop offset=".5" stopColor="#fff" stopOpacity=".75" /><stop offset="1" stopColor="#fff" stopOpacity="0" /></linearGradient></defs>
    <path d={L.gRed} fill={RED} fillRule="evenodd" /><path d={L.gRed} fill="url(#gs)" fillRule="evenodd" /><path d={L.gText} fill={text} />
  </svg>
);
export const LogoDO: React.FC<{w: number; sweep?: number}> = ({w, sweep = -1}) => {
  const [x0, y0, x1, y1] = L.dLabel;
  return (
    <svg viewBox="200 200 824 735" width={w} style={{display: 'block', overflow: 'visible'}}>
      <defs><linearGradient id="do" gradientUnits="userSpaceOnUse" x1={sweep * 1300 - 100} x2={sweep * 1300 + 120} y1="0" y2="120"><stop offset="0" stopColor="#fff" stopOpacity="0" /><stop offset=".5" stopColor="#fff" stopOpacity=".7" /><stop offset="1" stopColor="#fff" stopOpacity="0" /></linearGradient></defs>
      <path d={L.dO} fill={YEL} fillRule="evenodd" /><path d={L.dD} fill={CHAR} fillRule="evenodd" /><path d={L.dO + L.dD} fill="url(#do)" fillRule="evenodd" /><path d={L.dPill} fill="#fff" />
      <rect x={x0} y={y0} width={x1 - x0} height={y1 - y0} rx={4} fill={CHAR} /><path d={L.dText} fill="#fff" fillRule="evenodd" />
    </svg>
  );
};
export const Pic: React.FC<{src: string; style?: React.CSSProperties}> = ({src, style}) => <Img src={staticFile(src)} style={{position: 'absolute', ...style}} />;
