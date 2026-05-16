const { createCanvas } = require('canvas');
const fs = require('fs');
const path = require('path');
const OUT = 'D:/ClaudeMCP/projects/flash-hero-characters';

function lg(ctx, x1,y1,x2,y2, stops) {
  const g = ctx.createLinearGradient(x1,y1,x2,y2);
  stops.forEach(s => g.addColorStop(s[0],s[1])); return g;
}
function rg(ctx, x,y,r, stops) {
  const g = ctx.createRadialGradient(x,y,0,x,y,r);
  stops.forEach(s => g.addColorStop(s[0],s[1])); return g;
}
function el(ctx, x,y,rx,ry) { ctx.beginPath(); ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2); }
function q(ctx, pts) {
  ctx.beginPath();
  pts.forEach((p,i) => i===0 ? ctx.moveTo(p[0],p[1]) : ctx.lineTo(p[0],p[1]));
  ctx.closePath();
}

// ═══════════════════════════════════════════════
// FLASH HERO
// ═══════════════════════════════════════════════
function drawFlashHero(c, W, H) {
  // Dark night sky background
  const bg = lg(c, 0,0,0,H, [[0,'#0a0a1e'],[0.6,'#050510'],[1,'#0a0505']]);
  c.fillStyle = bg; c.fillRect(0,0,W,H);

  // Stars
  for(let i=0; i<80; i++) {
    const x = Math.random()*W, y = Math.random()*H*0.6;
    const s = 0.5+Math.random()*1.5, a = 0.1+Math.random()*0.4;
    c.fillStyle = `rgba(255,255,255,${a})`; el(c,x,y,s,s); c.fill();
  }

  // Golden backlight
  const glow = rg(c, 400,200,600, [[0,'rgba(255,215,0,0.08)'],[0.4,'rgba(255,200,0,0.03)'],[1,'rgba(0,0,0,0)']]);
  c.fillStyle = glow; c.fillRect(0,0,W,H);

  // ── Cape ──
  c.shadowColor = 'rgba(200,0,0,0.15)'; c.shadowBlur = 50;
  const cape = lg(c, 200,400,500,800, [[0,'#8b0000'],[0.4,'#cc1111'],[0.7,'#aa0000'],[1,'#550000']]);
  c.fillStyle = cape;
  q(c,[[200,400],[160,600],[200,780],[400,820],[600,780],[640,600],[600,400]]);
  c.fill();

  // Cape highlight
  c.shadowBlur = 0;
  c.fillStyle = 'rgba(255,50,50,0.08)';
  q(c,[[250,420],[220,600],[260,750],[400,780]]); c.fill();

  // ── Torso ──
  c.shadowColor = 'rgba(0,0,0,0.3)'; c.shadowBlur = 20;
  const suit = lg(c, 250,300,550,600, [[0,'#252560'],[0.5,'#1a1a45'],[1,'#0f0f2a']]);
  c.fillStyle = suit;
  q(c,[[280,320],[250,520],[260,570],[320,580],[480,580],[540,570],[550,520],[520,320]]);
  c.fill();

  // Armor plates
  c.shadowBlur = 0;
  c.strokeStyle = 'rgba(255,215,0,0.12)'; c.lineWidth = 1;
  c.beginPath(); c.moveTo(290,350); c.lineTo(510,350); c.stroke();
  c.beginPath(); c.moveTo(290,370); c.lineTo(510,370); c.stroke();

  // Gold trim
  c.strokeStyle = 'rgba(255,215,0,0.2)'; c.lineWidth = 1.5;
  c.strokeRect(295,325,210,3);

  // ── Star emblem ──
  c.shadowColor = 'rgba(255,215,0,0.5)'; c.shadowBlur = 30;
  const star = rg(c, 370,410,40, [[0,'#fff'],[0.2,'#ffd700'],[0.6,'#ffaa00'],[1,'#cc7700']]);
  c.fillStyle = star;
  const cx=370, cy=410, or=38, ir=16, pts=5;
  c.beginPath();
  for(let i=0; i<pts*2; i++) {
    const r=i%2===0?or:ir, a=i*Math.PI/pts-Math.PI/2;
    const x=cx+Math.cos(a)*r, y=cy+Math.sin(a)*r;
    i===0?c.moveTo(x,y):c.lineTo(x,y);
  }
  c.closePath(); c.fill();

  // Star center glow
  c.shadowBlur = 40;
  const core = rg(c, 370,410,15, [[0,'rgba(255,255,255,0.6)'],[1,'rgba(255,215,0,0)']]);
  c.fillStyle = core; el(c,370,410,15,15); c.fill();
  c.shadowBlur = 0;

  // ── Belt ──
  c.fillStyle = '#111128'; c.strokeStyle = '#ffd700'; c.lineWidth = 1;
  c.fillRect(265, 530, 270, 16);
  c.strokeRect(265, 530, 270, 16);
  // Buckle
  c.fillStyle = '#ffd700';
  c.fillRect(380, 528, 40, 20);

  // ── Legs ──
  c.shadowBlur = 0;
  c.fillStyle = '#1a1a45';
  c.fillRect(285, 546, 45, 140);
  c.fillRect(380, 546, 45, 140);

  // Knee guards
  c.fillStyle = '#252560'; c.strokeStyle = '#ffd700'; c.lineWidth = 1;
  el(c, 308, 620, 22, 14); c.fill(); c.stroke();
  el(c, 402, 620, 22, 14); c.fill(); c.stroke();

  // Boots
  c.fillStyle = '#0a0a1a';
  q(c,[[280,680],[275,720],[310,720],[315,686]]); c.fill();
  q(c,[[395,686],[400,720],[435,720],[430,680]]); c.fill();
  c.strokeStyle = '#ffd700'; c.lineWidth = 1;
  c.strokeRect(278, 692, 34, 2);
  c.strokeRect(398, 692, 34, 2);

  // ── Arms ──
  c.fillStyle = '#1a1a45';
  // Left arm
  c.save(); c.translate(275, 330); c.rotate(0.15);
  c.fillRect(-8, 0, 20, 130); c.restore();
  // Right arm (raised)
  c.save(); c.translate(535, 330); c.rotate(-0.4);
  c.fillRect(-10, 0, 22, 100); c.restore();

  // Shoulder pads
  c.fillStyle = '#252560'; c.strokeStyle = '#ffd700'; c.lineWidth = 1.5;
  el(c, 285, 335, 24, 16); c.fill(); c.stroke();
  el(c, 525, 335, 24, 16); c.fill(); c.stroke();

  // ── Orb ──
  c.shadowColor = 'rgba(255,215,0,0.6)'; c.shadowBlur = 50;
  const orb = rg(c, 560, 260, 50, [[0,'rgba(255,255,255,0.9)'],[0.3,'rgba(255,215,0,0.5)'],[1,'rgba(255,215,0,0)']]);
  c.fillStyle = orb; el(c, 560, 260, 45, 45); c.fill();
  // Inner bright core
  c.shadowBlur = 60;
  c.fillStyle = 'rgba(255,255,255,0.6)'; el(c, 560, 260, 18, 18); c.fill();
  c.shadowBlur = 0;

  // Orb rays
  c.strokeStyle = 'rgba(255,215,0,0.2)'; c.lineWidth = 1.5;
  for(let a=0; a<12; a++) {
    const angle = a*Math.PI/6;
    c.beginPath();
    c.moveTo(560+Math.cos(angle)*50, 260+Math.sin(angle)*50);
    c.lineTo(560+Math.cos(angle)*70, 260+Math.sin(angle)*70);
    c.stroke();
  }

  // ── Collar ──
  c.shadowBlur = 0;
  c.fillStyle = '#252560'; c.strokeStyle = '#ffd700'; c.lineWidth = 1;
  q(c,[[300,315],[370,285],[440,315],[400,305],[370,300],[340,305]]);
  c.fill(); c.stroke();

  // ── Neck ──
  c.fillStyle = '#d4a080';
  c.fillRect(348, 275, 44, 28);

  // Neck shadow
  c.fillStyle = 'rgba(0,0,0,0.1)';
  c.fillRect(380, 278, 18, 25);

  // ── Face base ──
  c.shadowBlur = 0;
  const skin = lg(c, 310,130,440,290, [[0,'#f5d5b8'],[0.5,'#e8c4a0'],[1,'#d4a080']]);
  c.fillStyle = skin; el(c, 370, 205, 65, 82); c.fill();

  // Face shadow (right)
  c.fillStyle = 'rgba(0,0,0,0.06)';
  el(c, 405, 215, 32, 72); c.fill();

  // Face highlight (left)
  c.fillStyle = 'rgba(255,215,0,0.03)';
  el(c, 335, 210, 25, 65); c.fill();

  // ── Hair ──
  const hair = lg(c, 310,120,440,220, [[0,'#1a1a3a'],[0.5,'#12122a'],[1,'#0a0a1a']]);
  c.fillStyle = hair;
  c.beginPath();
  c.moveTo(305, 190); c.quadraticCurveTo(295, 135, 370, 125);
  c.quadraticCurveTo(445, 135, 435, 190);
  c.quadraticCurveTo(425, 165, 400, 155);
  c.quadraticCurveTo(370, 150, 340, 155);
  c.quadraticCurveTo(315, 165, 305, 190);
  c.fill();

  // Hair highlights
  c.strokeStyle = 'rgba(60,60,120,0.2)'; c.lineWidth = 1.5;
  for(let i=0; i<10; i++) {
    const x = 320 + i*12, w = 3 + Math.random()*2;
    c.beginPath();
    c.moveTo(x-w, 170); c.quadraticCurveTo(x, 148, x+w-2, 142);
    c.stroke();
  }

  // Hair strand details
  c.strokeStyle = 'rgba(30,30,60,0.4)'; c.lineWidth = 1;
  for(let i=0; i<6; i++) {
    const x = 330 + i*14;
    c.beginPath();
    c.moveTo(x, 160); c.quadraticCurveTo(x-3, 140, x+2, 135);
    c.stroke();
  }

  // ── Headband ──
  c.shadowColor = 'rgba(255,215,0,0.4)'; c.shadowBlur = 15;
  c.strokeStyle = '#ffd700'; c.lineWidth = 3;
  c.beginPath();
  c.moveTo(308, 188); c.lineTo(333, 180); c.lineTo(355, 177);
  c.lineTo(377, 180); c.lineTo(402, 188);
  c.stroke();

  // Center gem
  const gem = rg(c, 355, 175, 8, [[0,'#fff'],[0.4,'#ffd700'],[1,'#ff8c00']]);
  c.fillStyle = gem; el(c, 355, 175, 7, 5); c.fill();
  c.shadowBlur = 0;

  // Side gems
  c.fillStyle = '#ffd700'; el(c, 333, 180, 4, 3); c.fill();
  el(c, 377, 180, 4, 3); c.fill();

  // ── Eyes ──
  // Left eye - white
  c.fillStyle = '#fff'; el(c, 343, 202, 15, 11); c.fill();
  // Iris
  const irisL = rg(c, 346, 202, 9, [[0,'#00e5ff'],[0.7,'#0077aa'],[1,'#003355']]);
  c.fillStyle = irisL; el(c, 346, 202, 9, 8); c.fill();
  // Pupil
  c.fillStyle = '#000'; el(c, 346, 202, 4, 6); c.fill();
  // Catchlight
  c.fillStyle = '#fff'; el(c, 343, 199, 3, 3); c.fill();
  el(c, 349, 203, 1.5, 1.5); c.fill();

  // Right eye
  c.fillStyle = '#fff'; el(c, 397, 202, 15, 11); c.fill();
  const irisR = rg(c, 394, 202, 9, [[0,'#00e5ff'],[0.7,'#0077aa'],[1,'#003355']]);
  c.fillStyle = irisR; el(c, 394, 202, 9, 8); c.fill();
  c.fillStyle = '#000'; el(c, 394, 202, 4, 6); c.fill();
  c.fillStyle = '#fff'; el(c, 391, 199, 3, 3); c.fill();
  el(c, 397, 203, 1.5, 1.5); c.fill();

  // Eye glow
  c.shadowColor = 'rgba(0,229,255,0.3)'; c.shadowBlur = 20;
  c.fillStyle = 'rgba(0,229,255,0.08)';
  el(c, 343, 202, 18, 13); c.fill();
  el(c, 397, 202, 18, 13); c.fill();
  c.shadowBlur = 0;

  // Eyeliner
  c.strokeStyle = '#1a1a2e'; c.lineWidth = 1;
  c.beginPath(); c.moveTo(332, 200); c.lineTo(354, 200); c.stroke();
  c.beginPath(); c.moveTo(386, 200); c.lineTo(408, 200); c.stroke();

  // ── Eyebrows ──
  c.strokeStyle = '#0d0d1a'; c.lineWidth = 2.5;
  c.beginPath(); c.moveTo(328, 188); c.quadraticCurveTo(345, 180, 360, 187); c.stroke();
  c.beginPath(); c.moveTo(380, 187); c.quadraticCurveTo(395, 180, 412, 188); c.stroke();

  // ── Nose ──
  c.strokeStyle = '#c0a080'; c.lineWidth = 1;
  c.beginPath(); c.moveTo(370, 208);
  c.quadraticCurveTo(373, 222, 375, 230);
  c.lineTo(379, 230); c.stroke();

  // Nostrils
  c.fillStyle = '#b09070';
  el(c, 365, 229, 3, 2); c.fill();
  el(c, 377, 229, 3, 2); c.fill();

  // ── Mouth ──
  c.strokeStyle = '#c07050'; c.lineWidth = 1.5;
  c.beginPath(); c.moveTo(354, 242);
  c.quadraticCurveTo(370, 250, 386, 242); c.stroke();
  c.strokeStyle = '#b06040'; c.lineWidth = 1;
  c.beginPath(); c.moveTo(360, 246); c.quadraticCurveTo(370, 249, 380, 246); c.stroke();

  // ── Chin ──
  c.strokeStyle = 'rgba(0,0,0,0.06)'; c.lineWidth = 1;
  c.beginPath(); c.moveTo(312, 228);
  c.quadraticCurveTo(320, 278, 355, 288);
  c.quadraticCurveTo(390, 278, 428, 228);
  c.stroke();

  // ── Jaw ──
  c.strokeStyle = 'rgba(0,0,0,0.1)'; c.lineWidth = 1.5;
  c.beginPath();
  c.moveTo(310, 210);
  c.quadraticCurveTo(315, 270, 355, 282);
  c.quadraticCurveTo(395, 270, 430, 210);
  c.stroke();

  // ── Particles ──
  for(let i=0; i<40; i++) {
    const x = 100+Math.random()*600, y = 50+Math.random()*750;
    const s = 1+Math.random()*3, a = 0.05+Math.random()*0.25;
    c.shadowColor = 'rgba(255,215,0,0.2)'; c.shadowBlur = 10;
    c.fillStyle = `rgba(255,215,0,${a})`;
    el(c, x, y, s, s); c.fill();
  }
  c.shadowBlur = 0;

  // ── Title ──
  c.shadowColor = 'rgba(255,215,0,0.3)'; c.shadowBlur = 10;
  c.fillStyle = '#ffd700';
  c.font = 'bold 30px "Microsoft YaHei", "SimHei", sans-serif';
  c.textAlign = 'center'; c.textBaseline = 'bottom';
  c.fillText('闪光奇侠', 370, 845);
  c.shadowBlur = 0;
  c.fillStyle = 'rgba(255,215,0,0.35)';
  c.font = '13px "Microsoft YaHei", sans-serif';
  c.fillText('FLASH HERO · 凌天', 370, 870);
}

// ═══════════════════════════════════════════════
// RENDER ALL CHARACTERS
// ═══════════════════════════════════════════════
const characters = [
  ['flash_hero', drawFlashHero],
  // Add more here
];

for(const [name, fn] of characters) {
  console.log(`Rendering ${name}...`);
  const canvas = createCanvas(800, 1000);
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = true;
  ctx.imageSmoothingQuality = 'high';
  fn(ctx, 800, 1000);
  const buf = canvas.toBuffer('image/png');
  const fp = path.join(OUT, `${name}.png`);
  fs.writeFileSync(fp, buf);
  const size = (buf.length/1024).toFixed(0);
  console.log(`  ✓ ${name}.png (${size} KB)`);
}
console.log('All done!');
