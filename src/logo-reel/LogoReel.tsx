import React from 'react';
import { AbsoluteFill, Audio, Easing, interpolate, spring, staticFile, useCurrentFrame } from 'remotion';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/inter/700.css';
import '@fontsource/inter/800.css';
import '@fontsource/instrument-serif/400-italic.css';
import '@fontsource/jetbrains-mono/400.css';
import '@fontsource/jetbrains-mono/700.css';
import T from './timing.json';
import { Girl, POSES, Pose } from './Girl';

export const LOGO_FPS = 30;
const fps = LOGO_FPS;
const TAIL = 1.3;
export const LOGO_FRAMES = Math.ceil((T.duration + TAIL) * fps);

const BG = '#F1EEE9';
const INK = '#1E1D1C';
const RED = '#E8452C';
const MUTED = '#A8A29A';
const LINE = '#262626';
const SANS = 'Inter, sans-serif';
const SERIF = '"Instrument Serif", serif';
const MONO = '"JetBrains Mono", monospace';

type Word = { w: string; accent: boolean; scene: number; s: number; e: number };
const WORDS = T.words as Word[];
const SCENES = T.scenes.map((sc, i) => {
  const ws = WORDS.filter((w) => w.scene === i);
  return { ...sc, words: ws, start: i === 0 ? 0 : ws[0].s - 0.2 };
});
const sceneEnd = (i: number) => (i + 1 < SCENES.length ? SCENES[i + 1].start : T.duration + TAIL);

// ---------- helpers ----------
const clamp = (x: number) => Math.max(0, Math.min(1, x));
const ramp = (t: number, a: number, b: number) => Easing.inOut(Easing.cubic)(clamp((t - a) / (b - a)));
const pop = (t: number, at: number, damping = 11) =>
  t < at ? 0 : spring({ frame: (t - at) * fps, fps, config: { damping, mass: 0.55, stiffness: 140 } });
const typed = (s: string, t: number, a: number, b: number) => s.slice(0, Math.round(s.length * clamp((t - a) / (b - a))));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

type SP = { t: number; w: number[]; dur: number };

// ---------- shared bits ----------
const Card: React.FC<{ style?: React.CSSProperties; children?: React.ReactNode }> = ({ style, children }) => (
  <div style={{ position: 'absolute', background: '#fff', border: `4px solid ${LINE}`, borderRadius: 26, boxShadow: '0 14px 0 rgba(30,29,28,0.07)', overflow: 'hidden', ...style }}>{children}</div>
);

const Glow: React.FC<{ x: number; y: number; r: number; o?: number }> = ({ x, y, r, o = 1 }) => (
  <div style={{ position: 'absolute', left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: '50%', opacity: o, background: 'radial-gradient(circle, rgba(232,69,44,0.55) 0%, rgba(232,69,44,0.18) 40%, rgba(232,69,44,0) 68%)' }} />
);

