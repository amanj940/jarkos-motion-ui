/* JARKOS Motion Engine v2.0.0 */
(function () {
  const THEMES = ['waves', 'hud', 'glass', 'core3d', 'neural', 'nebula', 'holo'];
  let mode = localStorage.getItem('jk_mode') || 'waves';
  let activeTheme = mode === 'auto' ? 'waves' : mode;
  let autoTimer = null;
  // Reduced-motion users still see the canvas; it just animates slowly.
  const REDUCED = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

  let canvas = document.getElementById('jk-motion-canvas');
  if (!canvas) {
    canvas = document.createElement('canvas');
    canvas.id = 'jk-motion-canvas';
    document.body.prepend(canvas);
  }
  const ctx = canvas.getContext('2d');
  let w = 0, h = 0, t = 0, mx = 0.5, my = 0.5, speed = 1;

  function resize() {
    w = canvas.width = window.innerWidth;
    h = canvas.height = window.innerHeight;
  }
  window.addEventListener('resize', resize);
  resize();

  document.querySelectorAll('.stat-card, .service-card, .project-card, .pkg-card, .card').forEach(el => el.classList.add('jk-card'));

  window.addEventListener('mousemove', (e) => {
    mx = e.clientX / (w || 1);
    my = e.clientY / (h || 1);
    const card = e.target.closest('.jk-card');
    if (card) {
      const r = card.getBoundingClientRect();
      const x = e.clientX - r.left, y = e.clientY - r.top;
      card.style.setProperty('--mx', x + 'px');
      card.style.setProperty('--my', y + 'px');
      const rx = ((y / r.height) - 0.5) * -6;
      const ry = ((x / r.width) - 0.5) * 6;
      card.style.transform = 'perspective(900px) rotateX(' + rx + 'deg) rotateY(' + ry + 'deg) translateY(-4px)';
    }
    document.querySelectorAll('.jk-card').forEach(c => { if (c !== card) c.style.transform = ''; });
  });

  function applyTheme(name) {
    activeTheme = name;
    document.documentElement.setAttribute('data-jk-theme', name);
  }

  window.JarkosMotion = {
    setSpeed(v) { speed = Math.max(0, Math.min(3, Number(v) || 1)); },
    getSpeed() { return speed; },
    setMode(newMode) {
      mode = newMode;
      localStorage.setItem('jk_mode', newMode);
      clearInterval(autoTimer);
      if (newMode === 'auto') {
        let idx = THEMES.indexOf(activeTheme);
        autoTimer = setInterval(() => {
          idx = (idx + 1) % THEMES.length;
          applyTheme(THEMES[idx]);
        }, 12000);
      } else {
        applyTheme(newMode);
      }
    }
  };
  window.JarkosMotion.setMode(mode);

  function drawTopGlow(c1, c2) {
    const g = ctx.createRadialGradient(w * 0.5, 0, 10, w * 0.5, h * 0.18, w * 0.65);
    g.addColorStop(0, c1); g.addColorStop(0.5, c2); g.addColorStop(1, 'transparent');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  }

  function drawWaves() {
    drawTopGlow('rgba(245, 190, 80, 0.35)', 'rgba(232, 184, 92, 0.08)');
    ctx.shadowBlur = 12; ctx.shadowColor = 'rgba(245, 190, 80, 0.6)';
    for (let i = 0; i < 16; i++) {
      ctx.beginPath();
      ctx.strokeStyle = i % 4 === 0 ? 'rgba(56, 189, 248, 0.45)' : 'rgba(245, 195, 90, 0.38)';
      ctx.lineWidth = i % 3 === 0 ? 2 : 1.2;
      for (let x = 0; x <= w; x += 18) {
        const y = h * (0.38 + my * 0.2) + Math.sin(x * 0.0035 + t + i * 0.32 + mx * 2) * 65 + (i - 8) * 16;
        x === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
    ctx.shadowBlur = 0;
  }

  function drawHud() {
    drawTopGlow('rgba(245, 158, 11, 0.42)', 'rgba(217, 119, 6, 0.12)');
    ctx.save();
    ctx.shadowBlur = 14;
    ctx.shadowColor = '#f59e0b';

    // 1. دوائر إلكترونية (PCB) مع نبضات كهربائية جارية
    for (let side = 0; side < 2; side++) {
      for (let i = 0; i < 9; i++) {
        const sx = side === 0 ? 0 : w;
        const dir = side === 0 ? 1 : -1;
        const y0 = 80 + i * 78;
        const l1 = 80 + (i % 4) * 40;
        const dy = i % 2 === 0 ? 32 : -32;
        const p1x = sx + dir * l1, p1y = y0;
        const p2x = sx + dir * (l1 + 38), p2y = y0 + dy;
        const p3x = sx + dir * (l1 + 115), p3y = y0 + dy;

        ctx.strokeStyle = 'rgba(251, 191, 36, 0.35)';
        ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.moveTo(sx, y0); ctx.lineTo(p1x, p1y); ctx.lineTo(p2x, p2y); ctx.lineTo(p3x, p3y); ctx.stroke();

        // نقطة اللحام في النهاية
        ctx.fillStyle = '#fbbf24';
        ctx.beginPath(); ctx.arc(p3x, p3y, 3.8, 0, Math.PI * 2); ctx.fill();

        // نبضة كهربائية متحركة تجري على الخط
        const prog = ((t * 0.7 + i * 0.23) % 1);
        const px = sx + (p3x - sx) * prog;
        const py = prog < 0.5 ? y0 : y0 + dy * ((prog - 0.5) * 2);
        ctx.fillStyle = '#ffffff';
        ctx.beginPath(); ctx.arc(px, py, 3, 0, Math.PI * 2); ctx.fill();
      }
    }

    // 2. حلقات HUD دوّارة في منتصف الشاشة
    const cx = w * 0.5, cy = h * 0.36, r1 = Math.min(w, h) * 0.28;
    ctx.strokeStyle = 'rgba(251, 191, 36, 0.38)';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(cx, cy, r1, t * 0.5, t * 0.5 + 1.4); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy, r1, t * 0.5 + Math.PI, t * 0.5 + Math.PI + 1.4); ctx.stroke();

    ctx.strokeStyle = 'rgba(245, 158, 11, 0.25)';
    ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.arc(cx, cy, r1 * 0.78, -t * 0.8, -t * 0.8 + 2.1); ctx.stroke();

    // 3. شعاع مسح ليزري (Laser Scanline)
    const scanY = (t * 95) % h;
    const lg = ctx.createLinearGradient(0, scanY - 40, 0, scanY + 4);
    lg.addColorStop(0, 'transparent');
    lg.addColorStop(1, 'rgba(251, 191, 36, 0.28)');
    ctx.fillStyle = lg;
    ctx.fillRect(0, scanY - 40, w, 44);

    // 4. حلقة طاقة تتبع الماوس
    const mpx = mx * w, mpy = my * h;
    ctx.strokeStyle = 'rgba(253, 224, 71, 0.65)';
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(mpx, mpy, 22, t * 2, t * 2 + 4.5); ctx.stroke();
    ctx.restore();
  }


  function drawGlass() {
    drawTopGlow('rgba(245, 190, 80, 0.36)', 'rgba(56, 189, 248, 0.1)');
    for (let i = 0; i < 18; i++) {
      const x = (Math.sin(t * 0.35 + i * 1.7) * 0.42 + 0.5) * w;
      const y = (Math.cos(t * 0.28 + i * 1.3) * 0.42 + 0.5) * h;
      const r = 16 + (i % 5) * 14;
      const g = ctx.createRadialGradient(x, y, r * 0.2, x, y, r);
      g.addColorStop(0, 'rgba(253, 224, 71, 0.35)');
      g.addColorStop(0.7, 'rgba(245, 158, 11, 0.22)');
      g.addColorStop(1, 'transparent');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = 'rgba(253, 224, 71, 0.38)'; ctx.lineWidth = 1.2; ctx.stroke();
    }
  }

  function drawCore3D() {
    drawTopGlow('rgba(234, 179, 8, 0.28)', 'transparent');
    ctx.strokeStyle = 'rgba(234, 179, 8, 0.16)'; ctx.lineWidth = 1;
    for (let x = -h; x < w + h; x += 64) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x - h * 0.6, h); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + h * 0.6, h); ctx.stroke();
    }
    const cx = w * 0.5, cy = h * 0.48, rad = Math.min(w, h) * 0.15;
    ctx.shadowBlur = 18; ctx.shadowColor = '#fde047';
    ctx.strokeStyle = 'rgba(253, 224, 71, 0.78)'; ctx.lineWidth = 1.6;
    const verts = [];
    for (let i = 0; i < 12; i++) {
      const ang = (i / 12) * Math.PI * 2 + t * 0.6;
      const r = i % 2 === 0 ? rad : rad * 0.55;
      verts.push([cx + Math.cos(ang) * r, cy + Math.sin(ang) * r * Math.cos(t * 0.4 + mx)]);
    }
    for (let i = 0; i < verts.length; i++) {
      for (let j = i + 1; j < verts.length; j++) {
        if ((j - i) <= 3 || (verts.length - (j - i)) <= 2) {
          ctx.beginPath(); ctx.moveTo(verts[i][0], verts[i][1]); ctx.lineTo(verts[j][0], verts[j][1]); ctx.stroke();
        }
      }
    }
    ctx.shadowBlur = 0;
  }

  const nodes = Array.from({ length: 42 }, (_, i) => ({
    x: ((i * 97) % 1000) / 1000, y: ((i * 53) % 1000) / 1000,
    vx: Math.cos(i) * 0.0009, vy: Math.sin(i) * 0.0009
  }));

  function drawNeural() {
    drawTopGlow('rgba(56, 189, 248, 0.28)', 'transparent');
    const mpx = mx * w, mpy = my * h;
    nodes.forEach((n, i) => {
      n.x = (n.x + n.vx + 1) % 1; n.y = (n.y + n.vy + 1) % 1;
      const px = n.x * w, py = n.y * h;
      ctx.fillStyle = '#7dd3fc'; ctx.beginPath(); ctx.arc(px, py, 2.8, 0, Math.PI * 2); ctx.fill();
      const md = Math.hypot(px - mpx, py - mpy);
      if (md < 180) {
        ctx.strokeStyle = 'rgba(186, 230, 253, ' + ((1 - md / 180) * 0.7) + ')';
        ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(mpx, mpy); ctx.stroke();
      }
      for (let j = i + 1; j < nodes.length; j++) {
        const qx = nodes[j].x * w, qy = nodes[j].y * h, d = Math.hypot(px - qx, py - qy);
        if (d < 145) {
          ctx.strokeStyle = 'rgba(56, 189, 248, ' + ((1 - d / 145) * 0.38) + ')';
          ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(qx, qy); ctx.stroke();
        }
      }
    });
  }

  function drawNebula() {
    drawTopGlow('rgba(232, 121, 249, 0.34)', 'rgba(139, 92, 246, 0.12)');
    for (let i = 0; i < 70; i++) {
      const layer = (i % 3) + 1;
      const px = ((i * 73 + t * (9 * layer) + mx * 45 * layer) % w + w) % w;
      const py = ((i * 41 + my * 30 * layer) % h + h) % h;
      ctx.fillStyle = i % 3 === 0 ? '#f0abfc' : '#ffffff';
      ctx.beginPath(); ctx.arc(px, py, layer * 1.1, 0, Math.PI * 2); ctx.fill();
    }
  }

  function drawHolo() {
    drawTopGlow('rgba(16, 185, 129, 0.28)', 'transparent');
    ctx.font = 'bold 15px monospace';
    for (let i = 0; i < Math.floor(w / 24); i++) {
      const headY = (t * (90 + (i % 5) * 20) + i * 67) % (h + 160);
      for (let k = 0; k < 8; k++) {
        const alpha = (1 - k / 8) * 0.85;
        ctx.fillStyle = k === 0 ? 'rgba(209, 250, 229, ' + alpha + ')' : 'rgba(16, 185, 129, ' + alpha + ')';
        ctx.fillText((i + k) % 2 === 0 ? '1' : '0', i * 24, headY - k * 18);
      }
    }
  }

  function animate() {
    ctx.clearRect(0, 0, w, h); t += (REDUCED ? 0.004 : 0.015) * speed;
    if (activeTheme === 'waves') drawWaves();
    else if (activeTheme === 'hud') drawHud();
    else if (activeTheme === 'glass') drawGlass();
    else if (activeTheme === 'core3d') drawCore3D();
    else if (activeTheme === 'neural') drawNeural();
    else if (activeTheme === 'nebula') drawNebula();
    else if (activeTheme === 'holo') drawHolo();
    requestAnimationFrame(animate);
  }
  animate();
})();
