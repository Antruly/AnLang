(() => {
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const root = document.documentElement;
  const repo = document.body.dataset.repo || 'Antruly/AnLangCode';

  /* ---------- header & mobile nav ---------- */
  const header = document.querySelector('.site-header');
  const menuButton = document.querySelector('#menu-toggle');
  const nav = document.querySelector('#site-nav');
  const setHeader = () => header && header.classList.toggle('is-scrolled', window.scrollY > 12);
  setHeader();
  window.addEventListener('scroll', setHeader, { passive: true });
  if (menuButton && nav) {
    menuButton.addEventListener('click', () => {
      const open = nav.classList.toggle('is-open');
      menuButton.setAttribute('aria-expanded', String(open));
    });
    nav.addEventListener('click', (e) => {
      if (e.target.closest('a')) {
        nav.classList.remove('is-open');
        menuButton.setAttribute('aria-expanded', 'false');
      }
    });
  }

  /* ---------- bilingual toggle (zh-CN default, data-en holds English HTML) ---------- */
  const langButton = document.querySelector('#lang-toggle');
  const i18nNodes = Array.from(document.querySelectorAll('[data-en]'));
  i18nNodes.forEach((el) => { el.dataset.zh = el.innerHTML; });
  const applyLang = (lang) => {
    root.lang = lang === 'en' ? 'en' : 'zh-CN';
    document.querySelectorAll('[data-en]').forEach((el) => {
      el.innerHTML = lang === 'en' ? el.dataset.en : el.dataset.zh;
    });
    document.querySelectorAll('[data-en-label]').forEach((el) => {
      const zh = el.dataset.zhLabel || (el.dataset.zhLabel = el.getAttribute('aria-label') || '');
      el.setAttribute('aria-label', lang === 'en' ? el.dataset.enLabel : zh);
    });
    if (langButton) {
      langButton.textContent = lang === 'en' ? '中文' : 'EN';
      langButton.setAttribute('aria-label', lang === 'en' ? '切换到中文' : 'Switch to English');
    }
    try { localStorage.setItem('anlang-site-lang', lang); } catch (_) {}
  };
  let savedLang = 'zh';
  try { savedLang = localStorage.getItem('anlang-site-lang') || 'zh'; } catch (_) {}
  applyLang(savedLang);
  if (langButton) {
    langButton.addEventListener('click', () => {
      applyLang(root.lang === 'en' ? 'zh' : 'en');
      requestAnimationFrame(observeReveals);
    });
  }

  /* ---------- reveal on scroll ---------- */
  let revealObserver = null;
  function observeReveals() {
    const items = document.querySelectorAll('.reveal:not(.is-visible)');
    if (!('IntersectionObserver' in window) || reduceMotion) {
      items.forEach((item) => item.classList.add('is-visible'));
      return;
    }
    if (!revealObserver) {
      revealObserver = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            revealObserver.unobserve(entry.target);
          }
        });
      }, { threshold: 0.12, rootMargin: '0px 0px -40px' });
    }
    items.forEach((item) => revealObserver.observe(item));
  }
  observeReveals();

  /* ---------- animated counters ---------- */
  const animateNumber = (el) => {
    if (el.dataset.animated === 'true') return;
    el.dataset.animated = 'true';
    const target = Number(el.dataset.count || 0);
    const suffix = el.dataset.suffix || '';
    const decimals = String(el.dataset.count || '').includes('.') ? 1 : 0;
    const duration = reduceMotion ? 0 : 1100;
    const start = performance.now();
    const tick = (now) => {
      const p = duration === 0 ? 1 : Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      el.textContent = `${(target * eased).toFixed(decimals)}${suffix}`;
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };
  const counters = document.querySelectorAll('[data-count]');
  if ('IntersectionObserver' in window && !reduceMotion) {
    const co = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) { animateNumber(entry.target); co.unobserve(entry.target); }
      });
    }, { threshold: 0.5 });
    counters.forEach((c) => co.observe(c));
  } else {
    counters.forEach(animateNumber);
  }

  /* ---------- GitHub stars (never fabricated) ---------- */
  const stars = document.querySelectorAll('[data-star-count]');
  if (stars.length) {
    fetch(`https://api.github.com/repos/${repo}`, { headers: { Accept: 'application/vnd.github+json' } })
      .then((r) => { if (!r.ok) throw new Error(`GitHub API ${r.status}`); return r.json(); })
      .then((data) => {
        if (typeof data.stargazers_count !== 'number') return;
        const v = data.stargazers_count >= 1000 ? `${(data.stargazers_count / 1000).toFixed(1)}k` : String(data.stargazers_count);
        stars.forEach((s) => { s.textContent = v; });
      })
      .catch(() => {});
  }

  /* ---------- 3D code ring carousel ---------- */
  const stage = document.getElementById('code-stage');
  if (stage) {
    const ring = stage.querySelector('.code-ring');
    const slides = Array.from(stage.querySelectorAll('.code-slide'));
    const tabs = Array.from(document.querySelectorAll('.sample-tab[data-slide]'));
    const step = 360 / slides.length;
    let current = Math.max(0, slides.findIndex((s) => s.classList.contains('is-active')));
    let timer = null;
    let playing = !reduceMotion;

    slides.forEach((slide, i) => {
      slide.style.setProperty('--i', String(i));
      slide.style.setProperty('--step', `${step}deg`);
    });

    const show = (index) => {
      const n = slides.length;
      current = ((index % n) + n) % n;
      ring.style.setProperty('--ring-rot', `${-current * step}deg`);
      slides.forEach((slide, i) => {
        const active = i === current;
        const adjacent = (i === current + 1) % n || (i === current - 1 + n) % n;
        slide.classList.toggle('is-active', active);
        slide.classList.toggle('is-adjacent', !active && adjacent);
        slide.setAttribute('aria-hidden', active ? 'false' : 'true');
      });
      tabs.forEach((tab) => {
        const active = Number(tab.dataset.slide) === current;
        tab.classList.toggle('is-active', active);
        tab.setAttribute('aria-selected', String(active));
      });
    };

    const startTimer = () => {
      stopTimer();
      if (!playing || reduceMotion) return;
      timer = setInterval(() => show(current + 1), 5200);
    };
    const stopTimer = () => { if (timer) { clearInterval(timer); timer = null; } };

    tabs.forEach((tab) => tab.addEventListener('click', () => { show(Number(tab.dataset.slide)); startTimer(); }));
    const prev = document.getElementById('prev-page');
    const next = document.getElementById('next-page');
    if (prev) prev.addEventListener('click', () => { show(current - 1); startTimer(); });
    if (next) next.addEventListener('click', () => { show(current + 1); startTimer(); });
    stage.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowLeft') { show(current - 1); startTimer(); }
      if (e.key === 'ArrowRight') { show(current + 1); startTimer(); }
    });
    stage.addEventListener('pointerenter', stopTimer);
    stage.addEventListener('pointerleave', startTimer);
    stage.addEventListener('focusin', stopTimer);
    stage.addEventListener('focusout', startTimer);

    const cycle = document.getElementById('toggle-cycle');
    if (cycle) {
      const icon = cycle.querySelector('use');
      const sync = () => {
        cycle.setAttribute('aria-pressed', String(playing));
        if (icon) icon.setAttribute('href', playing ? '#i-pause' : '#i-play');
      };
      sync();
      cycle.addEventListener('click', () => {
        playing = !playing;
        sync();
        if (playing) startTimer(); else stopTimer();
      });
    }

    const copyBtn = document.getElementById('copy-code');
    if (copyBtn) {
      copyBtn.addEventListener('click', async () => {
        const active = slides[current];
        const code = active ? active.querySelector('pre.code') : null;
        if (!code) return;
        try {
          await navigator.clipboard.writeText(code.innerText.replace(/^\s*\d+\s?/gm, ''));
          const label = copyBtn.querySelector('span');
          if (label) {
            const old = label.textContent;
            label.textContent = root.lang === 'en' ? 'Copied' : '已复制';
            copyBtn.classList.add('copy-ok');
            setTimeout(() => { label.textContent = old; copyBtn.classList.remove('copy-ok'); }, 1600);
          }
        } catch (_) {}
      });
    }

    show(current);
    startTimer();
  }

  /* ---------- generic copy buttons ---------- */
  document.querySelectorAll('[data-copy]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const target = document.querySelector(btn.dataset.copy);
      if (!target) return;
      try {
        await navigator.clipboard.writeText(target.innerText);
        const old = btn.textContent;
        btn.textContent = root.lang === 'en' ? 'Copied' : '已复制';
        setTimeout(() => { btn.textContent = old; }, 1500);
      } catch (_) {}
    });
  });

  /* ---------- pointer parallax on hero visuals ---------- */
  if (!reduceMotion && window.matchMedia('(pointer: fine)').matches) {
    document.querySelectorAll('[data-tilt]').forEach((visual) => {
      visual.addEventListener('pointermove', (event) => {
        const rect = visual.getBoundingClientRect();
        const x = (event.clientX - rect.left) / rect.width - 0.5;
        const y = (event.clientY - rect.top) / rect.height - 0.5;
        visual.style.transform = `translate3d(${x * 8}px, ${y * 8}px, 0) rotateX(${-y * 4}deg) rotateY(${x * 4}deg)`;
      });
      visual.addEventListener('pointerleave', () => { visual.style.transform = ''; });
    });
  }

  document.querySelectorAll('[data-year]').forEach((el) => { el.textContent = String(new Date().getFullYear()); });

  /* ---------- AI-led 3D neural field (canvas, dependency-free) ---------- */
  const aiCanvas = document.getElementById('ai-field');
  if (aiCanvas && aiCanvas.getContext) {
    const ctx = aiCanvas.getContext('2d');
    const palette = ['#5b8dff', '#22d3ee', '#3ddc97', '#8f9dff'];
    const nodes = [];
    for (let i = 0; i < 54; i++) {
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      const radius = 150 + Math.random() * 190;
      nodes.push({
        theta, phi, radius,
        x: Math.sin(phi) * Math.cos(theta) * radius,
        y: Math.sin(phi) * Math.sin(theta) * radius * 0.62,
        z: Math.cos(phi) * radius,
        speed: 0.0006 + Math.random() * 0.0012,
        phase: Math.random(),
        size: 1.2 + Math.random() * 2.1,
        color: palette[i % palette.length],
      });
    }
    let width = 0, height = 0, dpr = 1;
    const resize = () => {
      const rect = aiCanvas.getBoundingClientRect();
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = Math.max(1, rect.width);
      height = Math.max(1, rect.height);
      aiCanvas.width = Math.round(width * dpr);
      aiCanvas.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    resize();
    window.addEventListener('resize', resize, { passive: true });

    const draw = (time) => {
      const t = time || 0;
      ctx.clearRect(0, 0, width, height);
      const wide = width > 900;
      const cx = wide ? width * 0.73 : width * 0.5;
      const cy = wide ? height * 0.5 : height * 0.46;
      const scale = Math.min(1.25, Math.max(0.62, width / 1250));
      const pulse = 0.5 + 0.5 * Math.sin(t / 900);
      const coreR = (58 + pulse * 14) * scale;

      // orbital arcs around the AI core (3D-ish ellipses)
      const rings = [
        { rx: 210, ry: 74, rot: -0.42, color: 'rgba(91,141,255,0.30)' },
        { rx: 280, ry: 96, rot: 0.34, color: 'rgba(34,211,238,0.22)' },
        { rx: 345, ry: 118, rot: -0.12, color: 'rgba(61,220,151,0.16)' },
      ];
      rings.forEach((ring, idx) => {
        ctx.save();
        ctx.translate(cx, cy);
        ctx.rotate(ring.rot + Math.sin(t / 5200 + idx) * 0.06);
        ctx.beginPath();
        ctx.ellipse(0, 0, ring.rx * scale, ring.ry * scale, 0, 0, Math.PI * 2);
        ctx.strokeStyle = ring.color;
        ctx.lineWidth = 1.2;
        ctx.setLineDash(idx === 1 ? [6, 10] : []);
        ctx.lineDashOffset = -t / (28 + idx * 12);
        ctx.stroke();
        ctx.restore();
      });

      // neural nodes orbiting the core, with command links directed inward
      const projected = [];
      for (const n of nodes) {
        const a = n.theta + t * n.speed;
        const x = Math.cos(a) * Math.sin(n.phi) * n.radius;
        const z = Math.sin(a) * Math.sin(n.phi) * n.radius;
        const y = Math.cos(n.phi) * n.radius * 0.62;
        const persp = 620 / (620 + z + n.radius * 0.45);
        const px = cx + x * persp * scale;
        const py = cy + y * persp * scale;
        const depth = Math.max(0.15, Math.min(1, (persp - 0.55) / 0.45));
        projected.push({ px, py, depth, node: n, z });
        ctx.globalAlpha = depth * 0.75;
        ctx.beginPath();
        ctx.arc(px, py, n.size * depth * scale, 0, Math.PI * 2);
        ctx.fillStyle = n.color;
        ctx.fill();
      }
      projected.sort((a, b) => b.z - a.z);
      for (const item of projected) {
        const { px, py, depth, node } = item;
        ctx.globalAlpha = depth * 0.22;
        ctx.beginPath();
        ctx.moveTo(px, py);
        ctx.lineTo(cx, cy);
        ctx.strokeStyle = node.color;
        ctx.lineWidth = 0.8;
        ctx.stroke();
        // pulse traveling from the periphery into the core (AI takes the lead)
        const phase = ((t / 3200) + node.phase) % 1;
        const ex = px + (cx - px) * phase;
        const ey = py + (cy - py) * phase;
        ctx.globalAlpha = depth * (1 - phase) * 0.9;
        ctx.beginPath();
        ctx.arc(ex, ey, 1.7, 0, Math.PI * 2);
        ctx.fillStyle = node.color;
        ctx.fill();
      }

      // glowing core
      ctx.globalAlpha = 1;
      const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, coreR * 2.6);
      grad.addColorStop(0, 'rgba(190, 240, 255, 0.92)');
      grad.addColorStop(0.16, 'rgba(91, 141, 255, 0.75)');
      grad.addColorStop(0.42, 'rgba(34, 211, 238, 0.24)');
      grad.addColorStop(1, 'rgba(5, 9, 20, 0)');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(cx, cy, coreR * 2.6, 0, Math.PI * 2);
      ctx.fill();

      // rotating inner diamond (command sigil)
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(t / 4200);
      const d = coreR * 0.52;
      ctx.beginPath();
      ctx.moveTo(0, -d); ctx.lineTo(d, 0); ctx.lineTo(0, d); ctx.lineTo(-d, 0); ctx.closePath();
      ctx.strokeStyle = 'rgba(230, 248, 255, 0.85)';
      ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.rotate(-t / 2200);
      ctx.beginPath();
      ctx.arc(0, 0, d * 0.58, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(34, 211, 238, 0.85)';
      ctx.lineWidth = 1.4;
      ctx.stroke();
      ctx.restore();
    };

    if (reduceMotion) {
      draw(0);
    } else {
      let visible = true;
      if ('IntersectionObserver' in window) {
        new IntersectionObserver((entries) => {
          visible = entries[0].isIntersecting;
        }, { threshold: 0.02 }).observe(aiCanvas);
      }
      const loop = (time) => {
        if (visible) draw(time);
        requestAnimationFrame(loop);
      };
      requestAnimationFrame(loop);
    }
  }


  /* ---------- standard library progress dashboard (#progress) ---------- */
  const progressRoot = document.getElementById('progress-root');
  const currentLang = () => (root.lang === 'en' ? 'en' : 'zh');
  const ui = (zh, en) => (currentLang() === 'en' ? en : zh);
  const setTextPair = (node, zh, en) => {
    node.dataset.zh = zh;
    node.dataset.en = en == null ? zh : en;
    node.innerHTML = currentLang() === 'en' ? node.dataset.en : node.dataset.zh;
    return node;
  };
  const makeEl = (tag, className, zh, en) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (zh !== undefined) setTextPair(node, zh, en);
    return node;
  };
  const setLabelPair = (node, zh, en) => {
    node.dataset.zhLabel = zh;
    node.dataset.enLabel = en == null ? zh : en;
    node.setAttribute('aria-label', currentLang() === 'en' ? node.dataset.enLabel : zh);
    return node;
  };
  const UNIT_ZH = {
    cases: '项',
    tests: '项',
    checks: '项',
    modules: '个模块',
    lanes: 'lane',
    workloads: 'workload',
    corpora: '语料',
    cells: 'cell',
    '× latency ratio (anjson/yyjson)': '× 耗时比 (anjson/yyjson)',
    '× vs reference': '× 相对参考',
    '× vs best reference': '× 相对最佳参考',
    '× throughput range': '× 吞吐范围',
    '× wall ratio': '× wall 比值',
    'C++ reference': 'C++ 参考',
    'libuv (best)': 'libuv（最佳）',
    'Asio (best)': 'Asio（最佳）',
    'fair checked reference / C++': '公平校验参考 / C++',
    'best reference (per workload)': '最佳参考（按 workload）',
  };
  const unitLabel = (unit, lang) => (lang === 'zh' ? (UNIT_ZH[unit] || unit) : unit);
  const fmtNum = (value) => {
    if (typeof value === 'number') {
      if (Number.isInteger(value)) return String(value);
      return String(Number(value.toFixed(4)));
    }
    return String(value);
  };
  const fmtRatio = (value) => {
    if (typeof value !== 'number') return String(value);
    if (Math.abs(value) < 100) {
      if (Math.abs(value - Math.round(value * 100) / 100) < 1e-9) return value.toFixed(2);
      return String(Number(value.toFixed(4)));
    }
    return value.toFixed(1);
  };
  const unitSpan = (unit) => {
    const span = document.createElement('span');
    span.className = 'val-unit';
    setTextPair(span, unitLabel(unit, 'zh'), unitLabel(unit, 'en'));
    return span;
  };
  const appendValue = (td, value, unit) => {
    const main = document.createElement('span');
    main.textContent = typeof value === 'number' ? fmtNum(value) : String(value);
    td.appendChild(main);
    if (unit) {
      td.appendChild(document.createTextNode(' '));
      td.appendChild(unitSpan(unit));
    }
  };
  const referenceText = (value, unit) => {
    const span = document.createElement('span');
    if (typeof value === 'number') {
      span.textContent = fmtNum(value);
    } else {
      setTextPair(span, unitLabel(String(value), 'zh'), unitLabel(String(value), 'en'));
    }
    const wrap = document.createElement('span');
    wrap.appendChild(span);
    if (typeof value === 'number' && unit) {
      wrap.appendChild(document.createTextNode(' '));
      wrap.appendChild(unitSpan(unit));
    }
    return wrap;
  };
  const appendReference = (container, m, lib) => {
    const refLib = makeEl('strong', '', m.reference_lib || lib.reference, m.reference_lib || lib.reference);
    container.appendChild(refLib);
    container.appendChild(document.createTextNode(' · '));
    container.appendChild(referenceText(m.reference, typeof m.reference === 'number' ? m.unit : ''));
    return container;
  };
  const libBadge = (lib) => {
    if (lib.stdlib === 'vendored') {
      return makeEl('span', 'stdlib-badge is-vendored', '已接入 std.*', 'Integrated std.*');
    }
    return makeEl('span', 'stdlib-badge is-independent', '独立仓库', 'Standalone repo');
  };
  const fillLibCell = (td, lib) => {
    const link = document.createElement('a');
    link.className = 'lib-name';
    link.href = lib.repo;
    link.target = '_blank';
    link.rel = 'noopener';
    link.textContent = lib.name;
    td.appendChild(link);
    td.appendChild(libBadge(lib));
    if (lib.stdlib === 'vendored' && lib.stdlib_export) {
      td.appendChild(makeEl('span', 'stdlib-export', lib.stdlib_export, lib.stdlib_export));
    } else if (lib.stdlib === 'independent') {
      td.appendChild(makeEl('span', 'stdlib-export', '尚未由 std.* 导出', 'not exported by std.*'));
    }
  };
  const progressBadge = (p) => {
    let cls = 'state-badge state-' + p.state;
    let zh = '✗ 未达';
    let en = '✗ Below target';
    if (p.over_target) {
      cls = 'state-badge state-pass is-over';
      zh = '✓ 过线';
      en = '✓ Over target';
    } else if (p.state === 'pass') {
      zh = '✓ 达标';
      en = '✓ Met';
    } else if (p.state === 'partial') {
      zh = '◐ 部分达标';
      en = '◐ Partial';
    }
    return makeEl('span', cls, zh, en);
  };
  const metricBadge = (m) => {
    const ratio = Number(m.ratio);
    const target = Number(m.target);
    const stretch = Number(m.stretch);
    if (ratio >= stretch - 1e-9) {
      return makeEl(
        'span',
        'state-badge state-pass is-stretch',
        `✓ 拉伸达标（≥${fmtNum(stretch)}×）`,
        `✓ Stretch met (≥${fmtNum(stretch)}×)`
      );
    }
    if (ratio >= target - 1e-9) {
      return makeEl(
        'span',
        'state-badge state-pass is-target',
        '✓ 最低达标 · 未达拉伸',
        '✓ Minimum met · below stretch'
      );
    }
    return makeEl(
      'span',
      'state-badge state-fail is-below',
      '✗ 未达最低',
      '✗ Below minimum'
    );
  };
  const progressBar = (lib, p) => {
    const higher = p.direction !== 'lower';
    const scaleMax = Math.max(Number(p.current), Number(p.target), 0) * 1.15 || 1;
    const fillPct = Math.min(100, Math.max(0, (Number(p.current) / scaleMax) * 100));
    const targetPct = Math.min(100, Math.max(0, (Number(p.target) / scaleMax) * 100));
    const cur = fmtNum(p.current);
    const tgt = fmtNum(p.target);
    const uzh = unitLabel(p.unit, 'zh');
    const uen = unitLabel(p.unit, 'en');
    const statusZh = p.over_target ? '过线' : p.state === 'partial' ? '部分达标' : p.state === 'fail' ? '未达' : '达标';
    const statusEn = p.over_target ? 'over target' : p.state === 'partial' ? 'partial' : p.state === 'fail' ? 'below target' : 'met';
    const track = document.createElement('div');
    track.className = 'prog-track';
    track.setAttribute('role', 'progressbar');
    track.setAttribute('aria-valuemin', '0');
    track.setAttribute('aria-valuemax', String(Math.max(Number(p.current), Number(p.target))));
    track.setAttribute('aria-valuenow', String(Number(p.current)));
    setLabelPair(
      track,
      `${lib.name} ${p.label_zh}：当前 ${cur} ${uzh}，目标 ${tgt} ${uzh}，${statusZh}${higher ? '' : '（越低越好）'}`,
      `${lib.name} ${p.label_en}: current ${cur} ${uen}, target ${tgt} ${uen}, ${statusEn}${higher ? '' : ' (lower is better)'}`
    );
    const fill = document.createElement('span');
    fill.className = 'prog-fill state-' + p.state + (p.over_target ? ' is-over' : '');
    fill.style.setProperty('--p', fillPct.toFixed(2) + '%');
    const marker = document.createElement('span');
    marker.className = 'prog-target';
    marker.style.setProperty('--m', targetPct.toFixed(2) + '%');
    marker.setAttribute('aria-hidden', 'true');
    track.appendChild(fill);
    track.appendChild(marker);
    const scale = document.createElement('div');
    scale.className = 'prog-scale';
    scale.appendChild(makeEl('span', '', '0', '0'));
    scale.appendChild(makeEl(
      'span',
      '',
      `目标线 ${tgt} ${uzh}`,
      `Target ${tgt} ${uen}`
    ));
    const wrap = document.createElement('div');
    wrap.appendChild(track);
    wrap.appendChild(scale);
    return wrap;
  };
  const devBadge = (lib) => {
    const devBadgeEl = makeEl(
      'span',
      'dev-badge ' + (lib.in_progress ? 'is-active' : 'is-pending')
    );
    const icon = document.createElement('span');
    if (lib.in_progress) {
      icon.className = 'dev-spinner';
      icon.setAttribute('aria-hidden', 'true');
    } else {
      icon.className = 'dev-dot';
      icon.setAttribute('aria-hidden', 'true');
    }
    devBadgeEl.appendChild(icon);
    devBadgeEl.appendChild(makeEl(
      'span',
      '',
      lib.in_progress ? '开发中' : '待合并验收',
      lib.in_progress ? 'In development' : 'Pending acceptance'
    ));
    return devBadgeEl;
  };
  const appendLibRowCell = (tr, lib, rowSpan) => {
    const td = document.createElement('td');
    td.className = 'lib-col';
    td.rowSpan = rowSpan;
    fillLibCell(td, lib);
    tr.appendChild(td);
  };
  const renderProgressSection = (container, data) => {
    const block = makeEl('div', 'progress-block reveal');
    const head = makeEl('div', 'progress-block-head');
    const headCopy = document.createElement('div');
    headCopy.appendChild(makeEl('h3', '', 'A. 目标线与当前进度', 'A. Target lines & current progress'));
    headCopy.appendChild(makeEl(
      'p',
      '',
      '条形按当前值与目标线中的较大者留 15% 余量归一化，白色刻度线为目标线；达到或超过目标线时高亮并显示“过线”徽标。右侧固定列为真实开发状态，不伪造“已完成”。',
      'Bars are normalized to the larger of current and target with 15% headroom; the white marker is the target line. Meeting or exceeding the target highlights the bar and shows an “Over target” badge. The fixed last column reflects real development status and never fabricates “done”.'
    ));
    head.appendChild(headCopy);
    const legend = makeEl('div', 'progress-legend');
    legend.appendChild(makeEl('span', 'state-badge state-pass', '✓ 过线/达标', '✓ Over/met'));
    legend.appendChild(makeEl('span', 'state-badge state-partial', '◐ 部分达标', '◐ Partial'));
    legend.appendChild(makeEl('span', 'state-badge state-fail', '✗ 未达', '✗ Below target'));
    head.appendChild(legend);
    block.appendChild(head);

    const wrap = makeEl('div', 'progress-table-wrap');
    const table = makeEl('table', 'progress-table');
    const thead = document.createElement('thead');
    const headRow = document.createElement('tr');
    [
      ['库', 'Library'],
      ['指标', 'Metric'],
      ['当前', 'Current'],
      ['目标线', 'Target'],
      ['进度（竖线=目标线）', 'Progress (marker = target)'],
      ['状态', 'Status'],
      ['开发中', 'In development'],
    ].forEach(([zh, en], idx) => {
      const th = document.createElement('th');
      th.scope = 'col';
      if (idx === 0) th.className = 'lib-col';
      if (idx === 1) th.className = 'metric-col';
      if (idx === 6) th.className = 'dev-col';
      setTextPair(th, zh, en);
      headRow.appendChild(th);
    });
    thead.appendChild(headRow);
    table.appendChild(thead);

    const tbody = document.createElement('tbody');
    data.libraries.forEach((lib) => {
      lib.progress.forEach((p, idx) => {
        const tr = document.createElement('tr');
        tr.dataset.lib = lib.id;
        if (idx === 0) appendLibRowCell(tr, lib, lib.progress.length);

        const metricTd = document.createElement('td');
        metricTd.className = 'metric-col';
        metricTd.appendChild(makeEl('span', 'metric-title', p.label_zh, p.label_en));
        metricTd.appendChild(makeEl('span', 'metric-note', p.note_zh, p.note_en));
        tr.appendChild(metricTd);

        const curTd = makeEl('td', 'val-cell');
        appendValue(curTd, p.current, p.unit);
        tr.appendChild(curTd);

        const targetTd = makeEl('td', 'val-cell');
        appendValue(targetTd, p.target, p.unit);
        tr.appendChild(targetTd);

        const barTd = makeEl('td', 'prog-cell');
        barTd.appendChild(progressBar(lib, p));
        tr.appendChild(barTd);

        const statusTd = makeEl('td');
        statusTd.appendChild(progressBadge(p));
        tr.appendChild(statusTd);

        const devTd = makeEl('td', 'dev-cell');
        devTd.appendChild(devBadge(lib));
        devTd.appendChild(makeEl('span', 'dev-stage', lib.stage_zh, lib.stage_en));
        tr.appendChild(devTd);
        tbody.appendChild(tr);
      });
    });
    table.appendChild(tbody);
    wrap.appendChild(table);
    block.appendChild(wrap);

    const cards = makeEl('div', 'progress-cards');
    data.libraries.forEach((lib) => {
      const card = makeEl('article', 'lib-card progress-card');
      card.dataset.lib = lib.id;
      const cardHead = makeEl('div', 'lib-card-head');
      const cardId = makeEl('div', 'lib-card-id');
      fillLibCell(cardId, lib);
      cardHead.appendChild(cardId);
      card.appendChild(cardHead);

      const list = makeEl('div', 'progress-card-list');
      lib.progress.forEach((p) => {
        const item = makeEl('section', 'progress-item');
        const itemHead = makeEl('div', 'progress-item-head');
        const metric = makeEl('div', 'metric-col');
        metric.appendChild(makeEl('span', 'metric-title', p.label_zh, p.label_en));
        metric.appendChild(makeEl('span', 'metric-note', p.note_zh, p.note_en));
        itemHead.appendChild(metric);
        itemHead.appendChild(progressBadge(p));
        item.appendChild(itemHead);

        const values = makeEl('div', 'item-values');
        const curWrap = makeEl('div', 'item-value');
        curWrap.appendChild(makeEl('span', 'val-label', '当前', 'Current'));
        const curVal = makeEl('span', 'val-cell');
        appendValue(curVal, p.current, p.unit);
        curWrap.appendChild(curVal);
        values.appendChild(curWrap);
        const targetWrap = makeEl('div', 'item-value');
        targetWrap.appendChild(makeEl('span', 'val-label', '目标线', 'Target'));
        const targetVal = makeEl('span', 'val-cell');
        appendValue(targetVal, p.target, p.unit);
        targetWrap.appendChild(targetVal);
        values.appendChild(targetWrap);
        item.appendChild(values);
        item.appendChild(progressBar(lib, p));
        list.appendChild(item);
      });
      card.appendChild(list);

      const foot = makeEl('div', 'lib-card-foot');
      foot.appendChild(devBadge(lib));
      foot.appendChild(makeEl('span', 'dev-stage', lib.stage_zh, lib.stage_en));
      card.appendChild(foot);
      cards.appendChild(card);
    });
    block.appendChild(cards);

    const sourceFoot = makeEl('p', 'chart-foot');
    setTextPair(
      sourceFoot,
      `更新于 ${data.updated_at}。${data.source_note.zh} ${data.targets.note_zh} 完整明细见 <a href="https://github.com/Antruly/AnLang/blob/main/docs/STDLIB_BENCHMARKS.md" target="_blank" rel="noopener">docs/STDLIB_BENCHMARKS.md</a>。`,
      `Updated ${data.updated_at}. ${data.source_note.en} ${data.targets.note_en} Full details: <a href="https://github.com/Antruly/AnLang/blob/main/docs/STDLIB_BENCHMARKS.md" target="_blank" rel="noopener">docs/STDLIB_BENCHMARKS.md</a>.`
    );
    block.appendChild(sourceFoot);
    container.appendChild(block);
  };

  const renderBenchmarkSection = (container, data) => {
    const block = makeEl('div', 'progress-block reveal');
    const head = makeEl('div', 'progress-block-head');
    const headCopy = document.createElement('div');
    headCopy.appendChild(makeEl('h3', '', 'B. 性能基准比对明细', 'B. Performance benchmark details'));
    headCopy.appendChild(makeEl(
      'p',
      '',
      '每个库展示 2–4 条代表项（含已知未达项与 caveat）；全量 lane 数据见 docs/STDLIB_BENCHMARKS.md。状态三档：达到拉伸目标、达到最低目标（未达拉伸）、未达最低目标；未达项不隐藏。',
      'Each library shows 2–4 representative items (including known gaps and caveats); full lane data is in docs/STDLIB_BENCHMARKS.md. Three status tiers: stretch met, minimum met (below stretch), below minimum; gaps are never hidden.'
    ));
    head.appendChild(headCopy);
    block.appendChild(head);

    const wrap = makeEl('div', 'bench-table-wrap');
    const table = makeEl('table', 'bench-table');
    const thead = document.createElement('thead');
    const headRow = document.createElement('tr');
    ['库', '测试项', '当前值', '基准库与基准值', '相对倍数', '状态', '说明（含 caveat / 口径）'].forEach((label, idx) => {
      const th = document.createElement('th');
      th.scope = 'col';
      setTextPair(th, label, [
        'Library', 'Test item', 'Current', 'Benchmark library & value',
        'Relative ratio', 'Status', 'Notes (caveats / definitions)',
      ][idx]);
      headRow.appendChild(th);
    });
    thead.appendChild(headRow);
    table.appendChild(thead);
    const pickMetrics = (lib) => {
      let metrics = lib.metrics.filter((m) => m.featured).slice(0, 4);
      if (!metrics.length) metrics = lib.metrics.slice(0, 3);
      return metrics;
    };
    const tbody = document.createElement('tbody');
    data.libraries.forEach((lib) => {
      const metrics = pickMetrics(lib);
      metrics.forEach((m, idx) => {
        const tr = document.createElement('tr');
        tr.dataset.lib = lib.id;
        if (idx === 0) appendLibRowCell(tr, lib, metrics.length);

        const itemTd = document.createElement('td');
        itemTd.appendChild(makeEl('span', 'metric-title', m.label, m.label));
        tr.appendChild(itemTd);

        const curTd = makeEl('td', 'val-cell');
        appendValue(curTd, m.current, typeof m.current === 'number' ? m.unit : m.unit);
        tr.appendChild(curTd);

        const refTd = appendReference(makeEl('td', 'val-cell'), m, lib);
        tr.appendChild(refTd);

        const ratioTd = makeEl('td', 'ratio-cell');
        const strong = document.createElement('strong');
        strong.textContent = `${fmtRatio(m.ratio)}×`;
        ratioTd.appendChild(strong);
        tr.appendChild(ratioTd);

        const statusTd = makeEl('td');
        statusTd.appendChild(metricBadge(m));
        tr.appendChild(statusTd);

        const noteTd = makeEl('td');
        noteTd.appendChild(makeEl('span', 'bench-note', m.note_zh, m.note_en));
        tr.appendChild(noteTd);
        tbody.appendChild(tr);
      });
    });
    table.appendChild(tbody);
    wrap.appendChild(table);
    block.appendChild(wrap);

    const cards = makeEl('div', 'bench-cards');
    data.libraries.forEach((lib) => {
      const metrics = pickMetrics(lib);
      const card = makeEl('article', 'lib-card bench-card');
      card.dataset.lib = lib.id;
      const cardHead = makeEl('div', 'lib-card-head');
      const cardId = makeEl('div', 'lib-card-id');
      fillLibCell(cardId, lib);
      cardHead.appendChild(cardId);
      card.appendChild(cardHead);

      const list = makeEl('div', 'bench-card-list');
      metrics.forEach((m) => {
        const item = makeEl('section', 'bench-item');
        const itemHead = makeEl('div', 'bench-item-head');
        itemHead.appendChild(makeEl('span', 'metric-title', m.label, m.label));
        itemHead.appendChild(metricBadge(m));
        item.appendChild(itemHead);

        const values = makeEl('div', 'item-values');
        const curWrap = makeEl('div', 'item-value');
        curWrap.appendChild(makeEl('span', 'val-label', '当前值', 'Current'));
        const curVal = makeEl('span', 'val-cell');
        appendValue(curVal, m.current, typeof m.current === 'number' ? m.unit : m.unit);
        curWrap.appendChild(curVal);
        values.appendChild(curWrap);
        const refWrap = makeEl('div', 'item-value');
        refWrap.appendChild(makeEl('span', 'val-label', '基准库与基准值', 'Benchmark library & value'));
        const refVal = makeEl('span', 'val-cell');
        appendReference(refVal, m, lib);
        refWrap.appendChild(refVal);
        values.appendChild(refWrap);
        const ratioWrap = makeEl('div', 'item-value');
        ratioWrap.appendChild(makeEl('span', 'val-label', '相对倍数', 'Relative ratio'));
        const ratioVal = makeEl('span', 'ratio-cell');
        const ratioStrong = document.createElement('strong');
        ratioStrong.textContent = `${fmtRatio(m.ratio)}×`;
        ratioVal.appendChild(ratioStrong);
        ratioWrap.appendChild(ratioVal);
        values.appendChild(ratioWrap);
        item.appendChild(values);
        item.appendChild(makeEl('span', 'bench-note', m.note_zh, m.note_en));
        list.appendChild(item);
      });
      card.appendChild(list);
      cards.appendChild(card);
    });
    block.appendChild(cards);

    const foot = makeEl('p', 'chart-foot');
    setTextPair(
      foot,
      '代表项之外的全部指标见 <a href="https://github.com/Antruly/AnLang/blob/main/docs/STDLIB_BENCHMARKS.md" target="_blank" rel="noopener">docs/STDLIB_BENCHMARKS.md</a>；anjson 已统一换算为相对 yyjson 加速倍数，说明中保留耗时比口径。',
      'All metrics beyond these representative items are in <a href="https://github.com/Antruly/AnLang/blob/main/docs/STDLIB_BENCHMARKS.md" target="_blank" rel="noopener">docs/STDLIB_BENCHMARKS.md</a>; anjson is shown as speedup over yyjson with the latency-ratio definition kept in notes.'
    );
    block.appendChild(foot);
    container.appendChild(block);
  };

  const renderCoverageSection = (container, data) => {
    const block = makeEl('div', 'progress-block reveal');
    const head = makeEl('div', 'progress-block-head');
    const headCopy = document.createElement('div');
    headCopy.appendChild(makeEl('h3', '', 'C. 标准库已支持功能 / 测试情况与跨语言对比', 'C. Standard-library coverage, tests & cross-language comparison'));
    headCopy.appendChild(makeEl(
      'p',
      '',
      'anjson/anhttp1/anhttp2/anhttp3/angrpc/anio 为 vendored 并导出 std.*；anquic 与 anwebsocket 是独立仓库，尚未由 std.* 导出，不能写成已内置 WebSocket/QUIC。',
      'anjson/anhttp1/anhttp2/anhttp3/angrpc/anio are vendored and exported by std.*; anquic and anwebsocket are standalone repositories not exported by std.* and must not be described as built-in WebSocket/QUIC.'
    ));
    head.appendChild(headCopy);
    block.appendChild(head);

    const modules = data.stdlib_modules || 69;
    const vendored = data.libraries.filter((l) => l.stdlib === 'vendored');
    const independent = data.libraries.filter((l) => l.stdlib === 'independent');
    const grid = makeEl('div', 'func-summary-grid');
    const cards = [
      {
        num: String(modules),
        zh: '个标准库模块（<code>lib/std/*.anl</code>）',
        en: 'standard-library modules (<code>lib/std/*.anl</code>)',
      },
      {
        num: String(vendored.length),
        zh: '个库已接入 <code>std.*</code>（vendored）<br><code>' + vendored.map((l) => l.id).join(' / ') + '</code>',
        en: 'libraries vendored into <code>std.*</code><br><code>' + vendored.map((l) => l.id).join(' / ') + '</code>',
      },
      {
        num: String(independent.length),
        zh: '个独立生态库（尚未由 <code>std.*</code> 导出）<br><code>' + independent.map((l) => l.id).join(' / ') + '</code>',
        en: 'standalone ecosystem libraries (not exported by <code>std.*</code>)<br><code>' + independent.map((l) => l.id).join(' / ') + '</code>',
      },
    ];
    cards.forEach((card) => {
      const item = makeEl('div', 'func-summary-card');
      const num = document.createElement('strong');
      num.textContent = card.num;
      item.appendChild(num);
      item.appendChild(makeEl('span', '', card.zh, card.en));
      grid.appendChild(item);
    });
    block.appendChild(grid);

    const sub1 = makeEl('div', 'progress-subhead');
    sub1.appendChild(makeEl('h4', '', '功能 / 规范测试通过数', 'Functional / specification test results'));
    sub1.appendChild(makeEl('span', '', '数据以 JSON 为准', 'Data from the JSON file'));
    block.appendChild(sub1);
    const fwrap = makeEl('div', 'func-table-wrap');
    const ftable = makeEl('table', 'func-table');
    const fthead = document.createElement('thead');
    const fhrow = document.createElement('tr');
    [
      ['库', 'Library'], ['功能测试', 'Functional test'], ['通过 / 总项', 'Passed / total'],
      ['状态', 'Status'], ['证据摘要', 'Evidence'],
    ].forEach(([zh, en]) => {
      const th = document.createElement('th');
      th.scope = 'col';
      setTextPair(th, zh, en);
      fhrow.appendChild(th);
    });
    fthead.appendChild(fhrow);
    ftable.appendChild(fthead);
    const ftbody = document.createElement('tbody');
    data.libraries.forEach((lib) => {
      const fn = lib.functional;
      const tr = document.createElement('tr');
      tr.dataset.lib = lib.id;
      const libTd = document.createElement('td');
      fillLibCell(libTd, lib);
      tr.appendChild(libTd);
      const testTd = makeEl('td');
      testTd.appendChild(makeEl('span', 'metric-title', fn.label_zh, fn.label_en));
      tr.appendChild(testTd);
      const passTd = makeEl('td', 'val-cell');
      passTd.appendChild(makeEl('strong', '', `${fmtNum(fn.passed)}/${fmtNum(fn.total)}`, `${fmtNum(fn.passed)}/${fmtNum(fn.total)}`));
      passTd.appendChild(document.createTextNode(' '));
      passTd.appendChild(unitSpan(fn.unit));
      tr.appendChild(passTd);
      const statusTd = makeEl('td');
      const stateZh = fn.state === 'pass' ? '✓ 通过' : fn.state === 'partial' ? '◐ 部分' : '✗ 未达';
      const stateEn = fn.state === 'pass' ? '✓ Pass' : fn.state === 'partial' ? '◐ Partial' : '✗ Fail';
      statusTd.appendChild(makeEl('span', 'state-badge state-' + fn.state, stateZh, stateEn));
      tr.appendChild(statusTd);
      const evTd = makeEl('td');
      evTd.appendChild(makeEl('span', 'bench-note', fn.evidence_zh, fn.evidence_en));
      tr.appendChild(evTd);
      ftbody.appendChild(tr);
    });
    ftable.appendChild(ftbody);
    fwrap.appendChild(ftable);
    block.appendChild(fwrap);

    const fcards = makeEl('div', 'func-cards');
    data.libraries.forEach((lib) => {
      const fn = lib.functional;
      const card = makeEl('article', 'lib-card func-card');
      card.dataset.lib = lib.id;
      const cardHead = makeEl('div', 'lib-card-head');
      const cardId = makeEl('div', 'lib-card-id');
      fillLibCell(cardId, lib);
      cardHead.appendChild(cardId);
      card.appendChild(cardHead);

      const body = makeEl('div', 'func-card-body');
      const itemHead = makeEl('div', 'func-item-head');
      itemHead.appendChild(makeEl('span', 'metric-title', fn.label_zh, fn.label_en));
      const stateZh = fn.state === 'pass' ? '✓ 通过' : fn.state === 'partial' ? '◐ 部分' : '✗ 未达';
      const stateEn = fn.state === 'pass' ? '✓ Pass' : fn.state === 'partial' ? '◐ Partial' : '✗ Fail';
      itemHead.appendChild(makeEl('span', 'state-badge state-' + fn.state, stateZh, stateEn));
      body.appendChild(itemHead);

      const values = makeEl('div', 'item-values');
      const passWrap = makeEl('div', 'item-value');
      passWrap.appendChild(makeEl('span', 'val-label', '通过 / 总项', 'Passed / total'));
      const passVal = makeEl('span', 'val-cell');
      passVal.appendChild(makeEl('strong', '', `${fmtNum(fn.passed)}/${fmtNum(fn.total)}`, `${fmtNum(fn.passed)}/${fmtNum(fn.total)}`));
      passVal.appendChild(document.createTextNode(' '));
      passVal.appendChild(unitSpan(fn.unit));
      passWrap.appendChild(passVal);
      values.appendChild(passWrap);
      body.appendChild(values);
      body.appendChild(makeEl('span', 'bench-note', fn.evidence_zh, fn.evidence_en));
      card.appendChild(body);
      fcards.appendChild(card);
    });
    block.appendChild(fcards);

    const sub2 = makeEl('div', 'progress-subhead');
    sub2.style.marginTop = '1.4rem';
    sub2.appendChild(makeEl('h4', '', '跨语言能力对比（功能覆盖）', 'Cross-language capability comparison (feature coverage)'));
    sub2.appendChild(makeEl('span', '', 'AnLang / C / C++ / Rust / Go / Python', 'AnLang / C / C++ / Rust / Go / Python'));
    block.appendChild(sub2);
    const lwrap = makeEl('div', 'lang-table-wrap');
    const ltable = makeEl('table', 'lang-table');
    const lhead = document.createElement('thead');
    const lhrow = document.createElement('tr');
    const capTh = makeEl('th', '', '能力', 'Capability');
    capTh.scope = 'col';
    lhrow.appendChild(capTh);
    data.language_comparison.columns.forEach((col) => {
      const th = document.createElement('th');
      th.scope = 'col';
      if (col.id === 'anlang') th.className = 'is-anlang';
      th.textContent = col.label;
      lhrow.appendChild(th);
    });
    const noteTh = makeEl('th', '', '说明', 'Notes');
    noteTh.scope = 'col';
    lhrow.appendChild(noteTh);
    lhead.appendChild(lhrow);
    ltable.appendChild(lhead);
    const ltbody = document.createElement('tbody');
    data.language_comparison.rows.forEach((row) => {
      const tr = document.createElement('tr');
      const labelTd = makeEl('td', '', row.label_zh, row.label_en);
      tr.appendChild(labelTd);
      data.language_comparison.columns.forEach((col) => {
        const td = makeEl('td', col.id === 'anlang' ? 'is-anlang' : '');
        const v = row.values[col.id];
        td.appendChild(makeEl('span', 'lang-badge tone-' + v.tone, v.label_zh, v.label_en));
        tr.appendChild(td);
      });
      const noteTd = makeEl('td', '');
      noteTd.appendChild(makeEl('span', 'lang-note', row.note_zh, row.note_en));
      tr.appendChild(noteTd);
      ltbody.appendChild(tr);
    });
    ltable.appendChild(ltbody);
    lwrap.appendChild(ltable);
    block.appendChild(lwrap);

    const lcards = makeEl('div', 'lang-cards');
    data.language_comparison.rows.forEach((row) => {
      const card = makeEl('article', 'lang-card');
      card.appendChild(makeEl('h5', 'lang-cap', row.label_zh, row.label_en));
      const grid = makeEl('div', 'lang-card-grid');
      data.language_comparison.columns.forEach((col) => {
        const cell = makeEl('div', 'lang-cell' + (col.id === 'anlang' ? ' is-anlang' : ''));
        const name = document.createElement('span');
        name.className = 'lang-cell-name';
        name.textContent = col.label;
        cell.appendChild(name);
        const v = row.values[col.id];
        cell.appendChild(makeEl('span', 'lang-badge tone-' + v.tone, v.label_zh, v.label_en));
        grid.appendChild(cell);
      });
      card.appendChild(grid);
      card.appendChild(makeEl('p', 'lang-note', row.note_zh, row.note_en));
      lcards.appendChild(card);
    });
    block.appendChild(lcards);

    block.appendChild(makeEl(
      'p',
      'lang-disclaimer',
      data.language_comparison.disclaimer_zh,
      data.language_comparison.disclaimer_en
    ));
    container.appendChild(block);
  };

  const renderProgressError = (container, error) => {
    container.innerHTML = '';
    const box = makeEl('div', 'progress-error');
    box.appendChild(makeEl(
      'strong',
      '',
      '无法加载标准库进度数据',
      'Failed to load standard-library status data'
    ));
    const detail = makeEl(
      'p',
      '',
      `请检查 <code>data/stdlib-benchmarks.json</code> 是否可访问（静态站点相对路径）。完整数据与说明见 <a href="https://github.com/Antruly/AnLang/blob/main/docs/STDLIB_BENCHMARKS.md" target="_blank" rel="noopener">docs/STDLIB_BENCHMARKS.md</a>。`,
      `Please check whether <code>data/stdlib-benchmarks.json</code> is reachable (relative path on the static site). Full data and notes: <a href="https://github.com/Antruly/AnLang/blob/main/docs/STDLIB_BENCHMARKS.md" target="_blank" rel="noopener">docs/STDLIB_BENCHMARKS.md</a>.`
    );
    box.appendChild(detail);
    const errLine = document.createElement('p');
    errLine.className = 'bench-note';
    errLine.textContent = String(error || '');
    box.appendChild(errLine);
    container.appendChild(box);
  };

  if (progressRoot) {
    fetch('data/stdlib-benchmarks.json', { cache: 'no-store' })
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
      })
      .then((data) => {
        if (!data || !Array.isArray(data.libraries) || data.libraries.length !== 8) {
          throw new Error('stdlib-benchmarks.json must contain 8 libraries');
        }
        if (!data.language_comparison || !Array.isArray(data.language_comparison.rows)) {
          throw new Error('stdlib-benchmarks.json is missing language_comparison');
        }
        progressRoot.innerHTML = '';
        renderProgressSection(progressRoot, data);
        renderBenchmarkSection(progressRoot, data);
        renderCoverageSection(progressRoot, data);
        applyLang(currentLang());
        observeReveals();
      })
      .catch((error) => {
        renderProgressError(progressRoot, error);
        applyLang(currentLang());
      });
  }

})();