// Example brand mark (invented): violet disc with a spinning sparkle.
const Logo: React.FC<{ size: number; t: number; moving?: boolean; style?: React.CSSProperties }> = ({ size, t, moving = true, style }) => {
  const rot = moving ? t * 140 : 0;
  const pulse = moving ? 1 + Math.sin(t * 7) * 0.07 : 1;
  return (
    <div style={{ width: size, height: size, borderRadius: '50%', background: 'radial-gradient(circle at 35% 30%, #8F74FF, #5B3BE6 70%)', border: `${Math.max(3, size * 0.035)}px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center', boxSizing: 'border-box', position: 'relative', ...style }}>
      <svg width={size * 0.62} height={size * 0.62} viewBox="-50 -50 100 100" style={{ transform: `rotate(${rot}deg) scale(${pulse})` }}>
        <path d="M0 -44 C6 -10 10 -6 44 0 C10 6 6 10 0 44 C-6 10 -10 6 -44 0 C-10 -6 -6 -10 0 -44 Z" fill="#fff" />
        <circle cx={26} cy={-26} r={7} fill="#FFD84D" />
      </svg>
    </div>
  );
};

const Cursor: React.FC<{ x: number; y: number; press?: number }> = ({ x, y, press = 0 }) => (
  <svg width={60} height={70} viewBox="0 0 30 35" style={{ position: 'absolute', left: x, top: y, transform: `scale(${1 - press * 0.15})`, transformOrigin: '0 0', filter: 'drop-shadow(0 3px 2px rgba(0,0,0,0.2))' }}>
    <path d="M2 2 L2 27 L8.5 21 L13 31 L17.5 29 L13 19.5 L22 19.5 Z" fill="#fff" stroke={INK} strokeWidth={2.2} strokeLinejoin="round" />
  </svg>
);

const StepPill: React.FC<{ n: number; text: string; x: number; y: number; t: number }> = ({ n, text, x, y, t }) => {
  const k = pop(t, 0);
  return (
    <div style={{ position: 'absolute', left: x, top: y, display: 'flex', alignItems: 'center', gap: 16, transform: `scale(${k})`, transformOrigin: 'left center' }}>
      <div style={{ width: 54, height: 54, borderRadius: '50%', background: RED, color: '#fff', fontFamily: SANS, fontWeight: 800, fontSize: 30, display: 'flex', alignItems: 'center', justifyContent: 'center', border: `3px solid ${INK}` }}>{n}</div>
      <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 38, color: INK }}>{text}</div>
    </div>
  );
};

const MailIcon: React.FC<{ size?: number }> = ({ size = 44 }) => (
  <svg width={size} height={size * 0.75} viewBox="0 0 40 30">
    <rect x={2} y={2} width={36} height={26} rx={5} fill="#fff" stroke={RED} strokeWidth={4} />
    <path d="M4 6 L20 18 L36 6" stroke={RED} strokeWidth={4} fill="none" strokeLinejoin="round" />
  </svg>
);

const GoogleG: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size} viewBox="0 0 48 48">
    <path d="M44 24.5c0-1.5-.1-2.6-.4-3.8H24v7.2h11.3c-.5 2.8-2.1 5-4.6 6.6l7 5.4C41.8 36.1 44 30.8 44 24.5z" fill="#4285F4" />
    <path d="M24 45c5.7 0 10.5-1.9 14-5.1l-7-5.4c-1.9 1.3-4.3 2.1-7 2.1-5.4 0-9.9-3.6-11.5-8.5l-7.2 5.6C8.7 40.6 15.8 45 24 45z" fill="#34A853" />
    <path d="M12.5 28.1c-.4-1.3-.7-2.6-.7-4.1s.3-2.8.7-4.1l-7.2-5.6C3.8 17.3 3 20.6 3 24s.8 6.7 2.3 9.7l7.2-5.6z" fill="#FBBC05" />
    <path d="M24 11.4c3.1 0 5.8 1.1 8 3.1l6.2-6.2C34.5 4.9 29.7 3 24 3 15.8 3 8.7 7.4 5.3 14.3l7.2 5.6c1.6-4.9 6.1-8.5 11.5-8.5z" fill="#EA4335" />
  </svg>
);

const Sparkle: React.FC<{ size: number; color?: string }> = ({ size, color = '#7B61FF' }) => (
  <svg width={size} height={size} viewBox="-50 -50 100 100">
    <path d="M0 -46 C5 -8 8 -5 46 0 C8 5 5 8 0 46 C-5 8 -8 5 -46 0 C-8 -5 -5 -8 0 -46 Z" fill={color} />
  </svg>
);

// ---------- scenes ----------
const INBOX_ROWS = [
  { l: 'M', from: 'Morgan Supplies', sub: 'Invoice for November', time: '9:41' },
  { l: '', from: 'Office Team', sub: 'Notes from Monday', time: '9:38' },
  { l: '*', from: 'Your Business', sub: 'Your spring offer is here', time: '9:30' },
  { l: 'D', from: 'Dana W.', sub: 'Re: quick question', time: '9:12' },
  { l: '', from: 'Weekly Deals', sub: 'New arrivals this week', time: '8:57' },
  { l: 'K', from: 'K. Lopez', sub: 'Schedule change', time: '8:40' },
];

const Inbox: React.FC<{ t: number; hi: number; fadeOthers?: number }> = ({ t, hi, fadeOthers = 0 }) => (
  <>
    <div style={{ display: 'flex', alignItems: 'center', gap: 16, padding: '26px 30px', borderBottom: '3px solid #ECE8E2' }}>
      <MailIcon />
      <div style={{ flex: 1, fontFamily: SANS, fontSize: 30, color: MUTED, fontWeight: 500 }}>Search in mail</div>
      <div style={{ fontFamily: SANS, fontSize: 26, color: RED, fontWeight: 700, background: '#FDE6E1', padding: '6px 16px', borderRadius: 30 }}>6 new</div>
    </div>
    {INBOX_ROWS.map((r, i) => {
      const isLogo = r.l === '*';
      return (
        <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 22, padding: '17px 30px', borderBottom: '2px solid #F1EEE9', opacity: isLogo ? 1 : 1 - fadeOthers * 0.75, background: isLogo ? `rgba(232,69,44,${0.08 * hi})` : 'transparent', outline: isLogo && hi > 0 ? `${4 * hi}px solid ${RED}` : 'none', outlineOffset: -4, borderRadius: 12 }}>
          {isLogo ? (
            <Logo size={70} t={t} />
          ) : (
            <div style={{ width: 70, height: 70, borderRadius: '50%', background: r.l ? '#D9D4CC' : '#EFECE7', border: r.l ? 'none' : '3px solid #E3DED6', boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SANS, fontWeight: 700, fontSize: 30, color: '#6F6A63' }}>{r.l}</div>
          )}
          <div style={{ flex: 1 }}>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 32, color: INK }}>{r.from}</div>
            <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 25, color: '#8A847C', marginTop: 4 }}>{r.sub}</div>
          </div>
          <div style={{ fontFamily: SANS, fontSize: 24, color: MUTED, fontWeight: 500 }}>{r.time}</div>
        </div>
      );
    })}
  </>
);

const S_Inbox: React.FC<SP> = ({ t, w }) => {
  const k = pop(t, 0, 14);
  const b = pop(t, w[4]);
  const hi = ramp(t, w[9] - 0.1, w[9] + 0.25);
  return (
    <>
      <Card style={{ left: 70, top: 470, width: 860, transform: `translateY(${(1 - k) * 80}px) rotate(${(1 - k) * -3}deg)`, opacity: k }}>
        <Inbox t={t} hi={hi} />
      </Card>
      <div style={{ position: 'absolute', left: 90, top: 1330, transform: `scale(${b}) rotate(-4deg)`, transformOrigin: 'left top', background: '#fff', border: `4px solid ${INK}`, borderRadius: 24, padding: '14px 26px', fontFamily: SANS, fontWeight: 700, fontSize: 36, color: INK }}>
        {t < w[9] ? 'Which one?' : 'Saw it first?'}
      </div>
    </>
  );
};

const S_Logo: React.FC<SP> = ({ t, w }) => {
  const zoom = ramp(t, w[3], w[4] + 0.3);
  const glow = ramp(t, w[5], w[6] + 0.3);
  const ring = (t * 1.1) % 1;
  const cardO = 1 - zoom;
  const size = lerp(70, 330, zoom);
  const x = lerp(171, 450, zoom);
  const y = lerp(470 + 110 + 3 * 104 + 52, 820, zoom);
  return (
    <>
      <Card style={{ left: 70, top: 470, width: 860, opacity: cardO, transform: `scale(${1 - zoom * 0.1})` }}>
        <Inbox t={t} hi={1} fadeOthers={1} />
      </Card>
      <Glow x={x} y={y} r={size * 1.25} o={glow} />
      {[0, 0.5].map((d, i) => {
        const r = ((ring + d) % 1);
        return <div key={i} style={{ position: 'absolute', left: x - size / 2 - r * 90, top: y - size / 2 - r * 90, width: size + r * 180, height: size + r * 180, borderRadius: '50%', border: `3px solid ${RED}`, opacity: glow * (1 - r) * 0.7 }} />;
      })}
      <Logo size={size} t={t} style={{ position: 'absolute', left: x - size / 2, top: y - size / 2 }} />
      <div style={{ position: 'absolute', left: 0, width: 900, top: 1040, textAlign: 'center', fontFamily: MONO, fontSize: 24, color: MUTED, opacity: zoom }}>example logo</div>
    </>
  );
};

const S_Free: React.FC<SP> = ({ t, w }) => {
  const icons = [w[7] ?? 0.8, (w[7] ?? 0.8) + 0.15, (w[7] ?? 0.8) + 0.3];
  const tag = pop(t, w[9] - 0.1, 7);
  const swing = Math.sin(t * 5) * 6 * Math.exp(-(t - w[9]) * 1.2);
  return (
    <>
      <Glow x={450} y={780} r={420} />
      <Logo size={330} t={t + 3} style={{ position: 'absolute', left: 285, top: 615 }} />
      <div style={{ position: 'absolute', left: 0, width: 900, top: 965, textAlign: 'center', fontFamily: MONO, fontSize: 24, color: MUTED }}>example logo</div>
      <div style={{ position: 'absolute', left: 640, top: 520, transformOrigin: '50% -60px', transform: `translateY(${(1 - tag) * -300}px) rotate(${8 + swing}deg)`, opacity: tag > 0 ? 1 : 0 }}>
        <div style={{ position: 'absolute', left: 95, top: -70, width: 4, height: 72, background: INK }} />
        <div style={{ width: 200, background: RED, color: '#fff', border: `4px solid ${INK}`, clipPath: 'polygon(25% 0, 75% 0, 100% 18%, 100% 100%, 0 100%, 0 18%)', padding: '50px 0 26px', textAlign: 'center' }}>
          <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 52, letterSpacing: 1 }}>FREE</div>
          <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 40, marginTop: -6 }}>hack</div>
        </div>
        <div style={{ position: 'absolute', left: 86, top: 16, width: 22, height: 22, borderRadius: '50%', background: BG, border: `4px solid ${INK}` }} />
      </div>
      {['🧁', '✂️', '🔧'].map((e, i) => {
        const k = pop(t, icons[i]);
        return (
          <div key={i} style={{ position: 'absolute', left: 90 + i * 130, top: 1080, width: 110, height: 110, borderRadius: '50%', background: i === 0 ? '#FBD5DF' : '#E3DED6', border: `4px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 52, transform: `scale(${k})` }}>{e}</div>
        );
      })}
    </>
  );
};

