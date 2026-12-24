import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {CHAR, Dust, Finish, Flash, INK, INN, IO, Line, LogoDO, LogoGS, OUT, PAPER, Pic, Plate, RED, Shade, Streak, YEL, ip, kick} from './lib';

const S = (s: number) => Math.round(s * 30);
const Shot: React.FC<{a: number; b: number; n: string; children: React.ReactNode}> = ({a, b, n, children}) => (
  <Sequence from={S(a)} durationInFrames={S(b) - S(a)} name={n}><AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>{children}</AbsoluteFill></Sequence>
);
const At: React.FC<{y: number; x?: number; align?: 'left' | 'center'; children: React.ReactNode}> = ({y, x = 84, align = 'left', children}) => (
  <div style={{position: 'absolute', top: y, left: align === 'center' ? 0 : x, right: align === 'center' ? 0 : undefined, display: 'flex', flexDirection: 'column', alignItems: align === 'center' ? 'center' : 'flex-start'}}>{children}</div>
);

const Storefront: React.FC = () => {
  const f = useCurrentFrame();
  const flick = f < 2 ? 0 : f < 5 ? 0.75 : f < 7 ? 0.05 : f < 9 ? 0.9 : f < 13 ? 0.18 : 1;
  const room = ip(f, [13, 30], [0, 1], OUT), s = ip(f, [0, 75], [0.945, 0.99], (t) => t * t * (3 - 2 * t)), W = 1390, H = W * 760 / 784;
  const img = (st: React.CSSProperties) => <Pic src="img/gs_front.jpg" style={{width: W, height: H, left: 0, top: 0, ...st}} />;
  // sign band polygon, in % of the crop
  const sign = 'polygon(0% 0%, 100% 6%, 100% 22%, 0% 13.5%)';
  return (<>
    <AbsoluteFill style={{perspective: 1500}}>
      <div style={{position: 'absolute', left: -4, top: 390, width: W, height: H, transformOrigin: '0% 30%', transform: `translateX(${ip(f, [0, 75], [0, -14], IO)}px) scale(${s * 0.80}) rotateY(${ip(f, [0, 75], [-9, 0], OUT)}deg)`}}>
        {img({filter: `brightness(${0.10 + 0.98 * room}) contrast(1.22) saturate(1.12)`})}
        {img({clipPath: sign, filter: `brightness(${0.12 + 1.0 * flick}) contrast(1.25) saturate(1.25)`})}
        {img({clipPath: sign, filter: 'brightness(1.1) contrast(1.9) blur(20px)', mixBlendMode: 'screen', opacity: flick * 0.85})}
        {img({filter: 'brightness(.8) contrast(1.9) blur(30px)', mixBlendMode: 'screen', opacity: room * 0.42})}
        <div style={{position: 'absolute', inset: -4, background: 'linear-gradient(to bottom, #000 0%, transparent 5%, transparent 80%, #000 100%)'}} />
        <div style={{position: 'absolute', inset: -4, background: 'linear-gradient(to right, transparent 96%, #000 100%)'}} />
      </div>
    </AbsoluteFill>
    <div style={{position: 'absolute', left: -200, top: 120, width: 1500, height: 700, background: `radial-gradient(50% 50% at 62% 50%, ${RED}66, transparent)`, mixBlendMode: 'screen', opacity: flick * 0.6}} />
    <Shade y={[0, 420]} o={1} dir="down" /><Shade y={[1180, 1500]} o={1} />
    <Streak at={15} y={520} /><Flash at={15} color={RED} o={0.35} d={6} />
    <At y={1330}><Line t="STEP INSIDE." at={20} out={66} size={108} /></At>
    <Dust n={34} seed="st" color="#ffd9d0" />
  </>);
};

const Window_: React.FC = () => {
  const f = useCurrentFrame(), W = 2250, H = W * 1243 / 1030, x = ip(f, [0, 60], [-330, -900], (t) => t * t * (3 - 2 * t));
  const im = (st: React.CSSProperties) => <Pic src="img/do_window.jpg" style={{width: W, height: H, left: x, top: 210, transform: `scale(${ip(f, [0, 60], [1.1, 1])})`, transformOrigin: `${540 - x}px 500px`, ...st}} />;
  return (<>
    <AbsoluteFill style={{background: '#0b0907'}}>{im({filter: 'contrast(1.14) saturate(1.08) brightness(1.04)'})}{im({filter: 'contrast(1.8) brightness(.8) blur(30px)', mixBlendMode: 'screen', opacity: 0.38})}</AbsoluteFill>
    <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: 214, background: '#0b0907'}} /><Shade y={[205, 520]} o={1} c="11,9,7" dir="down" /><Shade y={[1020, 1500]} o={0.94} c="11,9,7" />
    {/* moving glass highlight */}
    <div style={{position: 'absolute', top: 0, left: ip(f, [0, 60], [-500, 1300]), width: 260, height: 1500, maskImage: 'linear-gradient(#000 55%, transparent 88%)', transform: 'skewX(-18deg)', background: 'linear-gradient(90deg, transparent, rgba(255,240,205,.20), transparent)', mixBlendMode: 'screen'}} />
    <At y={1290}><Line t="THE CUT." at={5} out={55} size={148} wght={800} /></At>
  </>);
};

