/* JARKOS Motion Engine v1.0.0 - Interactive Physics & 7 Visual Modes */
(function () {
  const THEMES = ['waves', 'hud', 'glass', 'core3d', 'neural', 'nebula', 'holo'];
  let mode = localStorage.getItem('jk_mode') || 'waves';
  let activeTheme = mode === 'auto' ? 'waves' : mode;
  let autoTimer = null;

  let canvas = document.getElementById('jk-motion-canvas');
  if (!canvas) {
    canvas = document.createElement('canvas');
    canvas.id = 'jk-motion-canvas';
    document.body.prepend(canvas);
  }
  const ctx = canvas.getContext('2d');
  let w = 0, h = 0, t = 0, mx = 0.5, my = 0.5;

  function resize() {
    w = canvas.width = window.innerWidth;
    h = canvas.height = window.innerHeight;
  }
  window.addEventListener('resize', resize);
  resize();

  window.addEventListener('mousemove', (e) => {
    mx = e.clientX / (w || 1);
    my = e.clientY / (h || 1);
    const card = e.target.closest('.jk-card');
    if (card) {
      const r = card.getBoundingClientRect();
      const x = e.clientX - r.left, y = e.clientY - r.top;
      card.style.setProperty('--mx', `${x}px`);
      card.style.setProperty('--my', `${y}px`);
      const rx = ((y / r.height) - 0.5) * -7;
      const ry = ((x / r.width) - 0.5) * 7;
      card.style.transform = `perspective(900px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-4px)`;
    }
    document.querySelectorAll('.jk-card').forEach(c => {
      if (c !== card) c.style.transform = '';
    });
  });

  function applyTheme(name) {
    activeTheme = name;
    document.documentElement.setAttribute('data-jk-theme', name);
  }

  window.JarkosMotion = {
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

  document.querySelectorAll('.stat-card, .service-card, .project-card, .pkg-card, .card').forEach(el => el.classList.add('jk-card'));


  function drawWaves() {
    // هالة ضوئية علوية تتبع الماوس
    const gx = w * (0.3 + mx * 0.4), gy = h * (0.1 + my * 0.2);
    const glow = ctx.createRadialGradient(gx, gy, 10, gx, gy, w * 0.55);
    glow.addColorStop(0, 'rgba(245, 190, 80, 0.45)');
    glow.addColorStop(0.5, 'rgba(56, 189, 248, 0.06)');
    glow.addColorStop(1, 'transparent');
    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, w, h);

    // 18 موجة حريرية متداخلة مع عمق
    for (let i = 0; i < 18; i++) {
      ctx.beginPath();
      const isCyan = i % 4 === 0;
      ctx.strokeStyle = isCyan ? 'rgba(56, 189, 248, 0.45)' : `rgba(232, 184, 92, ${0.14 + (i % 5) * 0.05})`;
      ctx.lineWidth = i % 3 === 0 ? 1.8 : 1.1;
      for (let x = 0; x <= w; x += 16) {
        const wave1 = Math.sin(x * 0.0035 + t + i * 0.32 + mx * 2.5) * 65;
        const wave2 = Math.cos(x * 0.0018 - t * 0.8 + i * 0.2) * 35;
        const y = h * (0.42 + my * 0.22) + wave1 + wave2 + (i - 9) * 15;
        x === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
      }
      ctx.stroke();
    }

    // جزيئات ضوئية ذهبية عائمة
    for (let p = 0; p < 28; p++) {
      const px = ((p * 97 + t * 22 + mx * 80) % w + w) % w;
      const py = ((p * 61 + Math.sin(t + p) * 35 + my * 50) % h + h) % h;
      ctx.fillStyle = 'rgba(245, 202, 115, 0.55)';
      ctx.beginPath();
      ctx.arc(px, py, (p % 2) + 1.2, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function drawHud() {
    // شبكة تكتيكية مع نقاط تقاطع
    ctx.strokeStyle = 'rgba(245, 158, 11, 0.28)';
    ctx.lineWidth = 1;
    const step = 80;
    for (let x = 0; x < w; x += step) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }
    for (let y = 0; y < h; y += step) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }

    // رادار مسح مركزي دوّار
    const cx = w * (0.5 + (mx - 0.5) * 0.15), cy = h * (0.45 + (my - 0.5) * 0.15);
    const maxR = Math.min(w, h) * 0.36;
    for (let r = 80; r <= maxR; r += 85) {
      ctx.strokeStyle = 'rgba(245, 158, 11, 0.18)';
      ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(251, 191, 36, 0.55)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(t * 1.4) * maxR, cy + Math.sin(t * 1.4) * maxR);
    ctx.stroke();

    // شعاع مسح أفقي (Scanline)
    const scanY = (t * 85) % h;
    const grad = ctx.createLinearGradient(0, scanY - 30, 0, scanY + 5);
    grad.addColorStop(0, 'transparent');
    grad.addColorStop(1, 'rgba(245, 158, 11, 0.22)');
    ctx.fillStyle = grad;
    ctx.fillRect(0, scanY - 30, w, 35);

    // نبضات بيانات صاعدة
    for (let i = 0; i < 16; i++) {
      ctx.fillStyle = 'rgba(251, 191, 36, 0.5)';
      ctx.fillRect((i * 137) % w, (t * 60 + i * 85) % h, 3, 14);
    }
  }

  function drawGlass() {
    // كرات شفق سائل كبيرة متداخلة (Aurora Orbs)
    const orbs = [
      { x: 0.25 + Math.sin(t * 0.5) * 0.15 + (mx - 0.5) * 0.1, y: 0.3 + Math.cos(t * 0.4) * 0.12, r: 0.38, c1: 'rgba(56, 189, 248, 0.26)', c2: 'rgba(14, 165, 233, 0.05)' },
      { x: 0.75 + Math.cos(t * 0.45) * 0.15 - (mx - 0.5) * 0.1, y: 0.55 + Math.sin(t * 0.35) * 0.15, r: 0.42, c1: 'rgba(245, 190, 80, 0.45)', c2: 'rgba(245, 158, 11, 0.04)' },
      { x: 0.5 + Math.sin(t * 0.3) * 0.2, y: 0.2 + Math.cos(t * 0.5) * 0.1, r: 0.32, c1: 'rgba(125, 211, 252, 0.18)', c2: 'transparent' }
    ];
    orbs.forEach(o => {
      const gx = o.x * w, gy = o.y * h, rad = Math.max(w, h) * o.r;
      const g = ctx.createRadialGradient(gx, gy, 10, gx, gy, rad);
      g.addColorStop(0, o.c1);
      g.addColorStop(0.6, o.c2);
      g.addColorStop(1, 'transparent');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(gx, gy, rad, 0, Math.PI * 2); ctx.fill();
    });
  }

  function drawCore3D() {
    // شبكة منظور ثلاثية الأبعاد
    ctx.strokeStyle = 'rgba(234, 179, 8, 0.11)';
    ctx.lineWidth = 1;
    for (let x = -h; x < w + h; x += 64) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x - h * 0.6, h); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + h * 0.6, h); ctx.stroke();
    }

    // مكعب ثلاثي الأبعاد حقيقي يدور في الفضاء
    const cx = w * (0.5 + (mx - 0.5) * 0.12), cy = h * (0.46 + (my - 0.5) * 0.12);
    const size = Math.min(w, h) * 0.16;
    const ax = t * 0.8 + my * 2, ay = t * 1.1 + mx * 2;
    const pts = [[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]].map(([x,y,z]) => {
      let y1 = y * Math.cos(ax) - z * Math.sin(ax), z1 = y * Math.sin(ax) + z * Math.cos(ax);
      let x2 = x * Math.cos(ay) + z1 * Math.sin(ay), z2 = -x * Math.sin(ay) + z1 * Math.cos(ay);
      const scale = 3.2 / (3.2 + z2);
      return [cx + x2 * size * scale, cy + y1 * size * scale];
    });
    const edges = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
    ctx.strokeStyle = 'rgba(253, 224, 71, 0.55)';
    ctx.lineWidth = 1.6;
    edges.forEach(([a, b]) => {
      ctx.beginPath(); ctx.moveTo(pts[a][0], pts[a][1]); ctx.lineTo(pts[b][0], pts[b][1]); ctx.stroke();
    });
  }

  const nodes = Array.from({ length: 42 }, (_, i) => ({
    x: ((i * 97) % 1000) / 1000, y: ((i * 53) % 1000) / 1000,
    vx: Math.cos(i) * 0.0009, vy: Math.sin(i) * 0.0009
  }));

  function drawNeural() {
    const mpx = mx * w, mpy = my * h;
    nodes.forEach((n, i) => {
      n.x = (n.x + n.vx + 1) % 1; n.y = (n.y + n.vy + 1) % 1;
      const px = n.x * w, py = n.y * h;
      ctx.fillStyle = 'rgba(56, 189, 248, 0.7)';
      ctx.beginPath(); ctx.arc(px, py, 2.5, 0, Math.PI * 2); ctx.fill();
      const md = Math.hypot(px - mpx, py - mpy);
      if (md < 170) {
        ctx.strokeStyle = `rgba(186, 230, 253, ${(1 - md / 170) * 0.55})`;
        ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(mpx, mpy); ctx.stroke();
      }
      for (let j = i + 1; j < nodes.length; j++) {
        const qx = nodes[j].x * w, qy = nodes[j].y * h;
        const d = Math.hypot(px - qx, py - qy);
        if (d < 140) {
          ctx.strokeStyle = `rgba(56, 189, 248, ${(1 - d / 140) * 0.28})`;
          ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(qx, qy); ctx.stroke();
        }
      }
    });
  }

  function drawNebula() {
    const ng = ctx.createRadialGradient(w * 0.5, h * 0.35, 20, w * 0.5, h * 0.35, w * 0.55);
    ng.addColorStop(0, 'rgba(232, 121, 249, 0.48)');
    ng.addColorStop(0.5, 'rgba(139, 92, 246, 0.08)');
    ng.addColorStop(1, 'transparent');
    ctx.fillStyle = ng; ctx.fillRect(0, 0, w, h);
    for (let i = 0; i < 65; i++) {
      const layer = (i % 3) + 1;
      const px = ((i * 73 + t * (8 * layer) + mx * 40 * layer) % w + w) % w;
      const py = ((i * 41 + my * 25 * layer) % h + h) % h;
      ctx.fillStyle = i % 4 === 0 ? 'rgba(232, 121, 249, 0.75)' : 'rgba(248, 250, 252, 0.5)';
      ctx.beginPath(); ctx.arc(px, py, layer * 0.9, 0, Math.PI * 2); ctx.fill();
    }
  }

  function drawHolo() {
    ctx.font = 'bold 14px monospace';
    const cols = Math.floor(w / 24);
    for (let i = 0; i < cols; i++) {
      const headY = (t * (85 + (i % 5) * 18) + i * 67) % (h + 160);
      for (let k = 0; k < 7; k++) {
        const alpha = (1 - k / 7) * 0.65;
        ctx.fillStyle = k === 0 ? `rgba(167, 243, 208, ${alpha})` : `rgba(16, 185, 129, ${alpha})`;
        ctx.fillText((i + k) % 2 === 0 ? '1' : '0', i * 24, headY - k * 18);
      }
    }
  }

  function animate() {
    ctx.clearRect(0, 0, w, h); t += 0.015;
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
