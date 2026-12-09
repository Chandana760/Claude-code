import React from 'react';

// Cartoon presenter (digital-marketer look) drawn in SVG. Arms are driven by joint angles so poses can blend.
// Angles: degrees, clockwise, 0 = pointing straight up.
export type Pose = { a1: number; a2: number; a3: number; hand: 'open' | 'point' | 'thumb' };

export const POSES: Record<string, Pose> = {
  present: { a1: -140, a2: 62, a3: 10, hand: 'open' },
  point: { a1: -146, a2: 140, a3: -4, hand: 'point' },
  thumb: { a1: -148, a2: 128, a3: 0, hand: 'thumb' },
  wave: { a1: -138, a2: 112, a3: 0, hand: 'open' },
};

const SKIN = '#F2C6A6';
const SKIN_D = '#DDA282';
const NAIL = '#B9506A';
const BLAZER = '#18181C';
const BLAZER_L = '#26262C';
const mx = (x: number) => 640 - x; // mirror helper

const Hand: React.FC<{ kind: Pose['hand'] }> = ({ kind }) => {
  const st = { fill: SKIN, stroke: SKIN_D, strokeWidth: 3 } as const;
  if (kind === 'open') {
    return (
      <g>
        <rect x={-44} y={-68} width={24} height={44} rx={12} transform="rotate(-38 -32 -46)" {...st} />
        {[-22, -7, 8, 23].map((x, i) => {
          const y = -118 + Math.abs(i - 1.5) * 8;
          return (
            <g key={i} transform={`rotate(${(i - 1.5) * 7} ${x} -66)`}>
              <rect x={x - 8} y={y} width={16} height={58} rx={8} {...st} />
              <rect x={x - 5} y={y + 3} width={10} height={12} rx={5} fill={NAIL} />
            </g>
          );
        })}
        <ellipse cx={0} cy={-40} rx={33} ry={36} {...st} />
        <path d="M-12 -38 Q0 -30 12 -38" stroke={SKIN_D} strokeWidth={3} fill="none" />
      </g>
    );
  }
  if (kind === 'point') {
    return (
      <g>
        <rect x={-19} y={-126} width={18} height={80} rx={9} {...st} />
        <rect x={-16} y={-123} width={12} height={13} rx={6} fill={NAIL} />
        <ellipse cx={4} cy={-40} rx={31} ry={33} {...st} />
        <path d="M-4 -56 Q14 -62 28 -52 M-2 -40 Q14 -45 30 -36 M0 -24 Q14 -27 28 -20" stroke={SKIN_D} strokeWidth={3} fill="none" />
        <ellipse cx={-24} cy={-36} rx={11} ry={20} transform="rotate(20 -24 -36)" {...st} />
      </g>
    );
  }
  return (
    <g>
      <rect x={-28} y={-120} width={22} height={68} rx={11} transform="rotate(-8 -17 -60)" {...st} />
      <ellipse cx={4} cy={-40} rx={33} ry={33} {...st} />
      <path d="M8 -64 Q26 -62 34 -52 M8 -46 Q26 -44 36 -34 M8 -28 Q24 -26 32 -16" stroke={SKIN_D} strokeWidth={3} fill="none" />
    </g>
  );
};

