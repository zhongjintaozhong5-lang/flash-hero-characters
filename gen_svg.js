const fs = require('fs');
const path = require('path');
const OUT = 'D:/ClaudeMCP/projects/flash-hero-characters';

// Generate a detailed SVG character portrait
function svgPortrait(name, body, w=800, h=1000) {
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">
  <defs>
    <filter id="g"><feGaussianBlur stdDeviation="3"/></filter>
    <filter id="gg"><feGaussianBlur stdDeviation="6"/></filter>
    <filter id="gt"><feGaussianBlur stdDeviation="1"/></filter>
  </defs>
  ${body}
</svg>`;
}

// ═══════════════════════════════════════════════════
// FLASH HERO - Digital painting style portrait
// ═══════════════════════════════════════════════════
function flashHeroSVG() {
  return svgPortrait('flash_hero', `
    <!-- Background -->
    <rect width="800" height="1000" fill="#08081a"/>
    <radialGradient id="bgGlow" cx="400" cy="200" r="500">
      <stop offset="0%" stop-color="rgba(255,215,0,0.06)"/>
      <stop offset="100%" stop-color="rgba(0,0,0,0)"/>
    </radialGradient>
    <rect width="800" height="1000" fill="url(#bgGlow)"/>

    <!-- Stars -->
    <g opacity="0.3">
      <circle cx="120" cy="80" r="1.5" fill="#fff"/>
      <circle cx="680" cy="120" r="1" fill="#fff"/>
      <circle cx="200" cy="150" r="1.5" fill="#fff"/>
      <circle cx="600" cy="60" r="1" fill="#fff"/>
      <circle cx="350" cy="40" r="1.5" fill="#fff"/>
      <circle cx="500" cy="100" r="2" fill="#fff" opacity="0.5"/>
      <circle cx="80" cy="200" r="1" fill="#fff"/>
      <circle cx="720" cy="200" r="1.5" fill="#fff"/>
      <circle cx="450" cy="50" r="1" fill="#fff"/>
      <circle cx="280" cy="90" r="1" fill="#fff"/>
      <circle cx="160" cy="300" r="1" fill="#fff" opacity="0.2"/>
      <circle cx="650" cy="280" r="1" fill="#fff" opacity="0.2"/>
    </g>

    <!-- Cape -->
    <path d="M220,380 Q160,550 200,730 Q250,800 400,820 Q550,800 600,730 Q640,550 580,380" fill="#880000" opacity="0.95"/>
    <path d="M220,380 Q160,550 200,730 Q250,800 400,820 Q550,800 600,730 Q640,550 580,380" fill="url(#bgGlow)" opacity="0.1"/>
    <!-- Cape highlights -->
    <path d="M250,400 Q220,580 260,750" fill="none" stroke="rgba(200,50,50,0.3)" stroke-width="20" filter="url(#g)"/>
    <path d="M550,400 Q580,580 540,750" fill="none" stroke="rgba(100,0,0,0.3)" stroke-width="15" filter="url(#g)"/>

    <!-- Torso armor -->
    <path d="M290,320 L260,520 Q260,560 320,570 L480,570 Q540,560 540,520 L510,320Z" fill="#1a1a45"/>
    <path d="M290,320 L260,520 Q260,560 320,570 L480,570 Q540,560 540,520 L510,320Z" fill="none" stroke="rgba(255,215,0,0.1)" stroke-width="1"/>

    <!-- Armor shading -->
    <path d="M290,320 L260,520 Q260,560 320,570 L400,570 L400,320Z" fill="rgba(255,255,255,0.02)"/>
    <path d="M510,320 L540,520 Q540,560 480,570 L400,570 L400,320Z" fill="rgba(0,0,0,0.05)"/>

    <!-- Armor lines -->
    <path d="M270,360 L530,360" stroke="rgba(255,215,0,0.1)" stroke-width="1"/>
    <path d="M275,390 L525,390" stroke="rgba(255,215,0,0.06)" stroke-width="0.5"/>

    <!-- Star emblem -->
    <g filter="url(#gg)" opacity="0.4">
      <polygon points="400,380 412,415 450,415 418,435 428,470 400,450 372,470 382,435 350,415 388,415" fill="#ffd700"/>
    </g>
    <polygon points="400,380 412,415 450,415 418,435 428,470 400,450 372,470 382,435 350,415 388,415" fill="url(#bgGlow)"/>
    <polygon points="400,380 412,415 450,415 418,435 428,470 400,450 372,470 382,435 350,415 388,415" fill="#ffd700" opacity="0.9"/>
    <polygon points="400,385 410,415 444,415 416,432 424,462 400,445 376,462 384,432 356,415 390,415" fill="#ffe680" opacity="0.4"/>
    <circle cx="400" cy="425" r="8" fill="rgba(255,255,255,0.15)"/>

    <!-- Belt -->
    <rect x="270" y="570" width="260" height="18" rx="3" fill="#0d0d22"/>
    <rect x="270" y="570" width="260" height="18" rx="3" fill="none" stroke="#ffd700" stroke-width="1"/>
    <rect x="385" y="568" width="30" height="22" rx="3" fill="#ffd700"/>
    <rect x="390" y="573" width="20" height="12" rx="1" fill="#cc8800"/>

    <!-- Legs -->
    <path d="M285,588 L280,720 L320,720 L325,588Z" fill="#1a1a45"/>
    <path d="M475,588 L480,720 L520,720 L515,588Z" fill="#1a1a45"/>

    <!-- Knee guards -->
    <ellipse cx="302" cy="640" rx="22" ry="14" fill="#252560" stroke="#ffd700" stroke-width="1"/>
    <ellipse cx="498" cy="640" rx="22" ry="14" fill="#252560" stroke="#ffd700" stroke-width="1"/>

    <!-- Boots -->
    <path d="M278,712 L272,745 L325,745 L325,720Z" fill="#0a0a1a"/>
    <path d="M475,720 L475,745 L528,745 L522,712Z" fill="#0a0a1a"/>
    <line x1="280" y1="725" x2="320" y2="725" stroke="#ffd700" stroke-width="1.5"/>
    <line x1="480" y1="725" x2="520" y2="725" stroke="#ffd700" stroke-width="1.5"/>

    <!-- Arms -->
    <g transform="translate(280,340) rotate(12)">
      <rect x="-8" y="0" width="20" height="130" rx="4" fill="#1a1a45"/>
    </g>
    <g transform="translate(530,340) rotate(-35)">
      <rect x="-10" y="0" width="22" height="100" rx="4" fill="#1a1a45"/>
    </g>

    <!-- Shoulder pads -->
    <ellipse cx="295" cy="345" rx="24" ry="16" fill="#252560" stroke="#ffd700" stroke-width="1.5"/>
    <ellipse cx="505" cy="345" rx="24" ry="16" fill="#252560" stroke="#ffd700" stroke-width="1.5"/>

    <!-- Energy orb -->
    <radialGradient id="orb" cx="560" cy="265" r="50">
      <stop offset="0%" stop-color="rgba(255,255,255,0.95)"/>
      <stop offset="25%" stop-color="rgba(255,215,0,0.6)"/>
      <stop offset="60%" stop-color="rgba(255,200,0,0.2)"/>
      <stop offset="100%" stop-color="rgba(255,200,0,0)"/>
    </radialGradient>
    <circle cx="560" cy="265" r="50" fill="url(#orb)" filter="url(#gg)"/>
    <circle cx="560" cy="265" r="20" fill="rgba(255,255,255,0.5)" filter="url(#g)"/>

    <!-- Orb rays -->
    <g stroke="rgba(255,215,0,0.15)" stroke-width="1.5" opacity="0.6">
      <line x1="560" y1="210" x2="560" y2="185"/>
      <line x1="560" y1="320" x2="560" y2="345"/>
      <line x1="505" y1="265" x2="480" y2="265"/>
      <line x1="615" y1="265" x2="640" y2="265"/>
      <line x1="520" y1="225" x2="502" y2="207"/>
      <line x1="600" y1="305" x2="618" y2="323"/>
      <line x1="600" y1="225" x2="618" y2="207"/>
      <line x1="520" y1="305" x2="502" y2="323"/>
    </g>

    <!-- Collar -->
    <path d="M305,320 L370,290 L435,320 L400,310 L370,306 L340,310Z" fill="#252560" stroke="#ffd700" stroke-width="1"/>

    <!-- Neck -->
    <rect x="350" y="275" width="40" height="28" rx="4" fill="#d4a080"/>
    <rect x="378" y="278" width="16" height="22" fill="rgba(0,0,0,0.08)"/>

    <!-- Face -->
    <ellipse cx="365" cy="205" rx="62" ry="80" fill="#e8c4a0"/>
    <!-- Face shade -->
    <ellipse cx="400" cy="215" rx="35" ry="72" fill="rgba(0,0,0,0.04)"/>
    <!-- Face highlight -->
    <ellipse cx="330" cy="210" rx="20" ry="60" fill="rgba(255,215,0,0.02)"/>

    <!-- Hair base -->
    <path d="M300,190 Q290,135 365,125 Q440,135 430,190 Q420,165 398,155 Q365,148 332,155 Q310,165 300,190Z" fill="#12122a"/>
    <!-- Hair volume -->
    <path d="M300,190 Q295,160 310,145 Q330,132 365,128 Q400,132 420,145 Q435,160 430,190" fill="#1a1a3a" opacity="0.7"/>
    <!-- Hair wisps -->
    <path d="M305,185 Q300,150 315,140" fill="none" stroke="#252550" stroke-width="2" opacity="0.5"/>
    <path d="M425,185 Q430,150 415,140" fill="none" stroke="#252550" stroke-width="2" opacity="0.5"/>

    <!-- Headband -->
    <g filter="url(#gt)">
      <path d="M308,188 L333,180 L355,177 L377,180 L402,188" stroke="#ffd700" stroke-width="3" fill="none"/>
    </g>
    <!-- Crown gems -->
    <circle cx="355" cy="175" r="6" fill="#ffd700"/>
    <circle cx="355" cy="175" r="3" fill="#fff" opacity="0.5"/>
    <circle cx="333" cy="180" r="3" fill="#ffd700" opacity="0.7"/>
    <circle cx="377" cy="180" r="3" fill="#ffd700" opacity="0.7"/>

    <!-- Eyes -->
    <!-- Left eye -->
    <ellipse cx="338" cy="202" rx="14" ry="10" fill="#fff"/>
    <ellipse cx="341" cy="202" rx="9" ry="8" fill="#006688"/>
    <ellipse cx="341" cy="202" rx="6" ry="7" fill="#003355"/>
    <circle cx="341" cy="202" r="3.5" fill="#000"/>
    <circle cx="338" cy="199" r="3" fill="#fff"/>
    <circle cx="344" cy="204" r="1.5" fill="#fff" opacity="0.6"/>
    <!-- Right eye -->
    <ellipse cx="392" cy="202" rx="14" ry="10" fill="#fff"/>
    <ellipse cx="389" cy="202" rx="9" ry="8" fill="#006688"/>
    <ellipse cx="389" cy="202" rx="6" ry="7" fill="#003355"/>
    <circle cx="389" cy="202" r="3.5" fill="#000"/>
    <circle cx="386" cy="199" r="3" fill="#fff"/>
    <circle cx="392" cy="204" r="1.5" fill="#fff" opacity="0.6"/>

    <!-- Eye glow -->
    <ellipse cx="338" cy="202" rx="16" ry="12" fill="rgba(0,229,255,0.08)" filter="url(#g)"/>
    <ellipse cx="392" cy="202" rx="16" ry="12" fill="rgba(0,229,255,0.08)" filter="url(#g)"/>

    <!-- Eyeliner -->
    <path d="M326,200 L350,200" stroke="#1a1a2e" stroke-width="1"/>
    <path d="M380,200 L404,200" stroke="#1a1a2e" stroke-width="1"/>

    <!-- Eyebrows -->
    <path d="M323,188 Q340,180 355,187" stroke="#0d0d1a" stroke-width="2.5" fill="none" stroke-linecap="round"/>
    <path d="M375,187 Q390,180 407,188" stroke="#0d0d1a" stroke-width="2.5" fill="none" stroke-linecap="round"/>

    <!-- Nose -->
    <path d="M365,208 Q368,222 370,230 L374,230" stroke="#c0a080" stroke-width="1" fill="none"/>
    <ellipse cx="361" cy="229" rx="2.5" ry="1.5" fill="#b09070"/>
    <ellipse cx="372" cy="229" rx="2.5" ry="1.5" fill="#b09070"/>

    <!-- Mouth -->
    <path d="M350,242 Q365,250 382,242" stroke="#c07050" stroke-width="1.5" fill="none"/>
    <path d="M356,246 Q365,249 376,246" stroke="#b06040" stroke-width="1" fill="none"/>

    <!-- Chin -->
    <path d="M310,228 Q320,278 355,288 Q390,278 420,228" stroke="rgba(0,0,0,0.06)" stroke-width="1" fill="none"/>
    <!-- Jaw -->
    <path d="M308,210 Q315,270 355,282 Q395,270 422,210" stroke="rgba(0,0,0,0.1)" stroke-width="1.5" fill="none"/>

    <!-- Energy particles -->
    <circle cx="150" cy="300" r="2" fill="#ffd700" opacity="0.4"><animate attributeName="opacity" values="0.1;0.5;0.1" dur="3s" repeatCount="indefinite"/></circle>
    <circle cx="650" cy="400" r="2.5" fill="#ffd700" opacity="0.3"><animate attributeName="opacity" values="0.1;0.4;0.1" dur="4s" repeatCount="indefinite"/></circle>
    <circle cx="180" cy="500" r="1.5" fill="#ffd700" opacity="0.35"><animate attributeName="opacity" values="0.05;0.35;0.05" dur="3.5s" repeatCount="indefinite"/></circle>
    <circle cx="620" cy="550" r="2" fill="#ffd700" opacity="0.25"><animate attributeName="opacity" values="0.1;0.3;0.1" dur="2.5s" repeatCount="indefinite"/></circle>
    <circle cx="130" cy="650" r="1.5" fill="#ffd700" opacity="0.3"/>
    <circle cx="680" cy="200" r="2" fill="#ffd700" opacity="0.2"/>
    <circle cx="250" cy="750" r="1.5" fill="#ffd700" opacity="0.15"/>
    <circle cx="550" cy="700" r="2.5" fill="#ffd700" opacity="0.2"/>

    <!-- Title -->
    <g transform="translate(365,860)">
      <text x="0" y="0" text-anchor="middle" font-family="'Microsoft YaHei','SimHei',sans-serif" font-weight="bold" font-size="30" fill="#ffd700" filter="url(#gt)">闪光奇侠</text>
      <text x="0" y="24" text-anchor="middle" font-family="sans-serif" font-size="13" fill="rgba(255,215,0,0.35)">FLASH HERO · 凌天</text>
    </g>
  `);
}

// ═══════════════════════════════════════════════════
// GENERATE ALL
// ═══════════════════════════════════════════════════
const svgs = {
  'flash_hero': flashHeroSVG()
};

for(const [name, svg] of Object.entries(svgs)) {
  const fp = path.join(OUT, `${name}.svg`);
  fs.writeFileSync(fp, svg);
  console.log(`✓ ${name}.svg (${(svg.length/1024).toFixed(0)} KB)`);
}