const GRID_LETTERS = ['M', 'D', '', 'K', 'S', '', 'B', 'T', '', 'R', 'J', '', '*', 'A', '', 'P', '', 'L', 'C', ''];
const Grid: React.FC<{ t: number; fill: number; logo: number; eyes: number; eyeStart: number }> = ({ t, fill, logo, eyes, eyeStart }) => (
  <>
    {GRID_LETTERS.map((l, i) => {
      const cx = 140 + (i % 5) * 160;
      const cy = 690 + Math.floor(i / 5) * 150;
      const isLogo = l === '*';
      const lf = clamp(fill * 22 - ((i * 7) % 20));
      const eyeK = clamp((t - eyeStart - ((i * 3) % 8) * 0.05) * 5) * eyes;
      if (isLogo && logo > 0) return null;
      const dx = Math.sign(460 - cx) * 6;
      const dy = Math.sign(990 - cy) * 5;
      return (
        <div key={i} style={{ position: 'absolute', left: cx - 62, top: cy - 62, width: 124, height: 124 }}>
          {eyeK > 0.5 ? (
            <div style={{ display: 'flex', gap: 4, justifyContent: 'center', alignItems: 'center', height: '100%', transform: `scale(${0.6 + eyeK * 0.4})` }}>
              {[0, 1].map((e) => (
                <div key={e} style={{ width: 50, height: 58, borderRadius: '50%', background: '#fff', border: `4px solid ${INK}`, position: 'relative' }}>
                  <div style={{ position: 'absolute', left: 13 + dx, top: 17 + dy, width: 20, height: 20, borderRadius: '50%', background: INK }} />
                </div>
              ))}
            </div>
          ) : (
            <div style={{ width: '100%', height: '100%', borderRadius: '50%', boxSizing: 'border-box', border: l && lf > 0 && !isLogo ? 'none' : '4px dashed #D6D0C7', background: l && !isLogo ? `rgba(206,200,190,${lf})` : 'transparent', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SANS, fontWeight: 700, fontSize: 46, color: `rgba(110,104,96,${lf})` }}>{isLogo ? '' : l}</div>
          )}
        </div>
      );
    })}
    {logo > 0 && (
      <>
        <Glow x={460} y={990} r={210} o={logo} />
        <Logo size={130 * logo} t={t} style={{ position: 'absolute', left: 460 - 65 * logo, top: 990 - 65 * logo }} />
      </>
    )}
  </>
);

const InboxHeader: React.FC<{ t: number }> = ({ t }) => {
  const k = pop(t, 0, 14);
  return (
    <Card style={{ left: 70, top: 470, width: 860, height: 104, borderRadius: 60, display: 'flex', alignItems: 'center', gap: 18, padding: '0 36px', boxSizing: 'border-box', transform: `scaleX(${k})` }}>
      <MailIcon />
      <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 38, color: INK }}>Your customer's inbox</div>
    </Card>
  );
};

const S_Grid: React.FC<SP> = ({ t, w }) => (
  <>
    <InboxHeader t={t} />
    <div style={{ opacity: ramp(t, w[3], w[5]) }}>
      <Grid t={t} fill={ramp(t, w[6], w[8] + 0.2)} logo={0} eyes={0} eyeStart={99} />
    </div>
  </>
);

const S_Eyes: React.FC<SP> = ({ t, w }) => (
  <>
    <InboxHeader t={10} />
    <Grid t={t} fill={1} logo={pop(t, w[4] - 0.1, 9)} eyes={1} eyeStart={w[8]} />
  </>
);

