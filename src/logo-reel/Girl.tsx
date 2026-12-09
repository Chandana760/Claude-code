import React from 'react';

// A cartoon presenter drawn in SVG. Arms are driven by joint angles so poses can blend.
// Angles: degrees, clockwise, 0 = pointing straight up.
export type Pose = { a1: number; a2: number; a3: number; hand: 'open' | 'point' | 'thumb' };

export const POSES: Record<string, Pose> = {
  present: { a1: -140, a2: 62, a3: 10, hand: 'open' },
  point: { a1: -146, a2: 140, a3: -4, hand: 'point' },
  thumb: { a1: -148, a2: 128, a3: 0, hand: 'thumb' },
  wave: { a1: -138, a2: 112, a3: 0, hand: 'open' },
};

const SKIN = '#F7D3BA';
const SKIN_D = '#E8B192';
const HAIR = '#3E2416';
const TOP = '#26262B';

const Hand: React.FC<{ kind: Pose['hand'] }> = ({ kind }) => {
  const st = { fill: SKIN, stroke: SKIN_D, strokeWidth: 3 } as const;
  if (kind === 'open') {
    return (
      <g>
        <rect x={-46} y={-70} width={26} height={46} rx={13} transform="rotate(-38 -33 -47)" {...st} />
        {[-24, -8, 8, 24].map((x, i) => (
          <rect key={i} x={x - 9} y={-122 + Math.abs(i - 1.5) * 7} width={18} height={60} rx={9} transform={`rotate(${(i - 1.5) * 7} ${x} -70)`} {...st} />
        ))}
        <ellipse cx={0} cy={-42} rx={36} ry={38} {...st} />
        <path d="M-14 -40 Q0 -30 14 -40" stroke={SKIN_D} strokeWidth={3} fill="none" />
      </g>
    );
  }
  if (kind === 'point') {
    return (
      <g>
        <rect x={-20} y={-128} width={20} height={80} rx={10} {...st} />
        <ellipse cx={4} cy={-40} rx={34} ry={36} {...st} />
        <path d="M-6 -58 Q14 -66 30 -54 M-4 -40 Q14 -46 32 -36 M-2 -22 Q14 -26 30 -18" stroke={SKIN_D} strokeWidth={3} fill="none" />
        <ellipse cx={-26} cy={-36} rx={12} ry={22} transform="rotate(20 -26 -36)" {...st} />
      </g>
    );
  }
  return (
    <g>
      <rect x={-30} y={-122} width={24} height={70} rx={12} transform="rotate(-8 -18 -60)" {...st} />
      <ellipse cx={4} cy={-40} rx={36} ry={36} {...st} />
      <path d="M8 -66 Q28 -64 36 -52 M8 -46 Q28 -44 38 -34 M8 -26 Q26 -24 34 -14" stroke={SKIN_D} strokeWidth={3} fill="none" />
    </g>
  );
};

const Eye: React.FC<{ cx: number; open: number; look: number; happy?: boolean }> = ({ cx, open, look, happy }) => {
  const cy = 262;
  if (open < 0.2 || happy) {
    // closed / smiling eye
    return <path d={`M${cx - 30} ${cy + 4} Q${cx} ${cy - 22} ${cx + 30} ${cy + 4}`} stroke="#2B1A12" strokeWidth={7} strokeLinecap="round" fill="none" />;
  }
  return (
    <g transform={`translate(${cx} ${cy}) scale(1 ${open}) translate(${-cx} ${-cy})`}>
      <ellipse cx={cx} cy={cy} rx={30} ry={35} fill="#fff" />
      <circle cx={cx + look} cy={cy + 3} r={22} fill="#5A3622" />
      <circle cx={cx + look} cy={cy + 3} r={12} fill="#1A100B" />
      <circle cx={cx + look + 8} cy={cy - 7} r={6.5} fill="#fff" />
      <path d={`M${cx - 33} ${cy - 10} Q${cx} ${cy - 46} ${cx + 33} ${cy - 12} L${cx + 42} ${cy - 22}`} stroke="#2B1A12" strokeWidth={6} strokeLinecap="round" fill="none" />
    </g>
  );
};

