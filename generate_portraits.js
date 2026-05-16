const { createCanvas, loadImage } = require('canvas');
const fs = require('fs');
const path = require('path');

const OUT = 'D:/ClaudeMCP/projects/flash-hero-characters';
const W = 800, H = 1000;

function grad(ctx, x1, y1, x2, y2, stops) {
  const g = ctx.createLinearGradient(x1, y1, x2, y2);
  stops.forEach(s => g.addColorStop(s.p, s.c));
  return g;
}

function radGrad(ctx, x, y, r, stops) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  stops.forEach(s => g.addColorStop(s.p, s.c));
  return g;
}

// ═══ Helper: realistic skin overlay ═══
function skinTone(ctx, x, y, w, h, base) {
  ctx.fillStyle = base;
  ctx.beginPath();
  ctx.ellipse(x, y, w, h, 0, 0, Math.PI * 2);
  ctx.fill();
}

// ═══ 1. Flash Hero ═══
function drawFlashHero(ctx) {
  // BG
  const bg = grad(ctx, 0, 0, 0, H, [{p:0,c:'#0a0a1e'},{p:1,c:'#150505'}]);
  ctx.fillStyle = bg; ctx.fillRect(0,0,W,H);
  // Glow halo
  const halo = radGrad(ctx, 400, 300, 400, [{p:0,c:'rgba(255,215,0,0.06)'},{p:1,c:'rgba(255,215,0,0)'}]);
  ctx.fillStyle = halo; ctx.fillRect(0,0,W,H);

  // Body
  const suitC = '#1a1a3a';
  const goldC = '#ffd700';
  const redC = '#cc0000';

  // Cape
  ctx.shadowColor = 'rgba(255,0,0,0.15)'; ctx.shadowBlur = 30;
  ctx.fillStyle = redC;
  ctx.beginPath();
  ctx.moveTo(320, 280); ctx.quadraticCurveTo(280, 400, 250, 550);
  ctx.quadraticCurveTo(240, 620, 280, 700); ctx.quadraticCurveTo(340, 740, 400, 700);
  ctx.quadraticCurveTo(440, 620, 430, 550); ctx.quadraticCurveTo(400, 400, 360, 280);
  ctx.fill();
  ctx.shadowBlur = 0;

  // Torso
  ctx.fillStyle = suitC;
  ctx.beginPath();
  ctx.moveTo(320, 280);
  ctx.lineTo(310, 450); ctx.quadraticCurveTo(310, 470, 340, 480);
  ctx.lineTo(380, 480); ctx.quadraticCurveTo(400, 470, 400, 450);
  ctx.lineTo(390, 280);
  ctx.fill();

  // Chest gold trim
  ctx.strokeStyle = goldC; ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.moveTo(320, 300); ctx.lineTo(390, 300); ctx.stroke();
  // Star emblem
  ctx.shadowColor = 'rgba(255,215,0,0.5)'; ctx.shadowBlur = 15;
  ctx.fillStyle = goldC;
  const cx=355, cy=350, or=28, ir=12, pts=5;
  ctx.beginPath();
  for(let i=0; i<pts*2; i++) {
    const r = i%2===0 ? or : ir;
    const a = i*Math.PI/pts - Math.PI/2;
    const px = cx + Math.cos(a)*r, py = cy + Math.sin(a)*r;
    i===0 ? ctx.moveTo(px,py) : ctx.lineTo(px,py);
  }
  ctx.closePath(); ctx.fill();
  ctx.shadowBlur = 0;

  // Waist
  ctx.fillStyle = '#111128';
  ctx.fillRect(310, 470, 90, 14);

  // Legs
  ctx.fillStyle = suitC;
  ctx.fillRect(315, 484, 35, 180);
  ctx.fillRect(360, 484, 35, 180);
  // Knee guards
  ctx.fillStyle = '#222244'; ctx.strokeStyle = goldC; ctx.lineWidth = 1;
  ctx.beginPath(); ctx.ellipse(332, 560, 16, 10, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.ellipse(378, 560, 16, 10, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();

  // Boots
  ctx.fillStyle = '#0a0a1a';
  ctx.fillRect(310, 650, 42, 40);
  ctx.fillRect(358, 650, 42, 40);
  ctx.strokeStyle = goldC; ctx.lineWidth = 1;
  ctx.strokeRect(312, 660, 38, 2);
  ctx.strokeRect(360, 660, 38, 2);

  // Arms
  ctx.fillStyle = suitC;
  // Left (down)
  ctx.save(); ctx.translate(310, 290); ctx.rotate(0.12);
  ctx.fillRect(-10, 0, 18, 140);
  ctx.restore();
  // Right (raised)
  ctx.save(); ctx.translate(400, 290); ctx.rotate(-0.35);
  ctx.fillRect(-10, 0, 18, 100);
  ctx.restore();

  // Shoulder pads
  ctx.fillStyle = '#222244'; ctx.strokeStyle = goldC; ctx.lineWidth = 1;
  ctx.beginPath(); ctx.ellipse(318, 282, 18, 12, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.ellipse(392, 282, 18, 12, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();

  // Right hand + orb
  ctx.shadowColor = 'rgba(255,215,0,0.6)'; ctx.shadowBlur = 30;
  const orbG = radGrad(ctx, 420, 220, 30, [{p:0,c:'#fff'},{p:0.4,c:'#ffd700'},{p:1,c:'rgba(255,215,0,0)'}]);
  ctx.fillStyle = orbG;
  ctx.beginPath(); ctx.ellipse(420, 220, 28, 28, 0, 0, Math.PI*2); ctx.fill();
  // Orb rays
  ctx.strokeStyle = 'rgba(255,215,0,0.3)'; ctx.lineWidth = 1.5;
  for(let a=0; a<8; a++) {
    const angle = a*Math.PI/4;
    ctx.beginPath();
    ctx.moveTo(420+Math.cos(angle)*30, 220+Math.sin(angle)*30);
    ctx.lineTo(420+Math.cos(angle)*45, 220+Math.sin(angle)*45);
    ctx.stroke();
  }

  // Neck
  ctx.fillStyle = '#d4a080';
  ctx.fillRect(348, 256, 14, 20);

  // Head
  ctx.shadowBlur = 0;
  ctx.fillStyle = '#e8c4a0';
  ctx.beginPath(); ctx.ellipse(355, 215, 38, 46, 0, 0, Math.PI*2); ctx.fill();

  // Hair
  ctx.fillStyle = '#1a1a2e';
  ctx.beginPath();
  ctx.moveTo(318, 210); ctx.quadraticCurveTo(315, 165, 355, 158);
  ctx.quadraticCurveTo(395, 165, 392, 210);
  ctx.quadraticCurveTo(385, 190, 370, 182);
  ctx.quadraticCurveTo(355, 178, 340, 182);
  ctx.quadraticCurveTo(325, 190, 318, 210);
  ctx.fill();

  // Headband/crown
  ctx.strokeStyle = goldC; ctx.lineWidth = 3;
  ctx.shadowColor = 'rgba(255,215,0,0.4)'; ctx.shadowBlur = 10;
  ctx.beginPath();
  ctx.moveTo(320, 195); ctx.lineTo(335, 188); ctx.lineTo(355, 186);
  ctx.lineTo(375, 188); ctx.lineTo(390, 195);
  ctx.stroke();
  ctx.shadowBlur = 0;

  // Eyes (glowing)
  const eyeG = radGrad(ctx, 345, 210, 8, [{p:0,c:'#fff'},{p:1,c:'#00ffff'}]);
  ctx.fillStyle = eyeG;
  ctx.shadowColor = 'rgba(0,255,255,0.5)'; ctx.shadowBlur = 12;
  ctx.beginPath(); ctx.ellipse(343, 210, 8, 4, 0, 0, Math.PI*2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(367, 210, 8, 4, 0, 0, Math.PI*2); ctx.fill();
  ctx.shadowBlur = 0;

  // Eyebrows
  ctx.strokeStyle = '#1a1a2e'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(332, 202); ctx.lineTo(350, 205); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(360, 205); ctx.lineTo(378, 202); ctx.stroke();

  // Nose
  ctx.strokeStyle = '#c0a080'; ctx.lineWidth = 0.8;
  ctx.beginPath(); ctx.moveTo(355, 212); ctx.lineTo(355, 222); ctx.lineTo(358, 222); ctx.stroke();

  // Mouth
  ctx.strokeStyle = '#b08060'; ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.moveTo(346, 232); ctx.quadraticCurveTo(355, 238, 364, 232); ctx.stroke();

  // Jaw line
  ctx.strokeStyle = '#1a1a2e'; ctx.lineWidth = 1;
  ctx.beginPath(); ctx.moveTo(318, 228); ctx.quadraticCurveTo(320, 252, 340, 262);
  ctx.quadraticCurveTo(355, 266, 370, 262);
  ctx.quadraticCurveTo(390, 252, 392, 228);
  ctx.stroke();

  // Title
  ctx.shadowColor = 'rgba(255,215,0,0.3)'; ctx.shadowBlur = 10;
  ctx.fillStyle = '#ffd700'; ctx.font = 'bold 32px "Noto Serif SC", serif';
  ctx.textAlign = 'center';
  ctx.fillText('闪光奇侠', 355, 860);
  ctx.fillStyle = 'rgba(255,215,0,0.4)'; ctx.font = '14px sans-serif';
  ctx.fillText('FLASH HERO · 凌天', 355, 890);
  ctx.shadowBlur = 0;
}

// ═══ DRAW ALL ═══
function render(name, drawFn) {
  console.log(`Rendering ${name}...`);
  const canvas = createCanvas(W, H);
  const ctx = canvas.getContext('2d');
  drawFn(ctx);
  const buf = canvas.toBuffer('image/png');
  fs.writeFileSync(path.join(OUT, `${name}.png`), buf);
  console.log(`  ✓ ${name}.png saved (${(buf.length/1024).toFixed(0)} KB)`);
}

// Create tasks
const tasks = [
  ['flash_hero', drawFlashHero],
  // ['dark_knight', drawDarkKnight],
  // ['ice_sweetheart', drawIceSweetheart],
  // ['bay_doctor', drawBayDoctor],
  // ['iron_general', drawIronGeneral],
  // ['phantom_witch', drawPhantomWitch],
  // ['hell_hound', drawHellHound],
];

render('flash_hero', drawFlashHero);