const Envelope: React.FC<{ w: number; open?: number; seal?: boolean; t: number; letter?: string }> = ({ w: W, open = 0, seal, t, letter }) => {
  const H = W * 0.64;
  return (
    <div style={{ position: 'relative', width: W, height: H }}>
      {open > 0 && (
        <div style={{ position: 'absolute', left: W * 0.1, top: -open * H * 0.55, width: W * 0.8, height: H * 0.9, background: '#fff', border: `4px solid ${INK}`, borderRadius: 12, padding: 20, boxSizing: 'border-box' }}>
          <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: W * 0.07, color: RED }}>Spring offer!</div>
          <div style={{ height: 12, width: '80%', background: '#EAE6E0', borderRadius: 6, marginTop: 14 }} />
          <div style={{ height: 12, width: '60%', background: '#EAE6E0', borderRadius: 6, marginTop: 10 }} />
        </div>
      )}
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: 'absolute', overflow: 'visible' }}>
        <rect x={2} y={2} width={W - 4} height={H - 4} rx={14} fill={seal ? '#fff' : '#E6E1DA'} stroke={seal ? INK : '#C9C2B8'} strokeWidth={4} />
        <path d={`M6 ${H - 6} L${W / 2} ${H * 0.45} L${W - 6} ${H - 6}`} fill="none" stroke={seal ? INK : '#C9C2B8'} strokeWidth={4} strokeLinejoin="round" />
        <g transform={`translate(0 2) scale(1 ${1 - open * 2})`} style={{ transformOrigin: `0px 2px` }}>
          <path d={`M4 0 L${W / 2} ${H * 0.55} L${W - 4} 0 Z`} fill={seal ? '#fff' : '#E6E1DA'} stroke={seal ? INK : '#C9C2B8'} strokeWidth={4} strokeLinejoin="round" />
        </g>
      </svg>
      {seal && open < 0.3 && <Logo size={W * 0.24} t={t} style={{ position: 'absolute', left: W * 0.38, top: H * 0.38 }} />}
      {!seal && letter && <div style={{ position: 'absolute', left: W * 0.42, top: H * 0.5, width: W * 0.16, height: W * 0.16, borderRadius: '50%', background: '#D6D0C7', fontFamily: SANS, fontWeight: 700, fontSize: W * 0.08, color: '#8A847C', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{letter}</div>}
    </div>
  );
};

const S_Mail: React.FC<SP> = ({ t, w }) => {
  const others = [
    { x: 60, y: 520, r: -12, l: 'M' }, { x: 640, y: 480, r: 10, l: 'K' }, { x: 40, y: 900, r: 8, l: 'D' },
    { x: 690, y: 860, r: -9, l: 'S' }, { x: 120, y: 1150, r: -5, l: 'T' }, { x: 560, y: 1120, r: 12, l: 'B' },
  ];
  const hi = ramp(t, w[4] - 0.1, w[4] + 0.3);
  const open = ramp(t, w[10] - 0.1, w[10] + 0.4);
  const k = pop(t, 0, 12);
  return (
    <>
      {others.map((o, i) => {
        const kk = pop(t, i * 0.06);
        return (
          <div key={i} style={{ position: 'absolute', left: o.x, top: o.y + Math.sin(t * 2 + i) * 6, transform: `rotate(${o.r}deg) scale(${kk})`, opacity: 1 - hi * 0.35 }}>
            <Envelope w={230} t={t} letter={o.l} />
          </div>
        );
      })}
      <Glow x={460} y={860} r={360} o={hi} />
      <div style={{ position: 'absolute', left: 230, top: 720, transform: `scale(${k * (1 + hi * 0.12)})` }}>
        <Envelope w={460} seal t={t} open={open} />
      </div>
    </>
  );
};