export const Girl: React.FC<{
  pose: Pose;
  mouth: number; // 0..1 openness
  blink: number; // 1 open, 0 closed
  wink?: boolean;
  laugh?: boolean;
  brow?: number; // 0..1 raise
  tilt?: number;
  bob?: number;
}> = ({ pose, mouth, blink, wink, laugh, brow = 0, tilt = 0, bob = 0 }) => {
  const m = laugh ? 1 : mouth;
  const by = -brow * 10;
  return (
    <svg width={640} height={780} viewBox="0 0 640 780" style={{ overflow: 'visible' }}>
      <defs>
        <radialGradient id="g-skin" cx="0.45" cy="0.4" r="0.7">
          <stop offset="0" stopColor="#FCE2CF" />
          <stop offset="0.75" stopColor={SKIN} />
          <stop offset="1" stopColor="#EBB596" />
        </radialGradient>
        <linearGradient id="g-hair" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#5A3522" />
          <stop offset="1" stopColor="#2C180E" />
        </linearGradient>
        <linearGradient id="g-top" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#3A3A41" />
          <stop offset="1" stopColor="#1C1C20" />
        </linearGradient>
      </defs>
      {/* torso */}
      <path d="M100 800 C100 600 150 505 320 492 C490 505 540 600 540 800 Z" fill="url(#g-top)" />
      <path d="M250 498 Q320 560 390 498 Q380 540 320 556 Q260 540 250 498 Z" fill="#141417" />
      <path d="M296 548 L290 640 M346 548 L352 640" stroke="#EDEDED" strokeWidth={6} strokeLinecap="round" />
      <circle cx={290} cy={644} r={6} fill="#EDEDED" />
      <circle cx={352} cy={644} r={6} fill="#EDEDED" />
      <g transform={`translate(0 ${bob + 26}) rotate(${tilt} 320 420)`}>
        {/* back hair */}
        <path d="M150 230 C120 400 140 540 190 590 C230 600 260 560 270 520 L370 520 C380 560 410 600 450 590 C500 540 520 400 490 230 Z" fill="url(#g-hair)" />
        {/* neck */}
        <path d="M282 380 L282 505 Q320 530 358 505 L358 380 Z" fill={SKIN_D} />
        {/* ears + earrings */}
        <ellipse cx={170} cy={268} rx={22} ry={32} fill={SKIN_D} />
        <ellipse cx={470} cy={268} rx={22} ry={32} fill={SKIN_D} />
        <circle cx={170} cy={312} r={11} fill="none" stroke="#E2B34A" strokeWidth={4} />
        <circle cx={470} cy={312} r={11} fill="none" stroke="#E2B34A" strokeWidth={4} />
        {/* head */}
        <path d="M168 235 C168 120 240 82 320 82 C400 82 472 120 472 235 C472 345 402 412 320 412 C238 412 168 345 168 235 Z" fill="url(#g-skin)" />
        {/* cheeks */}
        <ellipse cx={232} cy={322} rx={30} ry={17} fill="#F58E86" opacity={0.32} />
        <ellipse cx={408} cy={322} rx={30} ry={17} fill="#F58E86" opacity={0.32} />
        {/* eyes */}
        <Eye cx={262} open={blink} look={-4} happy={laugh} />
        <Eye cx={378} open={wink ? 0 : blink} look={-4} happy={laugh || wink} />
        {/* brows */}
        <path d={`M228 ${208 + by} Q258 ${192 + by} 290 ${204 + by}`} stroke="#3A2214" strokeWidth={9} strokeLinecap="round" fill="none" />
        <path d={`M350 ${204 + by} Q382 ${192 + by} 412 ${208 + by}`} stroke="#3A2214" strokeWidth={9} strokeLinecap="round" fill="none" />
        {/* nose */}
        <path d="M310 302 Q320 314 332 304" stroke="#D99A7B" strokeWidth={4.5} strokeLinecap="round" fill="none" />
        {/* mouth */}
        {m < 0.06 ? (
          <path d="M288 344 Q320 368 352 344" stroke="#B4485A" strokeWidth={7} strokeLinecap="round" fill="none" />
        ) : (
          <g>
            <path
              d={`M${290 - m * 8} 342 Q320 ${350 - m * 4} ${350 + m * 8} 342 Q${346 + m * 4} ${352 + 40 * m} 320 ${356 + 44 * m} Q${294 - m * 4} ${352 + 40 * m} ${290 - m * 8} 342 Z`}
              fill="#7A2233"
              stroke="#B4485A"
              strokeWidth={4}
              strokeLinejoin="round"
            />
            <path d={`M${296 - m * 4} 345 Q320 ${352 - m * 2} ${344 + m * 4} 345 L${342 + m * 3} ${350 + m * 5} Q320 ${356 + m * 3} ${298 - m * 3} ${350 + m * 5} Z`} fill="#fff" />
            {m > 0.35 && <ellipse cx={320} cy={346 + 38 * m} rx={16 + 6 * m} ry={7 + 5 * m} fill="#E2707A" />}
          </g>
        )}
        {/* front hair: cap + swept fringe + side locks */}
        <path d="M156 262 C130 118 228 52 334 56 C440 60 506 132 484 270 C474 206 446 166 404 142 C362 180 278 196 206 170 C184 198 166 228 156 262 Z" fill="url(#g-hair)" />
        <path d="M166 220 C146 320 160 430 136 540 C178 500 200 410 192 300 Z" fill="url(#g-hair)" />
        <path d="M474 220 C494 320 480 430 504 540 C462 500 440 410 448 300 Z" fill="url(#g-hair)" />
        <path d="M224 100 C270 76 340 72 392 92" stroke="#7A4A30" strokeWidth={7} strokeLinecap="round" fill="none" opacity={0.6} />
      </g>
      {/* gesturing arm */}
      <g transform={`translate(150 540) rotate(${pose.a1})`}>
        <line x1={0} y1={0} x2={0} y2={-150} stroke={TOP} strokeWidth={86} strokeLinecap="round" />
        <g transform={`translate(0 -150) rotate(${pose.a2})`}>
          <line x1={0} y1={0} x2={0} y2={-135} stroke="#2E2E34" strokeWidth={74} strokeLinecap="round" />
          <rect x={-38} y={-150} width={76} height={26} rx={10} fill="#1C1C20" />
          <g transform={`translate(0 -150) rotate(${pose.a3})`}>
            <Hand kind={pose.hand} />
          </g>
        </g>
      </g>
    </svg>
  );
};