const Beat: React.FC<{id: string; from: number; flip?: boolean; zoom?: number}> = ({id, from, flip, zoom = 1.15}) => (
  <AbsoluteFill style={{transform: flip ? 'scaleX(-1)' : undefined}}><Plate id={id} from={from} punch={0.12} zoom={[zoom, zoom * 1.06]} dur={15} /></AbsoluteFill>
);

const Finale: React.FC = () => {
  const f = useCurrentFrame();
  const o = ip(f, [99, 121], [0, 1], IO);              // the two worlds part, revealing the address
  const split = ip(f, [0, 10], [0, 1], OUT), gap = 285 * o, mid = 960;
  const lg = ip(f, [2, 26], [1.35, 1], OUT) * ip(f, [26, 240], [1, 1.035]);
  const row = (d: number) => ip(f, [d, d + 16], [0, 1], OUT);
  return (<>
    <AbsoluteFill style={{background: INK}} />
    {/* centre band */}
    <div style={{position: 'absolute', left: 0, right: 0, top: mid - gap, height: gap * 2, overflow: 'hidden', background: '#101012'}}>
      <div style={{position: 'absolute', top: gap - 285, left: 0, right: 0, height: 570, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{opacity: row(110), fontFamily: 'Archivo', fontVariationSettings: '"wdth" 112, "wght" 600', fontSize: 36, letterSpacing: '.11em', color: '#fff', whiteSpace: 'pre', marginBottom: 34}}>GLOBAL SPORT<span style={{color: RED}}>  +  </span>DESIGNER OUTLET</div>
        <Line t="VISIT US TODAY" at={110} size={88} wght={880} stagger={0.8} track={[0.02, -0.025]} />
        <div style={{height: 5, width: 912 * row(118), margin: '34px 0 36px', background: `linear-gradient(90deg, ${RED} 50%, ${YEL} 50%)`}} />
        <Line t="AL NAEEM MALL" at={122} size={77} wght={640} stagger={0.6} track={[0.05, 0.01]} />
        <div style={{opacity: row(134), marginTop: 20, fontFamily: 'Archivo', fontVariationSettings: '"wdth" 112, "wght" 480', fontSize: 42, letterSpacing: '.115em', color: '#fff'}}>RAS AL KHAIMAH, UAE</div>
      </div>
    </div>
    {/* black world */}
    <div style={{position: 'absolute', left: 0, right: 0, top: -gap, height: mid, background: `radial-gradient(70% 55% at 50% 58%, #2a0507 0%, #0a0a0b 70%)`, overflow: 'hidden', transform: `translateY(${(1 - split) * -960}px)`}}>
      <div style={{position: 'absolute', left: '50%', top: 545 + gap * 0.42, transform: `translate(-50%,-50%) scale(${lg * (1 - 0.10 * o)})`}}><LogoGS w={690} sweep={ip(f, [22, 70], [-0.2, 1.3])} /></div>
      <Dust n={30} seed="fa" color="#ff8d80" o={0.55} speed={0.6} />
    </div>
    <div style={{position: 'absolute', left: 0, right: 0, top: mid - gap - 4, height: 6, background: RED, opacity: o, boxShadow: `0 0 40px ${RED}`}} />
    {/* white world */}
    <div style={{position: 'absolute', left: 0, right: 0, top: mid + gap, height: mid, background: 'radial-gradient(75% 60% at 50% 38%, #ffffff 0%, #ebe9e3 100%)', overflow: 'hidden', transform: `translateY(${(1 - split) * 960}px)`}}>
      <div style={{position: 'absolute', left: '50%', top: 415 - gap * 0.38, transform: `translate(-50%,-50%) scale(${lg * (1 - 0.13 * o)})`}}><LogoDO w={590} sweep={ip(f, [34, 84], [-0.2, 1.3])} /></div>
    </div>
    <div style={{position: 'absolute', left: 0, right: 0, top: mid + gap - 2, height: 6, background: YEL, opacity: o}} />
    <Flash color="#fff" o={0.9} d={4} /><Streak y={960} d={8} color={RED} />
    <AbsoluteFill style={{background: '#000', opacity: ip(f, [228, 239], [0, 1])}} />
  </>);
};

export const Commercial: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    <Shot a={0} b={5} n="A stillness">
      <Plate id="A" dur={150} zoom={[1, 1.03]} /><Shade y={[1120, 1500]} o={0.8} />
      <Dust n={50} seed="a" />
      <At y={1290}><Line t="EVERY MOVE" at={3} out={62} size={108} wdth={[62, 122]} /></At>
      <At y={1290}><Line t="BEGINS IN" at={70} out={138} size={84} wght={420} wdth={[100, 125]} track={[0.05, 0.02]} /><Line t="STILLNESS." at={76} out={140} size={124} wdth={[62, 122]} /></At>
      <Flash o={0.5} d={4} />
    </Shot>
    <Shot a={5} b={10} n="B impact">
      <Plate id="B" dur={150} bloom={0.6} /><Dust n={36} seed="b" o={0.45} speed={-2.2} />
      <Sequence from={90}><Flash color="#ff2a1a" o={0.95} d={4} /><Streak y={1150} d={13} /><Dust n={90} seed="bb" burst={0} color="#ff9a86" o={0.95} />
        <Shade y={[60, 640]} o={0.35} dir="down" />
        <At y={205}><Line t="BUILT FOR" at={14} out={54} size={92} wght={450} wdth={[90, 125]} track={[0.04, 0.0]} /><Line t="EVERY MOVE." at={18} out={54} size={103} wdth={[62, 122]} /></At></Sequence>
    </Shot>
    <Shot a={10} b={15} n="C Global Sport reveal">
      <Plate id="C" dur={150} bloom={0.7} /><Dust n={40} seed="c" color="#ff8a7a" /><Sequence from={60}><Flash color="#ff4030" o={0.8} d={4} /><Streak y={790} d={14} /><Dust n={80} seed="cb" burst={0} color="#ffb0a0" /></Sequence>
    </Shot>
    <Shot a={15} b={17.5} n="D storefront"><Storefront /></Shot>
    <Shot a={17.5} b={20} n="E last mile">
      <Plate id="E" dur={75} punch={0.08} /><Shade y={[1080, 1500]} o={0.6} /><Dust n={30} seed="e" speed={3} /><Flash o={0.35} d={3} />
      <At y={1250}><Line t="THE LAST" at={6} out={66} size={92} wght={450} wdth={[90, 125]} track={[0.04, 0]} /><Line t="MILE." at={10} out={68} size={210} wdth={[62, 125]} /></At>
    </Shot>
    <Shot a={20} b={22} n="E go again">
      <Plate id="E" from={75} dur={60} punch={0.1} /><Shade y={[1080, 1500]} o={0.6} /><Flash color={RED} o={0.6} d={4} />
      <At y={1250}><Line t="THEN GO" at={4} out={52} size={92} wght={450} wdth={[90, 125]} track={[0.04, 0]} /><Line t="AGAIN." at={8} out={54} size={186} wdth={[62, 125]} /></At>
    </Shot>
    <Shot a={22} b={30} n="F iconic brands">
      <Plate id="F" dur={240} bloom={0.5} />
      {[0, 1, 2, 3].map((i) => <Sequence key={i} from={i * 60} durationInFrames={60}><Flash color={i % 2 ? '#ff2a1a' : '#fff'} o={0.55} d={4} /><Streak y={930} d={10} color={i % 2 ? RED : '#dfe6ff'} /></Sequence>)}
      <Shade y={[180, 620]} o={0.96} dir="down" />
      <At y={250}><Line t="ICONIC BRANDS." at={6} out={228} size={60} wght={650} wdth={[80, 122]} track={[0.08, 0.02]} /></At>
    </Shot>
    <Shot a={30} b={34} n="G half the story">
      <Plate id="G" dur={120} bloom={0.45} />
      <At y={290}><Line t="PERFORMANCE" at={8} out={62} size={93} wdth={[62, 120]} /></At>
      <AbsoluteFill style={{mixBlendMode: 'difference'}}><At y={290}><Line t="MEETS" at={64} out={106} size={92} wght={450} wdth={[90, 125]} track={[0.04, 0]} /><Line t="STYLE." at={68} out={108} size={196} wdth={[62, 125]} /></At></AbsoluteFill>
      <GWhite />
    </Shot>
    <Shot a={34} b={36} n="H silk">
      <Plate id="H" dur={60} bloom={0.25} filter="contrast(1.12)" />
      <At y={760}><Line t="EXTRA" at={3} out={52} size={217} wght={300} wdth={[62, 125]} track={[0, -0.03]} /><Line t="ORDINARY" at={7} out={53} size={133} wght={860} wdth={[62, 122]} /><Line t="STYLE." at={12} out={54} size={223} wght={300} wdth={[62, 125]} track={[0, -0.03]} /></At>
      <Flash o={1} d={6} />
    </Shot>
    <Shot a={36} b={40} n="I Designer Outlet reveal">
      <AbsoluteFill style={{background: PAPER}} /><Plate id="I" dur={120} bloom={0.12} /><Sequence from={30}><Flash color="#fff" o={0.9} d={5} /><Streak y={760} color={YEL} d={9} /></Sequence><Flash o={0.9} d={4} />
    </Shot>
    <Shot a={40} b={42} n="J the cut"><Window_ /><Flash color="#ffe9b0" o={0.6} d={4} /></Shot>
    <Shot a={42} b={44} n="J the texture">
      <Plate id="H" from={60} dur={60} bloom={0.3} filter="contrast(1.12) saturate(1.05)" /><At y={1290}><Line t="THE TEXTURE." at={5} out={55} size={96} wght={800} color="#161514" /></At><Flash o={0.5} d={4} />
    </Shot>
    <Shot a={44} b={46} n="J the detail">
      <Plate id="J" dur={60} bloom={0.3} zoom={[1.04, 1]} /><Shade y={[1080, 1500]} o={0.75} /><At y={1290}><Line t="THE DETAIL." at={5} out={55} size={115} wght={800} /></At><Flash o={0.5} d={4} />
    </Shot>
    <Shot a={46} b={49} n="K convergence">
      <Plate id="K" dur={90} bloom={0.6} /><Dust n={44} seed="k" color="#ffe0b0" /><Sequence from={60}><Flash o={0.8} d={4} /><Streak y={880} d={14} color={YEL} /><Dust n={90} seed="kb" burst={0} color="#ffd08a" /></Sequence>
      <At y={1400}><Line t="TWO STORES." at={4} out={50} size={103} wdth={[62, 122]} /></At><At y={1400}><Line t="ONE" at={57} out={88} size={92} wght={450} wdth={[90, 125]} track={[0.04, 0]} /><Line t="DESTINATION." at={60} out={88} size={101} wdth={[62, 120]} /></At>
    </Shot>
    <Shot a={49} b={49.5} n="L1"><Beat id="B" from={91} /></Shot>
    <Shot a={49.5} b={50} n="L2"><Beat id="H" from={48} /></Shot>
    <Shot a={50} b={50.5} n="L3"><Beat id="E" from={20} flip /></Shot>
    <Shot a={50.5} b={51} n="L4"><Beat id="J" from={30} /></Shot>
    <Shot a={51} b={51.25} n="L5"><Beat id="F" from={124} zoom={1.3} /></Shot>
    <Shot a={51.25} b={51.7} n="L6"><Beat id="G" from={78} zoom={1.25} /></Shot>
    <Sequence from={S(49)} durationInFrames={S(51.7) - S(49)} name="L type">
      <AbsoluteFill><AbsoluteFill style={{background: 'radial-gradient(ellipse 760px 420px at 50% 47%, rgba(0,0,0,.62), rgba(0,0,0,.5) 45%, rgba(0,0,0,.12))'}} />
        <At y={690} align="center"><Line t="YOUR" at={1} out={42} size={238} wdth={[62, 125]} stagger={0.5} /></At>
        <At y={935} align="center"><Line t="STYLE." at={3} out={41} size={198} wdth={[62, 125]} stagger={0.5} /></At>
        <At y={690} align="center"><Line t="YOUR" at={45} size={238} wdth={[62, 125]} stagger={0.5} /></At>
        <At y={935} align="center"><Line t="MOVE." at={47} size={214} wdth={[62, 125]} stagger={0.5} /></At>
      </AbsoluteFill>
    </Sequence>
    <Shot a={51.7} b={52} n="silence"><Silence /></Shot>
    <Shot a={52} b={60} n="M finale"><Finale /></Shot>
    <Finish />
    <Audio src={staticFile('master.wav')} />
  </AbsoluteFill>
);
const GWhite: React.FC = () => <AbsoluteFill style={{background: '#fff', opacity: ip(useCurrentFrame(), [106, 119], [0, 1], INN)}} />;
const Silence: React.FC = () => {const f = useCurrentFrame(); return <div style={{position: 'absolute', top: 958, height: 4, left: 540 - ip(f, [1, 8], [0, 540], IO), width: 2 * ip(f, [1, 8], [0, 540], IO), background: `linear-gradient(90deg, ${RED} 50%, ${YEL} 50%)`}} />;};
void CHAR;