const S_How: React.FC<SP> = ({ t }) => {
  const items = [
    { x: 90, y: 560, label: 'Gemini', el: <Sparkle size={110} /> },
    { x: 390, y: 760, label: 'GIF', el: <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 66, color: RED }}>GIF</div> },
    { x: 130, y: 990, label: 'Google', el: <GoogleG size={110} /> },
  ];
  return (
    <>
      <svg width={1080} height={1400} style={{ position: 'absolute', left: 0, top: 0 }}>
        <path d="M270 700 L420 830 M450 950 L310 1060" stroke={INK} strokeWidth={4} strokeDasharray="12 12" opacity={clamp((t - 0.5) * 3)} />
      </svg>
      {items.map((it, i) => {
        const k = pop(t, 0.05 + i * 0.25);
        return (
          <div key={i} style={{ position: 'absolute', left: it.x, top: it.y, transform: `scale(${k}) rotate(${(i - 1) * 4}deg)` }}>
            <div style={{ width: 190, height: 190, borderRadius: 34, background: '#fff', border: `4px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 12px 0 rgba(0,0,0,0.06)' }}>{it.el}</div>
            <div style={{ position: 'absolute', right: -18, top: -18, width: 54, height: 54, borderRadius: '50%', background: RED, color: '#fff', border: `3px solid ${INK}`, fontFamily: SANS, fontWeight: 800, fontSize: 28, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{i + 1}</div>
            <div style={{ textAlign: 'center', marginTop: 14, fontFamily: SANS, fontWeight: 700, fontSize: 32, color: INK }}>{it.label}</div>
          </div>
        );
      })}
      {(() => {
        const k = pop(t, 0.9);
        return <Logo size={170 * k} t={t} style={{ position: 'absolute', left: 640, top: 690, boxShadow: `0 0 0 ${18 * k}px rgba(232,69,44,0.18)` }} />;
      })()}
    </>
  );
};

const S_Gemini: React.FC<SP> = ({ t, w }) => {
  const drag = ramp(t, 0.1, w[3] + 0.2);
  const dropped = t > w[3] + 0.25;
  const lx = lerp(700, 400, drag), ly = lerp(560, 735, drag) - Math.sin(drag * Math.PI) * 60;
  const typing = typed('animate my logo', t, w[6], w[10] + 0.2);
  const send = pop(t, w[10] + 0.3);
  return (
    <>
      <StepPill n={1} text="Make it move" x={70} y={460} t={t} />
      <Card style={{ left: 70, top: 560, width: 860, height: 640 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 14, padding: '24px 30px', borderBottom: '3px solid #ECE8E2' }}>
          <Sparkle size={40} />
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 34, color: INK }}>Gemini</div>
        </div>
        <div style={{ position: 'absolute', left: 230, top: 120, width: 400, height: 220, border: `4px dashed ${dropped ? '#D6D0C7' : RED}`, borderRadius: 20, display: 'flex', alignItems: 'flex-end', justifyContent: 'center', paddingBottom: 10, boxSizing: 'border-box', fontFamily: SANS, fontSize: 26, color: MUTED }}>{dropped ? '' : 'Drop file here'}</div>
        <div style={{ position: 'absolute', left: 30, right: 30, bottom: 30, height: 170, borderRadius: 22, border: `4px solid ${typing ? '#4C7DF0' : '#D6D0C7'}`, padding: '24px 28px', boxSizing: 'border-box', fontFamily: SANS, fontWeight: 600, fontSize: 40, color: typing ? INK : MUTED }}>
          {typing || 'Ask Gemini'}
          {typing && typing.length < 15 && <span style={{ display: 'inline-block', width: 4, height: 42, background: INK, marginLeft: 4, verticalAlign: 'middle' }} />}
          <div style={{ position: 'absolute', right: 20, bottom: 20, width: 64, height: 64, borderRadius: '50%', background: send > 0 ? RED : '#E3DED6', transform: `scale(${1 + send * 0.1})`, color: '#fff', fontSize: 36, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 800 }}>↑</div>
        </div>
      </Card>
      <Logo size={150} t={t} style={{ position: 'absolute', left: lx - 75 + 70, top: ly - 75 }} />
      {!dropped && <Cursor x={lx + 110} y={ly + 30} press={drag > 0 && drag < 1 ? 1 : 0} />}
    </>
  );
};

const S_Gif: React.FC<SP> = ({ t, w }) => {
  const phase2 = t > w[3] - 0.05;
  const q = typed('MP4 to GIF', t, w[3] + 0.1, w[6] + 0.2);
  const conv = ramp(t, w[7], w[9] + 0.4);
  const dl = ramp(t, 0.2, w[2]);
  return (
    <>
      <StepPill n={2} text="Turn it into a GIF" x={70} y={460} t={t} />
      {!phase2 ? (
        <Card style={{ left: 120, top: 570, width: 760, height: 520, background: '#232326', border: `4px solid ${INK}` }}>
          <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 34, background: `repeating-linear-gradient(90deg, #fff 0 22px, transparent 22px 44px)`, opacity: 0.8, transform: 'scaleY(0.4)' }} />
          <Logo size={240} t={t} style={{ position: 'absolute', left: 260, top: 110 }} />
          <div style={{ position: 'absolute', left: 40, right: 140, bottom: 50, height: 10, background: '#555', borderRadius: 5 }}>
            <div style={{ width: `${dl * 100}%`, height: '100%', background: RED, borderRadius: 5 }} />
          </div>
          <div style={{ position: 'absolute', right: 34, bottom: 22, width: 70, height: 70, borderRadius: '50%', background: RED, color: '#fff', fontSize: 40, fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${1 + Math.sin(t * 10) * 0.06})` }}>↓</div>
        </Card>
      ) : (
        <>
          <Card style={{ left: 70, top: 570, width: 860, height: 116, borderRadius: 60, display: 'flex', alignItems: 'center', gap: 20, padding: '0 34px', boxSizing: 'border-box' }}>
            <GoogleG size={54} />
            <div style={{ flex: 1, fontFamily: SANS, fontWeight: 700, fontSize: 46, color: INK }}>
              {q}
              {q.length < 10 && <span style={{ display: 'inline-block', width: 4, height: 46, background: INK, marginLeft: 4, verticalAlign: 'middle' }} />}
            </div>
            <svg width={46} height={46} viewBox="0 0 24 24"><circle cx={10} cy={10} r={7} stroke="#4C7DF0" strokeWidth={3} fill="none" /><path d="M15 15 L21 21" stroke="#4C7DF0" strokeWidth={3} strokeLinecap="round" /></svg>
          </Card>
          {/* converter machine */}
          <div style={{ position: 'absolute', left: 240, top: 760, width: 520, opacity: pop(t, w[6] - 0.2) }}>
            <div style={{ background: RED, color: '#fff', border: `4px solid ${INK}`, borderRadius: 14, textAlign: 'center', fontFamily: SANS, fontWeight: 800, fontSize: 38, padding: '10px 0' }}>MP4 → GIF</div>
            <div style={{ position: 'absolute', left: 40, top: 70, width: 14, height: 230, background: '#555' }} />
            <div style={{ position: 'absolute', right: 40, top: 70, width: 14, height: 230, background: '#555' }} />
            <div style={{ position: 'absolute', left: 60, right: 60, top: 100, height: 60, background: INK, borderRadius: 10 }} />
            <div style={{ position: 'absolute', left: 20, right: 20, top: 300, height: 34, background: '#fff', border: `4px solid ${INK}`, borderRadius: 20, display: 'flex', justifyContent: 'space-around', alignItems: 'center' }}>
              {[0, 1, 2, 3, 4, 5].map((i) => <div key={i} style={{ width: 14, height: 14, borderRadius: '50%', border: `3px solid ${INK}`, transform: `rotate(${t * 300}deg)` }} />)}
            </div>
          </div>
          {(() => {
            const x = lerp(60, 680, conv);
            const isGif = conv > 0.5;
            return (
              <div style={{ position: 'absolute', left: x, top: 960, transform: `rotate(${isGif ? 4 : -6}deg)` }}>
                {isGif ? (
                  <div style={{ width: 210, height: 230, background: '#fff', border: `4px solid ${INK}`, borderRadius: 16, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 6, boxShadow: '10px 10px 0 #fff, 10px 10px 0 4px #262626' }}>
                    <Logo size={120} t={t} />
                    <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 40, color: RED }}>GIF</div>
                  </div>
                ) : (
                  <div style={{ width: 230, height: 140, background: INK, borderRadius: 12, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 14, borderTop: '14px dashed #fff', borderBottom: '14px dashed #fff' }}>
                    <Logo size={70} t={t} />
                    <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 36, color: '#fff' }}>MP4</div>
                  </div>
                )}
              </div>
            );
          })()}
        </>
      )}
    </>
  );
};

const S_Account: React.FC<SP> = ({ t, w }) => {
  const url = typed('myaccount.google.com', t, 0.15, w[2] + 0.3);
  const loaded = t > w[3] - 0.1;
  const mv = ramp(t, w[3], w[5]);
  const cx = lerp(700, 610, mv), cy = lerp(1150, 935, mv);
  const click = t > w[5] && t < w[5] + 0.25 ? 1 : 0;
  const stack = ramp(t, w[7], w[9]);
  const swapped = t > w[10] - 0.05;
  const sw = pop(t, w[10] - 0.05, 9);
  return (
    <>
      <StepPill n={3} text="Make it your photo" x={70} y={460} t={t} />
      <Card style={{ left: 70, top: 560, width: 860, height: 640 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '20px 26px', borderBottom: '3px solid #ECE8E2', background: '#FAF8F5' }}>
          {['#F26B5B', '#F5BF4F', '#5CC27A'].map((c) => <div key={c} style={{ width: 20, height: 20, borderRadius: '50%', background: c }} />)}
          <div style={{ flex: 1, marginLeft: 14, height: 64, borderRadius: 34, border: `4px solid ${loaded ? '#E3DED6' : RED}`, background: '#fff', display: 'flex', alignItems: 'center', padding: '0 24px', fontFamily: SANS, fontWeight: 700, fontSize: 34, color: INK }}>
            {url}
            {!loaded && <span style={{ display: 'inline-block', width: 3, height: 36, background: INK, marginLeft: 3 }} />}
          </div>
        </div>
        {loaded && (
          <div style={{ opacity: clamp((t - w[3] + 0.1) * 5) }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '26px 34px 0' }}>
              <GoogleG size={36} />
              <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 30, color: '#5F5A54' }}>Google Account</div>
            </div>
            <div style={{ textAlign: 'center', fontFamily: SANS, fontWeight: 700, fontSize: 40, color: INK, marginTop: 10 }}>Your Business</div>
            <div style={{ position: 'absolute', left: 430 - 130, top: 250, width: 260, height: 260, borderRadius: '50%', background: 'conic-gradient(#EA4335 0 25%, #FBBC05 0 50%, #34A853 0 75%, #4285F4 0)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <div style={{ width: 236, height: 236, borderRadius: '50%', background: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                {swapped ? (
                  <Logo size={214 * (0.7 + 0.3 * sw)} t={t} />
                ) : (
                  <div style={{ width: 214, height: 214, borderRadius: '50%', background: '#D6D0C7', fontFamily: SANS, fontWeight: 700, fontSize: 110, color: '#6F6A63', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>Y</div>
                )}
              </div>
              <div style={{ position: 'absolute', right: 2, bottom: 10, width: 70, height: 70, borderRadius: '50%', background: RED, border: '5px solid #fff', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${1 + click * 0.15})`, boxShadow: click ? '0 0 0 14px rgba(232,69,44,0.25)' : 'none' }}>
                <svg width={36} height={30} viewBox="0 0 24 20"><rect x={1} y={4} width={22} height={15} rx={3} fill="none" stroke="#fff" strokeWidth={2.4} /><circle cx={12} cy={11.5} r={4} fill="none" stroke="#fff" strokeWidth={2.4} /><rect x={7} y={1} width={10} height={4} rx={1} fill="#fff" /></svg>
              </div>
            </div>
          </div>
        )}
      </Card>
      {loaded && !swapped && stack > 0 && (
        <div style={{ position: 'absolute', left: lerp(-260, 190, stack), top: 900, transform: `rotate(${-8 + stack * 4}deg)` }}>
          <div style={{ width: 190, height: 210, background: '#fff', border: `4px solid ${INK}`, borderRadius: 16, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 4, boxShadow: '10px 10px 0 #fff, 10px 10px 0 4px #262626, 20px 20px 0 #fff, 20px 20px 0 4px #262626' }}>
            <Logo size={110} t={t} />
            <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 36, color: RED }}>GIF</div>
          </div>
        </div>
      )}
      {loaded && !swapped && <Cursor x={cx} y={cy} press={click} />}
    </>
  );
};

const EmailRow: React.FC<{ t: number; after?: boolean; y: number; k: number; dim?: number }> = ({ t, after, y, k, dim = 0 }) => (
  <div style={{ position: 'absolute', left: 90, top: y, transform: `scale(${k})`, transformOrigin: 'center', opacity: 1 - dim * 0.5 }}>
    <div style={{ position: 'absolute', left: 20, top: -26, zIndex: 2, background: after ? RED : '#A8A29A', color: '#fff', fontFamily: SANS, fontWeight: 800, fontSize: 26, padding: '6px 18px', borderRadius: 10, transform: 'rotate(-4deg)' }}>{after ? 'AFTER' : 'BEFORE'}</div>
    <div style={{ width: 820, height: 170, background: '#fff', border: `4px solid ${after ? RED : '#D6D0C7'}`, borderRadius: 24, display: 'flex', alignItems: 'center', gap: 30, padding: '0 34px', boxSizing: 'border-box', boxShadow: after ? '0 18px 40px rgba(232,69,44,0.25)' : 'none' }}>
      {after ? <Logo size={110} t={t} /> : <div style={{ width: 110, height: 110, borderRadius: '50%', background: '#D6D0C7', fontFamily: SANS, fontWeight: 700, fontSize: 54, color: '#6F6A63', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>Y</div>}
      <div>
        <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 40, color: INK }}>Your Business</div>
        <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 28, color: '#8A847C', marginTop: 6 }}>Your spring offer is here</div>
      </div>
    </div>
  </div>
);