// One eye in local coords (outer corner to +x). flip mirrors for the viewer-left eye.
const ALMOND = 'M-34 4 C-24 -22 18 -30 37 -6 C24 16 -14 22 -34 4 Z';
const Eye: React.FC<{ cx: number; flip?: boolean; open: number; look: number; happy?: boolean; id: string }> = ({ cx, flip, open, look, happy, id }) => {
  const cy = 262;
  const sx = flip ? -1 : 1;
  const lk = look * sx;
  return (
    <g transform={`translate(${cx} ${cy}) scale(${sx} 1)`}>
      {/* soft shadow + crease */}
      <ellipse cx={2} cy={-14} rx={46} ry={22} fill="url(#g-shadow)" />
      {open < 0.25 || happy ? (
        happy ? (
          <path d="M-34 6 C-14 -14 16 -14 37 2" stroke="#1E1410" strokeWidth={6} strokeLinecap="round" fill="none" />
        ) : (
          <g>
            <path d="M-36 2 C-14 14 16 12 38 -4" stroke="#1E1410" strokeWidth={6} strokeLinecap="round" fill="none" />
            <path d="M-10 12 L-12 20 M6 12 L6 20 M22 6 L26 13" stroke="#1E1410" strokeWidth={3} strokeLinecap="round" />
          </g>
        )
      ) : (
        <g transform={`scale(1 ${open})`}>
          <clipPath id={`clip-${id}`}>
            <path d={ALMOND} />
          </clipPath>
          <path d={ALMOND} fill="#FFFDFB" />
          <g clipPath={`url(#clip-${id})`}>
            <circle cx={lk + 1} cy={1} r={18} fill="url(#g-iris)" />
            <circle cx={lk + 1} cy={1} r={8.5} fill="#120A06" />
            <circle cx={lk + 7} cy={-6} r={5} fill="#fff" />
            <circle cx={lk - 5} cy={7} r={2.4} fill="#fff" opacity={0.8} />
            <path d="M-40 -20 C-20 -8 20 -12 40 -20 L40 -30 L-40 -30 Z" fill="#000" opacity={0.12} />
          </g>
          <path d="M-30 9 C-14 20 16 18 35 -3" stroke="#C78A72" strokeWidth={2} fill="none" opacity={0.6} />
          {/* liner + wing + lashes */}
          <path d="M-37 5 C-24 -24 18 -32 39 -7" stroke="#1E1410" strokeWidth={6.5} strokeLinecap="round" fill="none" />
          <path d="M31 -12 L52 -22" stroke="#1E1410" strokeWidth={5} strokeLinecap="round" />
          <path d="M14 -22 L18 -32 M24 -17 L30 -27 M2 -24 L4 -33" stroke="#1E1410" strokeWidth={3} strokeLinecap="round" />
        </g>
      )}
      <path d="M-28 -18 C-12 -36 18 -36 34 -20" stroke="#C98C72" strokeWidth={2.6} fill="none" opacity={0.7} />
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
  const by = -brow * 8;
  const lipDrop = 30 * m;
  return (
    <svg width={640} height={780} viewBox="0 0 640 780" style={{ overflow: 'visible' }}>
      <defs>
        <radialGradient id="g-skin" cx="0.45" cy="0.38" r="0.72">
          <stop offset="0" stopColor="#FBDCC5" />
          <stop offset="0.7" stopColor={SKIN} />
          <stop offset="1" stopColor="#E0A786" />
        </radialGradient>
        <linearGradient id="g-hair" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#24150E" />
          <stop offset="0.45" stopColor="#3E2617" />
          <stop offset="0.8" stopColor="#7A4E2E" />
          <stop offset="1" stopColor="#A87443" />
        </linearGradient>
        <linearGradient id="g-hair-front" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#2A1810" />
          <stop offset="0.6" stopColor="#4A2D1B" />
          <stop offset="1" stopColor="#9A6A3E" />
        </linearGradient>
        <radialGradient id="g-iris" cx="0.45" cy="0.4" r="0.6">
          <stop offset="0" stopColor="#B07A45" />
          <stop offset="0.6" stopColor="#6B4022" />
          <stop offset="1" stopColor="#2E190C" />
        </radialGradient>
        <radialGradient id="g-shadow" cx="0.5" cy="0.6" r="0.5">
          <stop offset="0" stopColor="#B8746A" stopOpacity={0.35} />
          <stop offset="1" stopColor="#B8746A" stopOpacity={0} />
        </radialGradient>
        <linearGradient id="g-blazer" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#2C2C33" />
          <stop offset="1" stopColor="#111114" />
        </linearGradient>
        <linearGradient id="g-lens" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#3B3B44" />
          <stop offset="0.5" stopColor="#0E0E12" />
          <stop offset="1" stopColor="#24242C" />
        </linearGradient>
      </defs>

      {/* back hair (behind body) */}
      <g transform={`translate(0 ${bob + 26}) rotate(${tilt} 320 420)`}>
        <path d="M160 220 C118 360 128 520 104 668 C150 660 196 640 214 612 C232 560 244 520 252 470 L388 470 C396 520 408 560 426 612 C444 640 490 660 536 668 C512 520 522 360 480 220 Z" fill="url(#g-hair)" />
      </g>

      {/* body: blazer over white tee */}
      <path d="M86 800 C86 600 146 502 320 490 C494 502 554 600 554 800 Z" fill="url(#g-blazer)" />
      <path d="M262 496 C292 516 348 516 378 496 L370 800 L270 800 Z" fill="#F7F5F1" />
      <path d="M262 492 L210 548 L246 570 L228 604 L298 790 L300 610 Z" fill={BLAZER_L} stroke="#0B0B0D" strokeWidth={3} strokeLinejoin="round" />
      <path d={`M${mx(262)} 492 L${mx(210)} 548 L${mx(246)} 570 L${mx(228)} 604 L${mx(298)} 790 L${mx(300)} 610 Z`} fill={BLAZER_L} stroke="#0B0B0D" strokeWidth={3} strokeLinejoin="round" />

      <g transform={`translate(0 ${bob + 26}) rotate(${tilt} 320 420)`}>
        {/* neck */}
        <path d="M286 372 L286 482 Q320 512 354 482 L354 372 Z" fill={SKIN_D} />
        <path d="M286 400 Q320 440 354 400 L354 380 L286 380 Z" fill="#C98E70" opacity={0.5} />
        {/* necklace */}
        <path d="M284 470 Q320 520 356 470" stroke="#E2B24C" strokeWidth={3} fill="none" />
        <circle cx={320} cy={502} r={6} fill="#E2B24C" />

        {/* ears: AirPod left, gold hoop right */}
        <ellipse cx={176} cy={268} rx={20} ry={30} fill={SKIN_D} />
        <ellipse cx={464} cy={268} rx={20} ry={30} fill={SKIN_D} />

        {/* head */}
        <path d="M176 228 C176 116 246 80 320 80 C394 80 464 116 464 228 C464 330 404 400 320 410 C236 400 176 330 176 228 Z" fill="url(#g-skin)" />
        {/* contour + highlight */}
        <path d="M190 300 C210 360 260 398 320 406 C280 392 230 360 206 300 Z" fill="#D9997A" opacity={0.35} />
        <ellipse cx={240} cy={308} rx={34} ry={18} fill="#F08C88" opacity={0.28} />
        <ellipse cx={400} cy={308} rx={34} ry={18} fill="#F08C88" opacity={0.28} />
        <ellipse cx={250} cy={292} rx={18} ry={7} fill="#fff" opacity={0.25} />
        <ellipse cx={390} cy={292} rx={18} ry={7} fill="#fff" opacity={0.25} />

        {/* eyes */}
        <Eye id="l" cx={266} flip open={blink} look={-3} happy={laugh} />
        <Eye id="r" cx={374} open={wink ? 0 : blink} look={-3} happy={laugh} />

        {/* brows: tapered, arched */}
        <path d={`M296 ${214 + by} C276 ${198 + by} 248 ${196 + by} 224 ${214 + by} C248 ${205 + by} 276 ${206 + by} 296 ${220 + by} Z`} fill="#2A1810" />
        <path d={`M${mx(296)} ${214 + by} C${mx(276)} ${198 + by} ${mx(248)} ${196 + by} ${mx(224)} ${214 + by} C${mx(248)} ${205 + by} ${mx(276)} ${206 + by} ${mx(296)} ${220 + by} Z`} fill="#2A1810" />

        {/* nose */}
        <path d="M322 262 C318 286 312 300 314 310 C318 318 330 318 334 312" stroke="#C98A6C" strokeWidth={3.5} strokeLinecap="round" fill="none" />
        <ellipse cx={324} cy={300} rx={5} ry={9} fill="#fff" opacity={0.3} />

        {/* lips */}
        {m < 0.06 ? (
          <g>
            <path d="M288 348 C300 338 312 335 320 341 C328 335 340 338 352 348 C336 352 304 352 288 348 Z" fill="#B44660" />
            <path d="M290 349 C302 370 338 370 350 349 C334 354 306 354 290 349 Z" fill="#CC5872" />
            <ellipse cx={326} cy={358} rx={9} ry={3.5} fill="#fff" opacity={0.45} />
            <path d="M286 347 Q282 343 284 339 M354 347 Q358 343 356 339" stroke="#B44660" strokeWidth={2.5} strokeLinecap="round" fill="none" />
          </g>
        ) : (
          <g>
            <path d={`M${288 - m * 6} 347 C300 342 340 342 ${352 + m * 6} 347 C346 ${358 + lipDrop} 294 ${358 + lipDrop} ${288 - m * 6} 347 Z`} fill="#5A1726" />
            <path d={`M${294 - m * 3} 348 C306 345 334 345 ${346 + m * 3} 348 L${344 + m * 3} ${354 + m * 3} C332 ${357 + m * 2} 308 ${357 + m * 2} ${296 - m * 3} ${354 + m * 3} Z`} fill="#fff" />
            {m > 0.3 && <ellipse cx={320} cy={352 + lipDrop * 0.85} rx={16 + 6 * m} ry={6 + 4 * m} fill="#D9667A" />}
            <path d={`M${286 - m * 6} 347 C300 336 312 333 320 339 C328 333 340 336 ${354 + m * 6} 347 C336 350 304 350 ${286 - m * 6} 347 Z`} fill="#B44660" />
            <path d={`M${290 - m * 5} ${350 + lipDrop * 0.6} C302 ${364 + lipDrop} 338 ${364 + lipDrop} ${350 + m * 5} ${350 + lipDrop * 0.6} C336 ${358 + lipDrop} 304 ${358 + lipDrop} ${290 - m * 5} ${350 + lipDrop * 0.6} Z`} fill="#CC5872" />
          </g>
        )}

        {/* front hair: rounded hairline, soft curtain bangs, face-framing lengths */}
        <path d="M168 262 C146 118 228 52 320 52 C412 52 494 118 472 262 C458 212 424 166 364 150 Q320 140 276 150 C216 166 182 212 168 262 Z" fill="url(#g-hair-front)" />
        <path d="M322 146 C268 156 222 196 204 256 C194 290 192 326 198 362 C210 306 230 246 262 204 C284 178 306 160 324 154 Z" fill="url(#g-hair-front)" />
        <path d={`M318 146 C${mx(268)} 156 ${mx(222)} 196 ${mx(204)} 256 C${mx(194)} 290 ${mx(192)} 326 ${mx(198)} 362 C${mx(210)} 306 ${mx(230)} 246 ${mx(262)} 204 C${mx(284)} 178 ${mx(306)} 160 316 154 Z`} fill="url(#g-hair-front)" />
        <path d="M170 220 C156 330 168 450 138 620 C186 580 214 480 220 384 C224 320 212 270 204 236 Z" fill="url(#g-hair)" />
        <path d={`M${mx(170)} 220 C${mx(156)} 330 ${mx(168)} 450 ${mx(138)} 620 C${mx(186)} 580 ${mx(214)} 480 ${mx(220)} 384 C${mx(224)} 320 ${mx(212)} 270 ${mx(204)} 236 Z`} fill="url(#g-hair)" />
        {/* AirPod + hoop peek through the hair */}
        <rect x={160} y={262} width={20} height={22} rx={10} fill="#fff" stroke="#D8D8D8" strokeWidth={2} />
        <rect x={164} y={278} width={10} height={34} rx={5} fill="#fff" stroke="#D8D8D8" strokeWidth={2} />
        <circle cx={474} cy={318} r={13} fill="none" stroke="#E2B24C" strokeWidth={4} />
        {/* shine + balayage strands */}
        <path d="M232 92 C262 72 300 66 320 70" stroke="#8A5A36" strokeWidth={6} strokeLinecap="round" fill="none" opacity={0.6} />
        <path d="M184 330 C176 420 170 500 152 590" stroke="#C08A55" strokeWidth={5} strokeLinecap="round" fill="none" opacity={0.55} />
        <path d="M456 330 C464 420 470 500 488 590" stroke="#C08A55" strokeWidth={5} strokeLinecap="round" fill="none" opacity={0.55} />
        <path d="M250 186 C230 214 216 250 208 300" stroke="#7A4E2E" strokeWidth={4} strokeLinecap="round" fill="none" opacity={0.6} />

        {/* sunglasses pushed up on the head */}
        <g transform="rotate(-3 320 104)">
          <path d="M214 108 C210 82 250 76 288 84 C300 88 302 104 296 116 C286 136 232 138 220 126 C214 120 214 114 214 108 Z" fill="url(#g-lens)" stroke="#0A0A0C" strokeWidth={4} />
          <path d={`M${mx(214)} 108 C${mx(210)} 82 ${mx(250)} 76 ${mx(288)} 84 C${mx(300)} 88 ${mx(302)} 104 ${mx(296)} 116 C${mx(286)} 136 ${mx(232)} 138 ${mx(220)} 126 C${mx(214)} 120 ${mx(214)} 114 ${mx(214)} 108 Z`} fill="url(#g-lens)" stroke="#0A0A0C" strokeWidth={4} />
          <path d="M296 98 Q320 88 344 98" stroke="#0A0A0C" strokeWidth={6} fill="none" strokeLinecap="round" />
          <path d="M232 92 L262 88" stroke="#fff" strokeWidth={4} strokeLinecap="round" opacity={0.35} />
          <path d={`M${mx(262)} 88 L${mx(232)} 92`} stroke="#fff" strokeWidth={4} strokeLinecap="round" opacity={0.35} />
        </g>
      </g>

      {/* gesturing arm (blazer sleeve, gold watch) */}
      <g transform={`translate(150 540) rotate(${pose.a1})`}>
        <line x1={0} y1={0} x2={0} y2={-150} stroke={BLAZER} strokeWidth={84} strokeLinecap="round" />
        <g transform={`translate(0 -150) rotate(${pose.a2})`}>
          <line x1={0} y1={0} x2={0} y2={-128} stroke="#1F1F24" strokeWidth={72} strokeLinecap="round" />
          <rect x={-34} y={-146} width={68} height={20} rx={8} fill="#F7F5F1" />
          <rect x={-30} y={-158} width={60} height={14} rx={6} fill="#E2B24C" />
          <g transform={`translate(0 -150) rotate(${pose.a3})`}>
            <Hand kind={pose.hand} />
          </g>
        </g>
      </g>
    </svg>
  );
};