const S_After: React.FC<SP> = ({ t, w }) => {
  const a = pop(t, w[7] - 0.1, 10);
  return (
    <>
      <EmailRow t={t} y={600} k={pop(t, 0)} dim={a} />
      {a > 0 ? <EmailRow t={t} after y={860} k={a} /> : <div style={{ position: 'absolute', left: 90, top: 860, width: 820, height: 170, border: '4px dashed #D6D0C7', borderRadius: 24, boxSizing: 'border-box', fontFamily: SANS, fontSize: 30, color: MUTED, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>next email</div>}
      {a > 0 && [[70, 840], [900, 1010], [880, 830]].map(([x, y], i) => (
        <div key={i} style={{ position: 'absolute', left: x, top: y, transform: `scale(${a * (0.8 + Math.sin(t * 6 + i) * 0.2)})` }}><Sparkle size={50} color={RED} /></div>
      ))}
    </>
  );
};

const S_Share: React.FC<SP> = ({ t, w }) => {
  const fly = ramp(t, w[2], w[6]);
  const shop = pop(t, w[4] - 0.1);
  const px = lerp(370, 720, fly), py = lerp(760, 760, fly) - Math.sin(fly * Math.PI) * 180;
  return (
    <>
      <div style={{ position: 'absolute', left: 90, top: 520, width: 300, height: 580, borderRadius: 46, background: '#fff', border: `6px solid ${INK}`, transform: `rotate(-8deg) scale(${pop(t, 0)})`, padding: '50px 26px', boxSizing: 'border-box' }}>
        <MailIcon size={40} />
        {['M', '*', 'D', 'K', ''].map((l, i) => (
          <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 14, marginTop: 22 }}>
            {l === '*' ? <Logo size={52} t={t} /> : <div style={{ width: 52, height: 52, borderRadius: '50%', background: '#E3DED6', fontFamily: SANS, fontWeight: 700, fontSize: 24, color: '#8A847C', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{l}</div>}
            <div style={{ flex: 1 }}><div style={{ height: 12, background: '#E3DED6', borderRadius: 6 }} /><div style={{ height: 10, width: '60%', background: '#EFECE7', borderRadius: 6, marginTop: 8 }} /></div>
          </div>
        ))}
      </div>
      {fly > 0 && fly < 1 && (
        <svg width={110} height={90} viewBox="0 0 44 36" style={{ position: 'absolute', left: px, top: py, transform: `rotate(${-20 + fly * 40}deg)` }}>
          <path d="M2 18 L42 2 L30 34 L22 22 Z" fill="#fff" stroke={INK} strokeWidth={2.5} strokeLinejoin="round" />
          <path d="M22 22 L42 2" stroke={INK} strokeWidth={2.5} />
        </svg>
      )}
      <div style={{ position: 'absolute', left: 520, top: 640, width: 400, transform: `scale(${shop})`, transformOrigin: 'bottom center' }}>
        <Glow x={200} y={160} r={260} o={fly >= 1 ? 1 : 0.4} />
        <div style={{ position: 'relative', height: 80, display: 'flex', border: `5px solid ${INK}`, borderRadius: '16px 16px 0 0', overflow: 'hidden' }}>
          {[0, 1, 2, 3, 4, 5, 6].map((i) => <div key={i} style={{ flex: 1, background: i % 2 ? '#fff' : RED }} />)}
        </div>
        <div style={{ position: 'relative', height: 260, background: '#FFF6E6', border: `5px solid ${INK}`, borderTop: 'none', display: 'flex', alignItems: 'flex-end', justifyContent: 'space-between', padding: '0 30px', boxSizing: 'border-box' }}>
          <div style={{ width: 160, height: 120, background: '#FCE8B8', border: `5px solid ${INK}`, marginBottom: 60, borderRadius: 8 }} />
          <div style={{ width: 100, height: 170, background: '#2E7D5B', border: `5px solid ${INK}`, borderBottom: 'none', borderRadius: '10px 10px 0 0' }} />
        </div>
        <div style={{ position: 'absolute', left: 150, top: -90, width: 100, height: 100, borderRadius: '50%', background: '#fff', border: `5px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 50 }}>🧁</div>
      </div>
    </>
  );
};

const S_Cta: React.FC<SP> = ({ t, w }) => {
  const typedL = typed('LOGO', t, w[1], w[2] + 0.1);
  const posted = t > w[2] + 0.15;
  const stamp = pop(t, w[2] + 0.15, 8);
  const list = pop(t, w[4] - 0.2);
  const items = ['The prompt', 'MP4 to GIF', 'Your photo', "If it won't move"];
  return (
    <>
      <Card style={{ left: 70, top: 470, width: 860, height: 170, opacity: posted ? 0 : 1 }}>
        <div style={{ fontFamily: MONO, fontSize: 22, color: MUTED, padding: '16px 26px 0' }}>comments</div>
        <div style={{ margin: '10px 26px', height: 80, borderRadius: 40, background: '#F4F1EC', display: 'flex', alignItems: 'center', padding: '0 12px 0 30px', fontFamily: SANS, fontWeight: 700, fontSize: 40, color: RED }}>
          <div style={{ flex: 1 }}>{typedL || <span style={{ color: MUTED, fontWeight: 500 }}>Add a comment…</span>}</div>
          <div style={{ background: RED, color: '#fff', borderRadius: 30, padding: '10px 26px', fontSize: 30 }}>Post</div>
        </div>
      </Card>
      <div style={{ position: 'absolute', left: 280, top: 480, transform: `scale(${stamp * (1 + Math.sin(t * 4) * 0.02)}) rotate(-6deg)` }}>
        <div style={{ background: RED, color: '#fff', fontFamily: SANS, fontWeight: 800, fontSize: 120, letterSpacing: 2, padding: '10px 54px', borderRadius: 90, border: `6px solid ${INK}`, boxShadow: `0 14px 0 ${INK}` }}>LOGO</div>
      </div>
      <Card style={{ left: 90, top: 760, width: 520, height: 420, transform: `scale(${list}) rotate(-3deg)`, transformOrigin: 'top left' }}>
        <div style={{ background: INK, color: '#fff', fontFamily: SANS, fontWeight: 700, fontSize: 38, padding: '20px 30px' }}>Step-by-step</div>
        {items.map((it, i) => {
          const done = t > w[5] + 0.15 + i * 0.22;
          return (
            <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 20, padding: '16px 30px' }}>
              <div style={{ width: 44, height: 44, borderRadius: 10, background: done ? RED : '#EFECE7', color: '#fff', fontFamily: SANS, fontWeight: 800, fontSize: 28, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${done ? 1 + 0.25 * Math.max(0, 1 - (t - (w[5] + 0.15 + i * 0.22)) * 5) : 1})` }}>{done ? '✓' : <span style={{ color: MUTED, fontSize: 24 }}>{i + 1}</span>}</div>
              <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 34, color: INK }}>{it}</div>
            </div>
          );
        })}
      </Card>
      {list > 0 && <Logo size={150 * list} t={t} style={{ position: 'absolute', left: 650, top: 790, boxShadow: '0 0 0 16px rgba(232,69,44,0.18)' }} />}
    </>
  );
};

const SCENE_VIEWS: Record<string, React.FC<SP>> = {
  inbox: S_Inbox, logo: S_Logo, free: S_Free, grid: S_Grid, eyes: S_Eyes, mail: S_Mail, how: S_How,
  gemini: S_Gemini, gif: S_Gif, account: S_Account, after: S_After, share: S_Share, cta: S_Cta,
};

// ---------- caption ----------
function chunks(words: Word[]) {
  const out: Word[][] = [];
  let cur: Word[] = [];
  words.forEach((w, i) => {
    cur.push(w);
    const left = words.length - i - 1;
    if (/[,.?!]$/.test(w.w) || (cur.length >= 5 && left >= 2)) { out.push(cur); cur = []; }
  });
  if (cur.length) out.push(cur);
  // merge tiny trailing chunks
  return out.reduce<Word[][]>((acc, c) => {
    if (acc.length && c.length <= 1 && acc[acc.length - 1].length < 6) acc[acc.length - 1] = acc[acc.length - 1].concat(c);
    else acc.push(c);
    return acc;
  }, []);
}
const CHUNKS = SCENES.map((s) => chunks(s.words));

const Caption: React.FC<{ si: number; t: number }> = ({ si, t }) => {
  const cs = CHUNKS[si];
  let ci = 0;
  cs.forEach((c, i) => { if (t >= c[0].s - 0.12) ci = i; });
  const c = cs[ci];
  return (
    <div style={{ position: 'absolute', left: 70, top: 160, width: 900, lineHeight: 1.08 }}>
      {c.map((w, i) => {
        const k = clamp((t - w.s + 0.06) / 0.12);
        const color = w.accent ? RED : INK;
        const style: React.CSSProperties = w.accent
          ? { fontFamily: SERIF, fontStyle: 'italic', fontSize: 86, fontWeight: 400, letterSpacing: -0.5 }
          : { fontFamily: SANS, fontWeight: 600, fontSize: 70, letterSpacing: -2 };
        return (
          <span key={i} style={{ ...style, color: k > 0 ? color : '#CFC9C0', opacity: 0.35 + 0.65 * k, display: 'inline-block', marginRight: 18, transform: `translateY(${(1 - k) * 6}px)` }}>{w.w}</span>
        );
      })}
    </div>
  );
};

// ---------- avatar timing ----------
const SCENE_POSE: Record<string, string> = {
  inbox: 'point', logo: 'present', free: 'point', grid: 'present', eyes: 'point', mail: 'present', how: 'point',
  gemini: 'present', gif: 'point', account: 'present', after: 'thumb', share: 'wave', cta: 'point',
};
const POSE_EVENTS: { at: number; pose: string }[] = (() => {
  const ev = SCENES.map((s) => ({ at: s.start, pose: SCENE_POSE[s.id] }));
  const cta = SCENES[SCENES.length - 1];
  ev.push({ at: cta.words[5].s, pose: 'thumb' });
  return ev.sort((a, b) => a.at - b.at);
})();
const FREE = SCENES.find((s) => s.id === 'free')!;
const CTA = SCENES[SCENES.length - 1];
const WINKS = [FREE.words[9].e, T.duration - 0.2];
const LAUGHS = [CTA.words[2].s];

function poseAt(t: number): Pose {
  let i = 0;
  POSE_EVENTS.forEach((e, k) => { if (t >= e.at) i = k; });
  const cur = POSES[POSE_EVENTS[i].pose];
  const prev = POSES[POSE_EVENTS[Math.max(0, i - 1)].pose];
  const k = i === 0 ? 1 : spring({ frame: (t - POSE_EVENTS[i].at) * fps, fps, config: { damping: 13, mass: 0.6 } });
  const p: Pose = { a1: lerp(prev.a1, cur.a1, k), a2: lerp(prev.a2, cur.a2, k), a3: lerp(prev.a3, cur.a3, k), hand: k > 0.5 ? cur.hand : prev.hand };
  p.a1 += Math.sin(t * 1.7) * 2.5;
  p.a2 += Math.sin(t * 2.3 + 1) * 3;
  if (POSE_EVENTS[i].pose === 'wave') p.a2 += Math.sin(t * 9) * 13;
  return p;
}

const Avatar: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const mouthRaw = (T.mouth as number[])[frame] ?? 0;
  const mouth = Math.min(1, Math.max(0, (mouthRaw - 0.08) * 1.3));
  const bt = t % 3.4;
  const blink = bt > 3.25 ? Math.abs(bt - 3.325) / 0.075 : 1;
  const wink = WINKS.some((x) => t > x && t < x + 0.7);
  const laugh = LAUGHS.some((x) => t > x && t < x + 0.9);
  const active = WORDS.find((w) => t >= w.s && t <= w.e);
  const brow = active?.accent ? 1 : 0;
  const enter = spring({ frame, fps, config: { damping: 14 } });
  return (
    <div style={{ position: 'absolute', left: 560, top: 1250 + (1 - enter) * 500, transform: 'scale(0.8)', transformOrigin: '0 0' }}>
      <Girl pose={poseAt(t)} mouth={mouth} blink={blink} wink={wink} laugh={laugh} brow={brow} tilt={Math.sin(t * 1.3) * 2.5 + mouth * 1.5} bob={Math.sin(t * 2.6) * 4 - mouth * 4} />
    </div>
  );
};

// ---------- main ----------
export const LogoReel: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / fps;
  let si = 0;
  SCENES.forEach((s, i) => { if (t >= s.start) si = i; });
  const sc = SCENES[si];
  const lt = t - sc.start;
  const w = sc.words.map((x) => x.s - sc.start);
  const View = SCENE_VIEWS[sc.id];
  const cut = clamp(lt / 0.12);
  const meta = sc.meta.split(' ');
  return (
    <AbsoluteFill style={{ background: BG, overflow: 'hidden' }}>
      <Audio src={staticFile('logo-reel/mix.wav')} />
      <div style={{ position: 'absolute', left: 70, right: 70, top: 86, display: 'flex', justifyContent: 'space-between', fontFamily: MONO, fontSize: 24, color: MUTED, letterSpacing: 0.5 }}>
        <span>// {sc.tag}</span>
        <span>{meta.slice(0, -1).join(' ')} <span style={{ color: RED, fontWeight: 700 }}>{meta[meta.length - 1]}</span></span>
      </div>
      <Caption si={si} t={t} />
      <div style={{ position: 'absolute', inset: 0, opacity: cut, transform: `scale(${0.97 + 0.03 * cut})` }}>
        <View t={lt} w={w} dur={sceneEnd(si) - sc.start} />
      </div>
      <Avatar t={t} frame={frame} />
    </AbsoluteFill>
  );
};
