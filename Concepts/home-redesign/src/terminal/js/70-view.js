/* T.View: one terminal tab's body. Header row (the host's shared component), command-mark gutter, the screen
   (canvas stack: background layer, grid, effects, cursor trail, overlays), the scrollbar in the editor minimap's
   language, the sticky command header, notices, the accessible buffer view and the polite live region. */
(function () {
  var C = T.color;
  var GUTTER = 20, SCROLLBAR = 14;
  /* pathLength 1: a settling mark draws its stroke from nothing (60-motion.css) */
  var SVG = {
    ok: '<svg viewBox="0 0 16 16" aria-hidden="true"><path pathLength="1" d="M3.5 8.5l3 3 6-7"/></svg>',
    fail: '<svg viewBox="0 0 16 16" aria-hidden="true"><path pathLength="1" d="M4.5 4.5l7 7"/><path pathLength="1" d="M11.5 4.5l-7 7"/></svg>',
    run: '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="2.4" class="pmt-fill"/></svg>',
    idle: '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="2.2"/></svg>',
    agent: '<svg viewBox="0 0 16 16" aria-hidden="true"><rect pathLength="1" x="4" y="4" width="8" height="8"/><path pathLength="1" d="M6.5 8h3"/></svg>'
  };
  T.ICONS = {
    clock: '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="5.5"/><path d="M8 5v3l2 1.5"/></svg>',
    branch: '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="5" cy="4" r="1.5"/><circle cx="5" cy="12" r="1.5"/><circle cx="11" cy="6" r="1.5"/><path d="M5 5.5v5M11 7.5c0 2-2 2.5-6 3"/></svg>',
    folder: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2.5 4.5h4l1.5 1.5h5.5v6.5h-11z"/></svg>'
  };

  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html) e.innerHTML = html; return e; }
  function base(p) { var s = String(p || '').replace(/\/+$/, ''); var i = s.lastIndexOf('/'); return i >= 0 ? s.slice(i + 1) || '/' : s; }
  /* nothing moves under Reduced Motion, nor on battery saver (SPEC section 9); both are read live, so a change of
     either stops the blink and the smooth wheel at once */
  function motionOff() { return T.look().reduced || !!(T.FX && T.FX.battery && T.FX.battery.saver); }

  /* ---- motion for the chrome (60-motion.css says how each look moves; these only start it and wait for it) ----
     An element plays its entrance under the class pmt-in (or another one-shot class), its exit under pmt-out. What
     those animate is a look token, so a look, NieR part or Reduced Motion without motion for it ends at once. */
  var Motion = T.Motion = {
    /* a safety net: nothing here is longer than about 600 ms, and a stalled animation must not hold an element */
    limit: 900,
    /* fn() once every finite animation and transition on el and inside it has finished (when there is none, after the
       next frame). The animations are asked for after that frame has styled el: asked at once, right after a class
       started them, they would make the browser style the whole element on the spot (P2-02: about 116 ms of a Customize
       screen's open on Nas1), work the frame does anyway */
    finished: function (el, fn) {
      requestAnimationFrame(function () { setTimeout(function () {
        var list = el.isConnected && el.getAnimations ? el.getAnimations({ subtree: true }).filter(function (a) {
          var t = a.effect && a.effect.getComputedTiming ? a.effect.getComputedTiming() : null;
          return !t || t.endTime !== Infinity;
        }) : [];
        if (!list.length) { fn(); return; }
        var done = false, go = function () { if (!done) { done = true; clearTimeout(timer); fn(); } };
        var timer = setTimeout(go, Motion.limit);
        Promise.all(list.map(function (a) { return a.finished.catch(function () {}); })).then(go);
      }, 0); });
    },
    /* plays a one-shot class (default pmt-in) from its start; a later play or leave supersedes it */
    play: function (el, cls, then) {
      cls = cls || 'pmt-in';
      var gen = el._pmtGen = (el._pmtGen || 0) + 1;
      el.classList.remove('pmt-out');
      if (el.classList.contains(cls)) { el.classList.remove(cls); void el.offsetWidth; }
      el.classList.add(cls);
      Motion.finished(el, function () { if (el._pmtGen !== gen) return; el.classList.remove(cls); if (then) then(); });
    },
    /* plays the exit, then done(); an entrance played meanwhile cancels the exit and done never runs */
    leave: function (el, done) {
      var gen = el._pmtGen = (el._pmtGen || 0) + 1;
      el.classList.remove('pmt-in', 'pmt-swap');
      el.classList.add('pmt-out');
      Motion.finished(el, function () { if (el._pmtGen === gen) { el.classList.remove('pmt-out'); done(); } });
    }
  };

  function View(host, api, session, state) {
    T.mixinEmitter(this);
    var self = this;
    this.host = host; this.api = api; this.session = session; this.state = state || {};
    this.term = session.term;
    this.opts = { ligatures: true, boldBright: false, minContrast: 4.5, cursor: { shape: 'block', blink: true } };
    this.focused = false; this.visible = true; this.dimmed = false;
    /* visible = the host shows this terminal's tab (onShow/onHide) and its root is on screen (_visibility) */
    this.hostVisible = true; this.onScreen = true;
    this.followBottom = true; this.scrollAbs = 0;
    this.blinkOn = true; this.lastInput = T.util.now();
    this.hoverLinkId = 0; this.hoverRange = null;
    this.findState = null; this.selection = null;
    this.disposers = [];
    this.tabAppearance = (this.state && this.state.appearance) || {};

    /* ---- DOM ---- */
    var root = this.root = el('div', 'pmt-root');
    root.setAttribute('data-pmh', 'off');
    if (api && api.headerRow) {
      this.hrow = api.headerRow({ left: this._headerLeft(), actions: this._headerActions() });
      root.appendChild(this.hrow.el);
    }
    this.progressEl = el('div', 'pmt-progress'); this.progressEl.hidden = true;
    this.agentRow = el('div', 'pmt-agentrow'); this.agentRow.hidden = true;
    this.noticeEl = el('div', 'pmt-notices');
    var body = this.bodyEl = el('div', 'pmt-body');
    this.gutter = el('div', 'pmt-gutter'); this.gutter.setAttribute('aria-label', 'Commands');
    var screen = this.screen = el('div', 'pmt-screen');
    screen.setAttribute('role', 'group');
    screen.setAttribute('aria-roledescription', 'terminal');
    this.bgLayer = el('div', 'pmt-bglayer');
    /* inside the ground: a moving design's layer (transform only) and the scrim that keeps text readable over it */
    this.bgMove = el('div', 'pmt-bgmove'); this.bgMove.hidden = true;
    this.bgScrim = el('div', 'pmt-bgscrim');
    this.bgLayer.appendChild(this.bgMove); this.bgLayer.appendChild(this.bgScrim);
    this.canvas = el('canvas', 'pmt-grid');
    this.fxCanvas = el('canvas', 'pmt-fxcanvas'); this.fxCanvas.hidden = true;
    this.trailCanvas = el('canvas', 'pmt-trail'); this.trailCanvas.hidden = true;
    /* the bezel: a monitor housing round the screen, over the ground and the canvases' edge (71-bezel.js) */
    this.bezel = new T.Bezel(this); this.bezelEl = this.bezel.el;
    this.sticky = el('button', 'pmt-sticky'); this.sticky.hidden = true; this.sticky.type = 'button';
    this.overlays = el('div', 'pmt-overlays');
    this.input = el('textarea', 'pmt-input');
    this.input.setAttribute('aria-label', 'Terminal input');
    /* the keys wantsKey gives back reach the host from this field too (CONTRACT.md section 9): the host otherwise
       leaves Alt+digits, Alt+arrows and Alt+W to any text field */
    this.input.setAttribute('data-pmw-keys', 'host');
    /* terminal text gets no hover tag (D24): the page's tag controller skips these, the hover engine skips data-pmh=off */
    this.input.setAttribute('data-pm-hover-exempt', 'terminal');
    screen.setAttribute('data-pm-hover-exempt', 'terminal');
    this.input.setAttribute('autocapitalize', 'off'); this.input.setAttribute('autocomplete', 'off');
    this.input.setAttribute('autocorrect', 'off'); this.input.setAttribute('spellcheck', 'false');
    screen.appendChild(this.canvas); screen.appendChild(this.fxCanvas);
    screen.appendChild(this.trailCanvas); screen.appendChild(this.bezelEl); screen.appendChild(this.sticky); screen.appendChild(this.overlays); screen.appendChild(this.input);
    this.sb = el('div', 'pmt-scrollbar');
    this.sbMarks = el('canvas', 'pmt-sb-marks');
    this.sbThumb = el('div', 'pmt-sb-thumb');
    this.sb.appendChild(this.sbMarks); this.sb.appendChild(this.sbThumb);
    /* the screen ground (theme, gradient, image) spans the whole body, gutter and scrollbar included, so the marks
       column and the screen read as one surface edge to edge */
    body.appendChild(this.bgLayer); body.appendChild(this.gutter); body.appendChild(screen); body.appendChild(this.sb);
    this.live = el('div', 'pmt-live'); this.live.setAttribute('aria-live', 'polite');
    body.appendChild(this.progressEl);
    root.appendChild(this.agentRow); root.appendChild(this.noticeEl); root.appendChild(body); root.appendChild(this.live);
    host.appendChild(root);

    this.renderer = new T.Renderer(this);
    session.cellPx = function () { return self.metrics ? { w: self.metrics.cellW, h: self.metrics.cellH } : { w: 8, h: 17 }; };
    session.isDark = function () { return self.theme ? C.lum(self.theme.bg) < 0.2 : true; };

    /* ---- appearance ---- */
    this.applyAppearance(T.Appearance ? T.Appearance.resolve(this) : this._fallbackAppearance());

    /* ---- events ---- */
    var term = this.term;
    this._on(term, 'dirty', function () { self.schedule(); });
    this._on(term, 'scroll', function () { if (self.followBottom) self.scrollAbs = self.bottomAbs(); self.marksDirty = true; });
    this._on(term, 'alt', function () { self.followBottom = true; self.schedule(true); self._updateLabel(); });
    this._on(term, 'title', function () { self._updateLabel(); });
    this._on(term, 'cwd', function () { self._updateHeader(); self._updateLabel(); });
    this._on(term, 'bell', function () { self.bell(); });
    this._on(term, 'progress', function (p) { self.setProgress(p); });
    this._on(term, 'notify', function (n) { self.notify(n); });
    this._on(term, 'command', function (e) { self._onCommand(e); });
    this._on(term, 'palette', function () { self._applyDynamicColors(); self.renderer.invalidate(); self.schedule(true); });
    this._on(term, 'reset', function () { self._applyDynamicColors(); });
    this._on(term, 'cursorstyle', function () { self.schedule(); });
    this._on(term, 'clipboard', function (c) { if (self.focused && navigator.clipboard) navigator.clipboard.writeText(c.text).catch(function () {}); });
    this._on(session, 'job', function () { self._updateLabel(); self._updateHeader(); });
    this._on(session, 'exit', function (code) { self._ended(code); });
    this._on(session, 'secret', function (e) { self.secretInput = e.on; self.schedule(true); self.emit('secret', e); });

    this._bindInput();
    this._bindMouse();
    this._bindScrollbar();
    this.sticky.addEventListener('click', function () { if (self.stickyCmd) self.revealCommand(self.stickyCmd); });

    this.blinkTimer = 0; this.clockTimer = 0;
    this._timers();
    /* browser zoom and a move to another monitor change the device pixel ratio, often with no resize from the host:
       lay out again (layout() measures the cells anew) and re-arm the query for the new ratio */
    (function watchDpr() {
      if (!window.matchMedia) return;
      var mq = window.matchMedia('(resolution: ' + (window.devicePixelRatio || 1) + 'dppx)');
      var fn = function () { mq.removeEventListener('change', fn); self.layout(true); watchDpr(); };
      mq.addEventListener('change', fn);
      self._dprOff = function () { mq.removeEventListener('change', fn); };
    })();
    /* a ground that shows what lies behind the terminal (the Lens, 44-grounds-glass.js) repaints when the app's
       wallpaper changes or its print arrives */
    var onWall = function () { var bg = self._bgSpec; if (bg && bg.paint === 'lens') { self.contrastGround = self._applyBackground(bg); self.renderer.invalidate(); self.schedule(true); } };
    window.addEventListener('pmt-wall', onWall);
    this.disposers.push(function () { window.removeEventListener('pmt-wall', onWall); });
    /* a page the host does not know about (PM_PAGES: Settings over Home) hides this terminal without onHide: watch the
       root's place on screen too */
    if (typeof IntersectionObserver === 'function') {
      var io = new IntersectionObserver(function (entries) {
        var e = entries[entries.length - 1];
        self.onScreen = !!(e && e.isIntersecting);
        self._visibility();
      });
      io.observe(this.root);
      this.disposers.push(function () { io.disconnect(); });
    }
    if (T.FX && T.FX.attach) { this.fx = T.FX.attach(this); this.fx.configure(this.appearance.effects || {}); }
    if (T.Agent && T.Agent.attach) this.agent = T.Agent.attach(this);
    this._updateLabel(); this._updateHeader();
  }
  T.View = View;

  View.prototype._on = function (target, ev, fn) { this.disposers.push(target.on(ev, fn)); };

  View.prototype._fallbackAppearance = function () {
    var dark = T.look().mode === 'dark';
    var ansi = dark ? ['#1e2127', '#e06c75', '#98c379', '#d19a66', '#61afef', '#c678dd', '#56b6c2', '#abb2bf', '#5c6370', '#e06c75', '#98c379', '#d19a66', '#61afef', '#c678dd', '#56b6c2', '#ffffff']
      : ['#383a42', '#e45649', '#50a14f', '#c18401', '#0184bc', '#a626a4', '#0997b3', '#fafafa', '#4f525e', '#e06c75', '#98c379', '#e5c07b', '#61afef', '#c678dd', '#56b6c2', '#ffffff'];
    return { theme: { id: 'fallback-' + (dark ? 'd' : 'l'), bg: C.hex(dark ? '#282c34' : '#fafafa'), fg: C.hex(dark ? '#dcdfe4' : '#383a42'),
      cursor: C.hex(dark ? '#a3b3cc' : '#bfceff'), cursorText: -1, selBg: C.hex(dark ? '#474e5d' : '#bfceff'), selFg: -1,
      palette: C.palette256(ansi), searchMatch: C.hex('#d19a66'), searchCurrent: C.hex('#e5c07b'), link: C.hex('#61afef'), bgAlpha: 1,
      roles: {} },
      font: { family: "'JetBrains Mono', 'PM Symbols Mono', ui-monospace, Menlo, Consolas, monospace", size: 13, weight: 400, boldWeight: 700, lineHeight: 1.3, letterSpacing: 0 },
      opts: { ligatures: true, minContrast: 4.5, boldBright: false, cursor: { shape: 'block', blink: true } }, padding: { x: 8, y: 6 }, background: { kind: 'theme' } };
  };

  /* appearance: { theme, font, opts, padding, background, effects } from T.Appearance */
  View.prototype.applyAppearance = function (ap, pre) {
    var self = this;
    var fromLookWrite = !!(pre && pre._fromLookWrite);
    if (!fromLookWrite && this._pendingLook) {
      this._pendingLook = null;
      this._lookStale = false;
      if (T.Appearance) this._lookSig = this._lookSigNow();
    }
    var prevBzW = (this.appearance && this.appearance.bezel && this.appearance.bezel.width) || 0;
    var prevLook = (this.appearance && this.appearance.effects && this.appearance.effects.look) || '';
    var nextLook = (ap && ap.effects && ap.effects.look) || '';
    var preW = pre && pre.preW ? pre.preW : (this.screen ? this.screen.clientWidth : 0);
    var preH = pre && pre.preH ? pre.preH : (this.screen ? this.screen.clientHeight : 0);
    var xf = this._recolorPrep(ap);
    /* before the new colours: the DOM painted in scheme colours transitions only if this is on when they change */
    if (xf) this.root.classList.add('pmt-recolor');
    this.appearance = ap;
    this.theme = ap.theme;
    Object.assign(this.opts, ap.opts || {});
    this._applyDynamicColors();
    this.root.style.setProperty('--pmt-dim', C.css(ap.theme.fg, 0.55));
    this.root.style.setProperty('--pmt-sel', C.toHex(ap.theme.selBg));
    var roles = ap.theme.roles || {};
    this.root.style.setProperty('--pmt-ok', roles.markOk || C.toHex(ap.theme.palette[2]));
    this.root.style.setProperty('--pmt-bad', roles.markFail || C.toHex(ap.theme.palette[1]));
    this.root.style.setProperty('--pmt-warn', roles.searchMatch || C.toHex(ap.theme.palette[3]));
    this.root.style.setProperty('--pmt-accent', roles.link || C.toHex(ap.theme.palette[4]));
    this.root.style.setProperty('--pmt-glow-color', roles.glow || C.toHex(ap.theme.fg));
    this.root.style.setProperty('--pmt-pad-x', (ap.padding ? ap.padding.x : 8) + 'px');
    this.root.style.setProperty('--pmt-pad-y', (ap.padding ? ap.padding.y : 6) + 'px');
    var scheme = ap.theme.appearance || '';
    if (this.root.getAttribute('data-pmt-scheme') !== scheme) this.root.setAttribute('data-pmt-scheme', scheme);
    /* the background, and its worst pixel for the text's contrast floor (24-renderer.js; none over the scheme's own
       surface) */
    this.contrastGround = this._applyBackground(ap.background || { kind: 'theme' }, pre && pre.bodyRect);
    var bz = ap.bezel || { style: 'off', width: 0, color: 'follow' };
    this.bezel.configure(bz, ap);
    this.root.style.setProperty('--pmt-bezel-w', (bz.width || 0) + 'px');
    var f = ap.font, gen = this._fontGen = (this._fontGen || 0) + 1;
    this.fontReady = T.Metrics.ready(f.family, f.size).then(function () {
      if (gen !== self._fontGen) return; /* a later appearance replaced this font before it finished loading */
      self._measure();
      self.layout(true);
    });
    this._measure();
    if (this.fx) this.fx.configure(ap.effects || {});
    this.renderer.invalidate();
    if ((bz.width || 0) === prevBzW && nextLook === prevLook && preW && preH) this.layout(true, preW, preH);
    else this.layout(true);
    this.marksDirty = true;
    if (xf) this._recolor(xf);
  };

  /* ---- recolour: a scheme hovered, chosen or reverted. The old ground and the old text are laid over the new ones and
     taken away, each look its own way (60-motion.css); the canvas text itself never moves. A change of font, size or
     padding moves the text, so it shows at once. A recolour that arrives while another runs goes underneath it, so
     what is on screen never jumps. ---- */
  function colorSig(ap) {
    var t = ap.theme || {}, b = ap.background || {}, o = ap.opts || {};
    return [t.id, t.bg, t.fg, t.bgAlpha, t.appearance, o.minContrast, o.boldBright, b.kind, b.css, b.color, b.url, b.blurredUrl, b.dim].join('|');
  }
  function alphaOf(c) {
    var m = /\/\s*([\d.]+%?)\s*\)$/.exec(c) || /^rgba\([^,]+,[^,]+,[^,]+,\s*([\d.]+)\)$/.exec(c);
    if (!m) return /^transparent$/.test(c) ? 0 : 1;
    return /%$/.test(m[1]) ? parseFloat(m[1]) / 100 : parseFloat(m[1]);
  }
  function geomSig(ap) {
    var f = ap.font || {}, p = ap.padding || {};
    return [f.family, f.size, f.weight, f.lineHeight, f.letterSpacing, p.x, p.y].join('|');
  }
  /* where the change comes from, in client px: the popover sets it to the scheme under the pointer or the keyboard */
  View.prototype.recolorFrom = function (x, y) { this._xfFrom = { x: x, y: y }; };
  View.prototype._recolorPrep = function (ap) {
    var prev = this.appearance, from = this._xfFrom;
    this._xfFrom = null;
    if (!prev || !this.visible || !this.metrics || !this.root.isConnected) return null;
    if (colorSig(prev) === colorSig(ap) || geomSig(prev) !== geomSig(ap)) return null;
    if (T.FX && T.FX.battery && T.FX.battery.saver) return null;
    /* a recolour that has not been painted yet already shows what is on screen */
    var frames = this.renderer.stats ? this.renderer.stats.frames : 0;
    if (this._xf && this._xf.length && this._xfFrames === frames) return null;
    var gl = !!(this.fx && this.fx.active), src = gl ? this.fxCanvas : this.canvas;
    if (!src.width || !src.height) return null;
    var snap = document.createElement('canvas');
    try {
      /* the effects canvas keeps no copy of its picture, so draw it again and read it in the same task */
      if (gl) this.fx.frame();
      snap.width = src.width; snap.height = src.height;
      snap.getContext('2d').drawImage(src, 0, 0);
    } catch (e) { return null; }
    var cs = getComputedStyle(src);
    snap.style.width = src.style.width; snap.style.height = src.style.height;
    snap.style.opacity = cs.opacity;
    if (cs.filter && cs.filter !== 'none') snap.style.filter = cs.filter;
    /* the old ground: the background layer's paint over the body's own (colour, NieR's grid) */
    var body = this.bodyEl, bcs = getComputedStyle(body), lcs = getComputedStyle(this.bgLayer);
    var ground = el('div', 'pmt-xf pmt-xf-ground pmt-calm'), gs = ground.style;
    var clear = /^(transparent|rgba\(0, 0, 0, 0\))$/.test(lcs.backgroundColor);
    gs.backgroundColor = clear ? bcs.backgroundColor : lcs.backgroundColor;
    var layers = [lcs, bcs].filter(function (c) { return c.backgroundImage && c.backgroundImage !== 'none'; });
    if (layers.length) {
      ['backgroundImage', 'backgroundSize', 'backgroundPosition', 'backgroundRepeat'].forEach(function (k) {
        gs[k] = layers.map(function (c) { return c[k]; }).join(', ');
      });
    }
    /* a see-through ground (Glass) cannot be laid over the new one: the two tints would stack into a darker third.
       There the tint itself changes (60-motion.css, .pmt-recolor .pmt-body) and only the text is laid over */
    if (!layers.length && alphaOf(gs.backgroundColor) < 0.99) ground = null;
    var text = el('div', 'pmt-xf pmt-xf-text pmt-calm');
    text.appendChild(snap);
    var edge = el('div', 'pmt-xf-edge pmt-calm');
    /* geometry for the looks' masks: the origin, the body's size and each layer's offset inside the body */
    var B = body.getBoundingClientRect(), S = this.screen.getBoundingClientRect();
    if (!from) {
      /* from the Appearance surface that is open (the Customize screen's dialog, not its full-window layer) */
      var po = this.pop && (this.pop.querySelector('.pmt-cz-dialog') || this.pop), pr = po && po.getBoundingClientRect();
      from = pr && pr.width ? { x: pr.left, y: pr.top + Math.min(120, pr.height / 2) } : { x: B.left + B.width / 2, y: B.top + B.height / 2 };
    }
    var ox = from.x - B.left, oy = from.y - B.top;
    var rad = Math.ceil(Math.max(Math.hypot(ox, oy), Math.hypot(B.width - ox, oy), Math.hypot(ox, B.height - oy), Math.hypot(B.width - ox, B.height - oy))) + 72;
    var geo = function (node, dx, dy, dr) {
      var st = node.style;
      st.setProperty('--pmt-xf-ox', ox + 'px'); st.setProperty('--pmt-xf-oy', oy + 'px');
      st.setProperty('--pmt-xf-bw', B.width + 'px'); st.setProperty('--pmt-xf-bh', B.height + 'px'); st.setProperty('--pmt-xf-rad', rad + 'px');
      st.setProperty('--pmt-xf-dx', dx + 'px'); st.setProperty('--pmt-xf-dy', dy + 'px'); st.setProperty('--pmt-xf-dr', dr + 'px');
    };
    if (ground) geo(ground, 0, 0, 0);
    geo(edge, 0, 0, 0);
    geo(text, S.left - B.left, S.top - B.top, B.right - S.right);
    return { ground: ground, text: text, edge: edge };
  };
  View.prototype._recolor = function (xf) {
    var self = this, list = this._xf || (this._xf = []);
    /* underneath any recolour still running: it keeps taking away what it covers */
    if (xf.ground) this.bodyEl.insertBefore(xf.ground, this.bgLayer.nextSibling);
    this.screen.insertBefore(xf.text, this.trailCanvas.nextSibling);
    this.bodyEl.appendChild(xf.edge);
    var mine = [xf.ground, xf.text, xf.edge].filter(Boolean);
    list.push(mine);
    /* at most three at once (a fast run of hovers): the oldest, nearly gone, goes now */
    while (list.length > 3) list.shift().forEach(function (n) { n.remove(); });
    this._xfFrames = this.renderer.stats ? this.renderer.stats.frames : 0;
    var left = mine.length;
    mine.forEach(function (n) {
      Motion.play(n, 'pmt-in', function () {
        n.remove();
        if (--left) return;
        var i = list.indexOf(mine); if (i >= 0) list.splice(i, 1);
        if (!list.length) self.root.classList.remove('pmt-recolor');
      });
    });
  };
  /* the screen ground and text colour as the renderer paints default cells (OSC 10/11 over the scheme, mapped on mono
     schemes), so the contrast floor measures what is shown */
  View.prototype._applyDynamicColors = function () {
    var th = this.theme, d = this.renderer.defaults();
    this.root.style.setProperty('--pmt-bg', C.css(d.bg, th.bgAlpha === undefined ? 1 : th.bgAlpha));
    this.root.style.setProperty('--pmt-bg-solid', C.toHex(d.bg));
    this.root.style.setProperty('--pmt-fg', C.toHex(d.fg));
  };
  /* the ground (round 2): a design of T.Grounds drawn as CSS, a painted scene at the terminal's own size, a moving
     layer, your own picture, a solid colour or the scheme's surface. Returns the colour the text's contrast floor
     measures against (the design's worst pixel under its scrim), or null for the scheme's own surface */
  function sizeStep(n) { return Math.max(160, Math.min(2560, Math.round((n || 960) / 160) * 160)); }
  View.prototype._applyBackground = function (bg, preRect) {
    var L = this.bgLayer, th = this.theme, G = T.Grounds, ground = typeof bg.ground === 'number' ? bg.ground : null, dim = 0;
    this._bgSpec = bg; this._bgKey = '';
    if (L.getAttribute('style') !== '') L.style.cssText = '';
    var classes = 'pmt-bglayer pmt-bg-' + (bg.kind || 'theme') + (bg.cat ? ' pmt-bg-' + bg.cat : '') + (bg.custom ? ' pmt-bg-custom' : '') + (bg.motion ? ' pmt-bg-moving' : '');
    if (L.className !== classes) L.className = classes;
    var mv = this.bgMove, moving = !!(bg.motion && G);
    if (!moving) { if (mv.hidden !== true) mv.hidden = true; if (mv.getAttribute('style') !== '') mv.style.cssText = ''; mv.removeAttribute('data-anim'); }
    if ((bg.paint || moving) && G && th) {
      var r = preRect || this.bodyEl.getBoundingClientRect(), w = r.width || 960, h = r.height || 600;
      this._bgKey = sizeStep(w) + 'x' + sizeStep(h);
      var worsts = [], po = { blur: bg.blur, rowPx: this.metrics ? this.metrics.cellH : 17, rect: { x: r.left, y: r.top, w: w, h: h } };
      if (bg.paint) {
        var P = G.paint(bg.paint, th, w, h, po);
        if (P) { L.style.background = 'center / cover no-repeat url("' + P.url + '"), ' + C.toHex(th.bg); if (P.worst !== null) worsts.push(P.worst); }
      } else L.style.background = bg.base || C.toHex(th.bg);
      if (moving) {
        var M = G.paint(bg.motion.id, th, w, h, { rowPx: po.rowPx, rect: po.rect });
        mv.hidden = !M;
        if (M) {
          mv.style.backgroundImage = 'url("' + M.url + '")';
          mv.style.setProperty('--pmt-bgm-ms', Math.round(bg.motion.ms) + 'ms');
          /* about 20 fps; NieR moves in its own visible steps, about 2.5 a second */
          mv.style.setProperty('--pmt-bgm-steps', String(Math.max(1, Math.round(bg.motion.ms / (T.look().nier ? 400 : 50)))));
          /* a Lively drift's second motion (its pulse), stepped the same way */
          if (bg.motion.pulse) { mv.style.setProperty('--pmt-bgm-pulse-ms', Math.round(bg.motion.pulse) + 'ms'); mv.style.setProperty('--pmt-bgm-steps2', String(Math.max(1, Math.round(bg.motion.pulse / (T.look().nier ? 400 : 50))))); }
          mv.setAttribute('data-anim', bg.motion.on ? bg.motion.anim : 'still');
          if (M.worst !== null) worsts.push(M.worst);
        }
      }
      if (worsts.length) {
        var w0 = G.worst(worsts, th), auto = G.scrim(w0, th);
        dim = 1 - (1 - auto) * (bg.strength === undefined ? 0.6 : bg.strength);
        ground = C.mix(w0, th.bg, dim);
      }
    } else if (bg.css) { L.style.background = bg.css; dim = bg.dim || 0; }
    else if (bg.custom && bg.url) {
      var fit = bg.fit || 'cover';
      L.style.backgroundImage = 'url("' + bg.url + '")';
      L.style.backgroundSize = fit === 'tile' || fit === 'center' ? 'auto' : fit;
      L.style.backgroundRepeat = fit === 'tile' ? 'repeat' : 'no-repeat';
      L.style.backgroundPosition = 'center';
      dim = bg.dim === undefined || bg.dim === null ? 0.45 : bg.dim;
    } else if (bg.kind === 'image' && bg.url) {
      L.style.backgroundImage = 'url("' + (bg.blurredUrl || bg.url) + '")';
      dim = bg.dim === undefined || bg.dim === null ? 0.35 : bg.dim;
    } else if (bg.kind === 'gradient' && bg.css) L.style.background = bg.css;
    else if (bg.kind === 'solid' && bg.color) L.style.background = bg.color;
    this.bgScrim.style.opacity = dim > 0 ? String(Math.round(dim * 1000) / 1000) : '0';
    /* a picture on a scheme with no contrast to spare is veiled in white or black, not the scheme's ground (round 4) */
    this.bgScrim.style.background = bg.custom && bg.veil ? bg.veil : '';
    /* Glass: a design is laid on the glass at Glass's own opacity, so the app still shows through as it does on the
       theme surface (no blur is added, F3-431) */
    if (typeof bg.alpha === 'number' && bg.alpha < 1) L.style.opacity = String(bg.alpha);
    if (this.fx && this.fx.groundLive) this.fx.groundLive();
    this.root.classList.toggle('pmt-bg-moves', moving && !!bg.motion.on);
    return ground;
  };
  /* a painted ground follows the terminal's size in 160 px steps: repainted only when a step changes */
  View.prototype._groundSized = function () {
    var bg = this._bgSpec; if (!bg || !(bg.paint || bg.motion) || !this._bgKey) return;
    var r = this.bodyEl.getBoundingClientRect(), key = sizeStep(r.width) + 'x' + sizeStep(r.height);
    if (key !== this._bgKey) { this.contrastGround = this._applyBackground(bg); this.renderer.invalidate(); this.schedule(true); }
  };
  /* ... once a resize settles, never inside the resize frame */
  View.prototype._groundSoon = function () {
    var self = this; clearTimeout(this._groundTimer);
    if (this._bgKey) this._groundTimer = setTimeout(function () { self._groundTimer = 0; if (self.visible) self._groundSized(); }, 250);
  };
  /* cell metrics for the current font at the current device pixel ratio */
  View.prototype._measure = function () {
    var f = this.appearance.font;
    this.metrics = T.Metrics.measure({ family: f.family, fontPx: f.size, weight: f.weight, boldWeight: f.boldWeight,
      lineHeight: f.lineHeight, letterSpacing: f.letterSpacing, dpr: window.devicePixelRatio || 1, crisp: !!f.crisp });
  };

  /* ---- geometry ---- */
  View.prototype.layout = function (force, knownW, knownH) {
    var m = this.metrics; if (!m) return;
    /* the ratio changed (zoom, another monitor): measure again so a cell stays a whole number of device pixels */
    if (m.dpr !== (window.devicePixelRatio || 1)) { this._measure(); m = this.metrics; force = true; }
    var w = knownW || this.screen.clientWidth, h = knownH || this.screen.clientHeight;
    if (!w || !h) return;
    if (w !== this._lastLayoutW || h !== this._lastLayoutH) {
      this._lastLayoutW = w; this._lastLayoutH = h;
      this._geoGen = (this._geoGen || 0) + 1;
    }
    var ap = this.appearance, px = ap.padding ? ap.padding.x : 8, py = ap.padding ? ap.padding.y : 6;
    var cols = Math.max(2, Math.floor((w - px * 2) / m.cellW)), rows = Math.max(1, Math.floor((h - py * 2) / m.cellH));
    var changed = cols !== this.term.cols || rows !== this.term.rows;
    if (changed) {
      this.session.resize(cols, rows);
      if (this.followBottom) this.scrollAbs = this.bottomAbs();
    }
    var cw = cols * m.devW, ch = rows * m.devH;
    var canvasChanged = this.canvas.width !== cw || this.canvas.height !== ch || force;
    if (canvasChanged) {
      this.canvas.width = cw; this.canvas.height = ch;
      this.canvas.style.width = (cw / m.dpr) + 'px'; this.canvas.style.height = (ch / m.dpr) + 'px';
      [this.fxCanvas, this.trailCanvas].forEach(function (c) { c.width = cw; c.height = ch; c.style.width = (cw / m.dpr) + 'px'; c.style.height = (ch / m.dpr) + 'px'; });
      this.renderer.invalidate();
    }
    /* inside a bezel the grid sits in the middle of the glass, so the housing is as wide on every side (the part of a
       cell left over goes half to each side, in whole device pixels) */
    var ox = 0, oy = 0, bez = this.bezel && this.bezel.on();
    if (bez) { ox = Math.max(0, Math.floor((w - px * 2 - cols * m.cellW) / 2 * m.dpr) / m.dpr); oy = Math.max(0, Math.floor((h - py * 2 - rows * m.cellH) / 2 * m.dpr) / m.dpr); }
    this.gridLeft = px + ox; this.gridTop = py + oy;
    var off = bez ? this.gridLeft + ',' + this.gridTop : '';
    if (off !== this._gridOff) {
      this._gridOff = off;
      if (bez) { this.root.style.setProperty('--pmt-grid-x', this.gridLeft + 'px'); this.root.style.setProperty('--pmt-grid-y', this.gridTop + 'px'); }
      else { this.root.style.removeProperty('--pmt-grid-x'); this.root.style.removeProperty('--pmt-grid-y'); }
    }
    if (bez) this.bezel.layout(w, h, this.gridLeft, this.gridTop, cols * m.cellW, rows * m.cellH, m.dpr);
    /* The four vars below are inherited by the whole terminal subtree: rewriting them on every 120ms
       drag tick restyled it even when the grid had not moved a whole cell, and the unconditional full
       repaint followed. Write and repaint only what actually changed. */
    var varSig = m.cellW + '|' + m.cellH + '|' + this.appearance.font.family + '|' + this.appearance.font.size;
    var varsChanged = varSig !== this._varSig;
    if (varsChanged) {
      this._varSig = varSig;
      this.root.style.setProperty('--pmt-cell-h', m.cellH + 'px');
      this.root.style.setProperty('--pmt-cell-w', m.cellW + 'px');
      this.root.style.setProperty('--pmt-font', this.appearance.font.family);
      this.root.style.setProperty('--pmt-font-size', this.appearance.font.size + 'px');
    }
    if (changed || canvasChanged || varsChanged || off !== this._lastOffPainted) {
      this._lastOffPainted = off;
      this.marksDirty = true;
      this.schedule(true);
    }
  };
  View.prototype.bottomAbs = function () { var b = this.term.buf; return b.trimmed + b.lines.length - b.rows; };
  View.prototype.topAbs = function () { var b = this.term.buf; return b.trimmed; };
  View.prototype.viewTop = function () {
    var b = this.term.buf;
    if (b.isAlt || this.followBottom) return this.bottomAbs();
    return T.util.clamp(this.scrollAbs, b.trimmed, this.bottomAbs());
  };
  View.prototype.scrollTo = function (abs, opts) {
    var bottom = this.bottomAbs();
    abs = T.util.clamp(Math.round(abs), this.topAbs(), bottom);
    this.scrollAbs = abs; this.followBottom = abs >= bottom;
    this.marksDirty = true;
    this.schedule();
  };
  View.prototype.scrollBy = function (lines) { this.scrollTo(this.viewTop() + lines); };
  /* wheel: animated line steps when smooth scrolling is on (eases over a few frames), instant otherwise */
  View.prototype.wheelScroll = function (lines) {
    var fx = this.appearance && this.appearance.effects;
    if (!fx || !fx.smoothScroll || motionOff()) { this.scrollBy(lines); return; }
    this._wheelTarget = (this._wheelAnim ? this._wheelTarget : this.viewTop()) + lines;
    var self = this;
    if (this._wheelAnim) return;
    var step = function () {
      var cur = self.viewTop(), d = self._wheelTarget - cur;
      if (!d) { self._wheelAnim = 0; return; }
      var mv = Math.sign(d) * Math.max(1, Math.round(Math.abs(d) * 0.35));
      self.scrollTo(cur + mv);
      if (self.viewTop() === cur) { self._wheelAnim = 0; return; }
      self._wheelAnim = requestAnimationFrame(step);
    };
    this._wheelAnim = requestAnimationFrame(step);
  };
  View.prototype.cellFromPoint = function (clientX, clientY) {
    var r = this.canvas.getBoundingClientRect(), m = this.metrics;
    var x = clientX - r.left, y = clientY - r.top;
    if (this.fx && this.fx.mapPointer) { var mp = this.fx.mapPointer(x, y, r.width, r.height); if (!mp) return null; x = mp.x; y = mp.y; }
    var col = Math.floor(x / m.cellW), row = Math.floor(y / m.cellH);
    return { col: T.util.clamp(col, 0, this.term.cols - 1), row: T.util.clamp(row, 0, this.term.rows - 1), px: x, py: y,
      abs: this.viewTop() + T.util.clamp(row, 0, this.term.rows - 1), inside: col >= 0 && row >= 0 && col < this.term.cols && row < this.term.rows,
      half: (x / m.cellW) - col >= 0.5 };
  };
  /* where a cell's top-left corner shows, in overlay px: under Full CRT through the same warp the text is drawn with */
  View.prototype.cellToOverlay = function (col, row) {
    var m = this.metrics, x = col * m.cellW, y = row * m.cellH;
    if (this.fx && this.fx.unmapPointer) {
      var p = this.fx.unmapPointer(x, y, this.canvas.width / m.dpr, this.canvas.height / m.dpr);
      if (p) { x = p.x; y = p.y; }
    }
    return { left: this.gridLeft + x, top: this.gridTop + y };
  };

  /* ---- render loop ---- */
  View.prototype.schedule = function (full) {
    if (full) this.fullPending = true;
    if (this.raf || !this.visible) return;
    var self = this;
    this.raf = requestAnimationFrame(function () { self.raf = 0; self.frame(); });
  };
  View.prototype.frame = function () {
    var term = this.term;
    /* synchronized output (mode 2026): hold presents until it ends or 150 ms pass */
    if (term.modes.sync && T.util.now() - term.syncSince < 150) { var self = this; setTimeout(function () { self.schedule(); }, 16); return; }
    var full = this.fullPending; this.fullPending = false;
    this.renderer.render(full);
    if (this.fx) this.fx.frame();
    if (this.bezel) this.bezel.frame();
    if (this.marksDirty) { this.marksDirty = false; this._renderGutter(); this._renderScrollbar(); this._renderSticky(); }
    else this._renderScrollbarThumb();
    if (this.agent) this.agent.frame();
    /* keep the hidden input at the cursor so IME candidate windows open there */
    var m = this.metrics, cur = term.buf.cursor;
    if (m) { var at = this.cellToOverlay(cur.x, cur.y); this.input.style.left = at.left + 'px'; this.input.style.top = at.top + 'px'; this.input.style.height = m.cellH + 'px'; }
    this.emit('frame');
  };
  /* the focused cursor blinks unless the program or the setting asks for a steady one, or motion is off */
  View.prototype._cursorBlinks = function () {
    var term = this.term, cs = term.cursorStyle || this.opts.cursor;
    var blink = term.modes.cursorBlink !== null && term.modes.cursorBlink !== undefined ? term.modes.cursorBlink : cs.blink;
    return !!blink && !motionOff();
  };
  View.prototype.cursorVisible = function () {
    if (!this.term.modes.cursorVisible) return false;
    if (!this.focused || !this._cursorBlinks()) return true;
    return this.blinkOn;
  };
  /* the blink's phase is _blinkPhase. Stepped looks show it through blinkOn; the eased looks keep blinkOn true and
     fade cursorAlpha toward it */
  View.prototype._blinkTick = function () {
    if (!this.focused || !this.visible) return;
    var fx = this.appearance && this.appearance.effects;
    var eased = !!(fx && fx.blink === 'eased') && !motionOff();
    var phase = this._blinkPhase !== false;
    /* the cursor rests on when it does not blink, and blinking stops after 15 s without input */
    var next = !this._cursorBlinks() || T.util.now() - this.lastInput > 15000 ? true : !phase;
    this._blinkPhase = next;
    if (!eased) {
      if (next === this.blinkOn && (this.cursorAlpha === undefined || this.cursorAlpha === 1)) return;
      this._fadeGen = (this._fadeGen || 0) + 1; /* a fade left over from an eased look stops where it is */
      this.blinkOn = next; this.cursorAlpha = 1;
      this.schedule();
      return;
    }
    if (next === phase && this.blinkOn) return;
    /* Friendly and Glass: the cursor fades over 150 ms instead of stepping (five frames per phase) */
    var self = this, to = next ? 1 : 0, t0 = T.util.now(), gen = this._fadeGen = (this._fadeGen || 0) + 1;
    var from = this.blinkOn ? (this.cursorAlpha === undefined ? 1 : this.cursorAlpha) : 0;
    var step = function () {
      if (gen !== self._fadeGen) return; /* input, focus or a later phase took over */
      var k = Math.min(1, (T.util.now() - t0) / 150);
      self.cursorAlpha = from + (to - from) * (k * k * (3 - 2 * k));
      self.schedule();
      if (k < 1) requestAnimationFrame(step);
    };
    this.blinkOn = true; /* stay drawable while fading; alpha carries the phase */
    requestAnimationFrame(step);
  };
  /* input and focus show the cursor at once and start its blink over */
  View.prototype._wakeCursor = function () {
    this.lastInput = T.util.now();
    this.blinkOn = true; this._blinkPhase = true; this.cursorAlpha = 1;
    this._fadeGen = (this._fadeGen || 0) + 1;
  };
  View.prototype.overlayKey = function (abs, y, line) {
    var k = '';
    var sel = this.selectionSpan(abs); if (sel) k += 's' + sel[0] + '-' + sel[1];
    var f = this.findSpans(abs); if (f) k += 'f' + f.map(function (m) { return m.x0 + ':' + m.x1 + (m.current ? '*' : ''); }).join(',');
    var b = this.term.buf;
    if (abs === b.abs(b.cursor.y)) k += 'c' + b.cursor.x + (this.cursorVisible() ? 1 : 0) + (this.focused ? 'f' : '') + (this.secretInput ? 'L' : '') + Math.round((this.cursorAlpha === undefined ? 1 : this.cursorAlpha) * 8) + JSON.stringify(this.term.cursorStyle || this.opts.cursor);
    if (this.hoverRange && this.hoverRange.abs === abs) k += 'h' + this.hoverRange.x0;
    if (this.hoverLinkId) k += 'l' + this.hoverLinkId;
    return k;
  };
  View.prototype.selectionSpan = function (abs) { return this.selection ? this.selection.span(abs, this.term.cols) : null; };
  View.prototype.findSpans = function (abs) { return this.findState ? this.findState.spans(abs) : null; };
  View.prototype.isHoverLink = function (abs, x, linkId) {
    if (linkId && linkId === this.hoverLinkId) return true;
    var h = this.hoverRange;
    return !!(h && h.abs === abs && x >= h.x0 && x < h.x1);
  };

  /* ---- header row and tab label (D12) ---- */
  View.prototype._cwd = function () {
    var sh = this.session.shell, inner = sh; while (inner && inner.child) inner = inner.child;
    return inner ? inner.short(inner.cwd) : (this.session.cwd || '~');
  };
  View.prototype._branch = function () {
    var sh = this.session.shell, inner = sh; while (inner && inner.child) inner = inner.child;
    if (!inner) return '';
    return inner.vfs && inner.vfs.gitBranch ? (inner.vfs.gitBranch(inner.cwd) || '') : (inner.cwd.indexOf('tastebook') >= 0 ? 'main' : '');
  };
  View.prototype._running = function () {
    var cmds = this.term.commands, c = cmds[cmds.length - 1];
    return c && c.state === 'running' ? c : null;
  };
  View.prototype._headerLeft = function () {
    var left = [{ id: 'cwd', text: this._cwd ? this._cwd() : '~', mono: true, title: 'Folder' }];
    var br = this._branch ? this._branch() : '';
    if (br) left.push({ id: 'branch', text: br, icon: 'git', title: 'Branch', priority: 1 });
    var run = this._running ? this._running() : null;
    if (run) left.push(this._runFact(run)); else this._runEl = null;
    return left;
  };
  /* the running command and its elapsed time m:ss. The host draws `el` in place of the text, so the time ticks in
     place and never ellipsizes with the command; a host that draws text and detail only (the harness's) gets detail */
  View.prototype._runFact = function (run) {
    var cmd = run.cmdline.length > 48 ? run.cmdline.slice(0, 47) + '…' : run.cmdline, r = this._runEl;
    if (!r || r._cmd !== cmd) {
      r = this._runEl = el('span', 'pmt-hrow-run'); r._cmd = cmd;
      r.appendChild(el('span', 'pmw-hfact-t')).textContent = cmd;
      r._t = r.appendChild(el('span', 'pmt-hrow-elapsed'));
    }
    var t = T.util.fmtElapsed(Date.now() - run.start);
    r._t.textContent = t;
    return { id: 'run', text: cmd, detail: t, el: r, icon: 'clock', title: 'Running: ' + run.cmdline, priority: 2 };
  };
  View.prototype._headerActions = function () {
    var self = this, api = this.api;
    return [
      { id: 'find', label: 'Find', icon: 'search', shortcut: T.keys.label('find'), run: function () { self.openFind(); } },
      { id: 'split', label: 'Split', icon: 'splitRight', shortcut: T.keys.label('split'), run: function () { self.split(); } },
      { id: 'max', label: api && api.isMaximized && api.isMaximized() ? 'Restore' : 'Maximize', icon: api && api.isMaximized && api.isMaximized() ? 'restore' : 'maximize', run: function () { self.toggleMaximize(); } },
      /* the row's `menu` takes the contract's item shape (CONTRACT section 5) and toggles on its button */
      { id: 'more', label: 'More', icon: 'more', menu: function () { return self.moreMenu(); } }
    ];
  };
  View.prototype._updateHeader = function () {
    if (!this.hrow) return;
    var left = this._headerLeft();
    /* once the host shows our element its time updates in place, so the ticking time leaves the signature and the row
       is rebuilt only when something else in it changes */
    var live = !!(this._runEl && this._runEl.isConnected);
    var sig = JSON.stringify(left, function (k, v) { return k === 'el' || (live && k === 'detail') ? undefined : v; });
    if (sig !== this._hsig) { this._hsig = sig; this.hrow.set({ left: left }); }
  };
  View.prototype._updateLabel = function () {
    if (!this.api || !this.api.update) return;
    var fgName = this.session.foreground();
    var proc = fgName || (this.session.shell && this.session.shell.child ? 'ssh' : this.session.profile.shell);
    var folder = base(this._cwd());
    var label = proc + ' · ' + folder;
    var last = this.lastExit;
    var title = label + (this.session.state === 'ended' ? ' (ended)' : '') + (this.agentName ? ' · ' + this.agentName + ' is driving' : '');
    var upd = { label: label, title: title, busy: !!fgName, exitCode: last && last !== 0 ? last : null };
    var sig = JSON.stringify(upd);
    if (sig !== this._lsig) { this._lsig = sig; this.api.update(upd); }
  };
  /* push the label again even if it has not changed here: a layout the host rebuilt (Apply layout, fresh) keeps this
     view but gives the tab a new record that reads the kind's 'Terminal' until the terminal names it (D12) */
  View.prototype.refreshLabel = function () { this._lsig = ''; this._updateLabel(); if (this.agentName && this.api && this.api.update) this.api.update({ agent: this.agentName }); };
  View.prototype.setAgent = function (name) {
    this.agentName = name || null;
    if (this.api && this.api.update) this.api.update({ agent: this.agentName });
    this._lsig = ''; this._updateLabel();
  };

  View.prototype._onCommand = function (e) {
    var c = e.cmd;
    if (e.type === 'end' && c && !c.empty) {
      this.lastExit = c.exit;
      this._updateLabel();
      var dur = c.end - c.start;
      if (c.exit && c.exit !== 0) this.announce((c.cmdline || 'Command') + ' failed with exit code ' + c.exit);
      else if (dur > 10000 && !this.focused) this.announce((c.cmdline || 'Command') + ' finished');
      if (!this.focused && dur > 10000 && this.api && this.api.update) this.api.update({ attention: true });
    }
    if (e.type === 'exec') { this.lastExit = null; this._updateLabel(); }
    this.marksDirty = true;
    this._updateHeader();
    this._timers();
    this.schedule();
  };

  /* ---- gutter: one glyph per prompt line (D13), never a stripe ---- */
  /* the marks are kept per command and only changed where they differ, so a mark that settles (running to done or
     failed) plays its settle once while the view scrolls or repaints around it */
  View.prototype._renderGutter = function () {
    var g = this.gutter, m = this.metrics, buf = this.term.buf, self = this;
    var marks = this._marks || (this._marks = new Map());
    if (buf.isAlt) { marks.clear(); g.innerHTML = ''; g.classList.add('pmt-gutter-alt'); return; }
    if (g.classList.contains('pmt-gutter-alt')) g.classList.remove('pmt-gutter-alt');
    var top = this.viewTop(), rows = buf.rows, cmds = this.term.commands, seen = new Set();
    this._gutterCmds = [];
    for (var i = cmds.length - 1; i >= 0; i--) {
      var c = cmds[i];
      if (!c.promptLine) continue;
      var abs = buf.absOf(c.promptLine);
      if (abs < 0) continue;
      if (abs < top - 1) break;
      if (abs >= top + rows) continue;
      if (c.empty && c.state === 'done') continue;
      var kind = c.state === 'running' ? 'run' : c.state === 'done' ? (c.exit === 0 ? 'ok' : c.exit === null ? 'idle' : 'fail') : 'idle';
      var agent = /^agent:/.test(c.by);
      var label = (c.cmdline ? c.cmdline : 'Prompt') + (kind === 'fail' ? ', exit ' + c.exit : kind === 'ok' ? ', exit 0' : kind === 'run' ? ', running' : c.indeterminate ? ', ended with the earlier session' : '') + (agent ? ', typed by ' + c.by.slice(6) : '');
      this._gutterCmds.push(c);
      seen.add(c.id);
      var r = marks.get(c.id);
      if (!r) {
        r = { el: el('button') };
        r.el.type = 'button'; r.el.setAttribute('data-pmt-cmd', c.id);
        marks.set(c.id, r);
      }
      if (r.kind !== kind || r.agent !== agent) {
        /* only a change the person could see plays: a mark that was showing as running settles, a waiting prompt
           whose command starts fills in */
        var shown = r.el.isConnected, cue = shown && r.kind === 'run' && (kind === 'ok' || kind === 'fail') ? 'pmt-settle' : shown && r.kind === 'idle' && kind === 'run' ? 'pmt-start' : '';
        r.el.className = 'pmt-mark pmt-calm pmt-mark-' + kind + (agent ? ' pmt-mark-agent' : '');
        r.el.innerHTML = agent ? SVG.agent : SVG[kind];
        r.kind = kind; r.agent = agent;
        if (cue) Motion.play(r.el, cue);
      }
      /* beside the row's first cell as it is shown: under Full CRT the case insets the picture and the tube bends it,
         so the mark follows the curved row start instead of its flat grid position (the cell's centre: the screen's
         very edge maps to nothing) */
      var y = Math.round(this.cellToOverlay(0.5, abs - top + 0.5).top - m.cellH / 2);
      if (r.top !== y) { r.top = y; r.el.style.top = y + 'px'; }
      if (r.h !== m.cellH) { r.h = m.cellH; r.el.style.height = m.cellH + 'px'; }
      if (r.label !== label) {
        r.label = label; r.el.setAttribute('aria-label', label); r.el.setAttribute('data-pm-hover-label', label);
        r.el.setAttribute('data-pm-hover-detail', 'Copy, rerun or select this command and its output');
      }
      if (!r.el.isConnected) g.appendChild(r.el);
    }
    marks.forEach(function (r, id) { if (!seen.has(id)) { r.el.remove(); marks.delete(id); } });
    if (!g._bound) {
      g._bound = true;
      g.addEventListener('click', function (e) {
        var b = e.target.closest('.pmt-mark'); if (!b) return;
        var id = +b.getAttribute('data-pmt-cmd');
        var cmd = self.term.commands.find(function (c) { return c.id === id; });
        if (cmd) self.markMenu(cmd, b);
      });
    }
  };
  View.prototype.markMenu = function (cmd, anchor) {
    var self = this, out = this.term.commandOutput(cmd);
    var who = /^agent:/.test(cmd.by) ? cmd.by.slice(6) + ' typed this' : 'You typed this';
    /* a prompt still waiting for its command has nothing to copy or rerun yet */
    var waiting = cmd.state === 'prompt' || cmd.state === 'input', has = !!cmd.cmdline;
    /* an indeterminate command's end is only the last save before the page went away, so its time is a lower bound */
    var meta = waiting ? 'Waiting for a command' : cmd.state === 'running' ? 'Running · ' + who
      : (cmd.indeterminate ? 'Ended with the earlier session' : cmd.exit === 0 ? 'Exit 0' : cmd.exit === null ? 'Ended' : 'Exit ' + cmd.exit) +
        (cmd.end && cmd.start ? ' · ' + (cmd.indeterminate ? 'at least ' : '') + T.util.fmtElapsed(cmd.end - cmd.start) : '') + (has ? ' · ' + who : '');
    var items = [
      { id: 'meta', label: has ? cmd.cmdline : waiting ? 'This prompt' : '(empty)', detail: meta, disabled: true },
      '-',
      { id: 'copy-cmd', label: 'Copy command', disabled: !has, run: function () { self.copyText(cmd.cmdline); } },
      { id: 'copy-out', label: 'Copy output', disabled: !out, run: function () { self.copyText(out); } },
      { id: 'rerun', label: 'Rerun', disabled: !has || this.session.state !== 'running', run: function () { self.session.input(cmd.cmdline + '\r', 'user'); self.focus(); } },
      { id: 'insert', label: 'Insert command', detail: 'Without Enter', disabled: !has || this.session.state !== 'running', run: function () { self.session.input(cmd.cmdline, 'user'); self.focus(); } },
      { id: 'open-out', label: 'Open output in an editor tab', disabled: !out, run: function () { self.openOutput(cmd); } },
      { id: 'select', label: 'Select output', disabled: !out, run: function () { if (self.selectCommandOutput) self.selectCommandOutput(cmd); } }
    ];
    this.menu(items, anchor);
  };
  View.prototype.openOutput = function (cmd) {
    var text = this.term.commandOutput(cmd);
    var spec = { kind: 'editor', title: (cmd.cmdline || 'output') + ' output', text: text, language: 'text' };
    if (this.api && this.api.open) this.api.open(spec); else if (window.PM_HOME) window.PM_HOME.open(spec);
  };
  View.prototype.revealCommand = function (cmd) {
    var abs = this.term.primary.absOf(cmd.promptLine);
    if (abs >= 0) this.scrollTo(abs - 1);
  };
  View.prototype.jumpCommand = function (dir) {
    var buf = this.term.primary, top = this.viewTop(), list = this.term.commands.filter(function (c) { return c.promptLine && !(c.empty && c.state === 'done'); });
    var target = null, i, abs;
    if (dir < 0) { for (i = list.length - 1; i >= 0; i--) { abs = buf.absOf(list[i].promptLine); if (abs >= 0 && abs < top) { target = list[i]; break; } } }
    else { for (i = 0; i < list.length; i++) { abs = buf.absOf(list[i].promptLine); if (abs > top) { target = list[i]; break; } } }
    if (target) { this.scrollTo(buf.absOf(target.promptLine)); this.announce((target.cmdline || 'Prompt') + (target.exit ? ', exit ' + target.exit : '')); }
    else if (dir > 0) this.scrollTo(this.bottomAbs());
  };

  /* ---- sticky command header: the command whose output fills the top of the view ---- */
  View.prototype._renderSticky = function () {
    var buf = this.term.buf, top = this.viewTop(), s = this.sticky;
    var cmd = null;
    if (!buf.isAlt && this.opts.stickyHeader !== false) {
      var list = this.term.commands;
      for (var i = list.length - 1; i >= 0; i--) {
        var c = list[i]; if (!c.promptLine || !c.outputLine) continue;
        var a = buf.absOf(c.promptLine);
        if (a < 0) continue;
        if (a >= top) continue;            /* its prompt is still on screen: no sticky needed */
        var endA = c.endLine ? buf.absOf(c.endLine) - (c.endCol === 0 ? 1 : 0) : Infinity;
        if (endA >= top + 1) cmd = c;      /* its output still fills the top of the view */
        break;
      }
    }
    if (!cmd) { if (s.hidden !== true) s.hidden = true; this.stickyCmd = null; return; }
    this.stickyCmd = cmd;
    var promptText = cmd.promptLine.text();
    s.hidden = false;
    s.innerHTML = '<span class="pmt-sticky-text">' + T.util.esc(promptText) + '</span><span class="pmt-sticky-meta">' + (cmd.state === 'running' ? 'Running' : cmd.exit === 0 ? 'Exit 0' : cmd.indeterminate ? 'Ended with the earlier session' : cmd.exit === null ? '' : 'Exit ' + cmd.exit) + '</span>';
    s.setAttribute('aria-label', 'Jump to command: ' + (cmd.cmdline || promptText));
    this._placeSticky();
  };
  /* Full CRT draws a bezel and bends the screen inside it: the header then sits inside the glass, from the top of the
     bent screen, instead of flat across the bezel. The shader's forward map (source to screen) places it */
  View.prototype._placeSticky = function () {
    var s = this.sticky, fx = this.fx, m = this.metrics;
    var gl = fx && fx.active && fx.cfg && fx.cfg.crt && fx.gl && fx.gl.unmapPointer ? fx.gl : null;
    var w = m ? this.term.cols * m.cellW : 0, h = m ? this.term.rows * m.cellH : 0, band = m ? m.cellH + 8 : 0;
    var top = gl && w && h ? gl.unmapPointer(w / 2, 0.5, w, h) : null;
    var lt = top && gl.unmapPointer(0.5, band, w, h), rt = top && gl.unmapPointer(w - 0.5, band, w, h);
    if (!top || !lt || !rt) { s.style.top = s.style.left = s.style.width = s.style.paddingLeft = ''; return; }
    s.style.top = (this.gridTop + top.y) + 'px';
    s.style.left = (this.gridLeft + lt.x) + 'px';
    s.style.width = (rt.x - lt.x) + 'px';
    s.style.paddingLeft = '0px'; /* the text starts where the bent first column does */
  };

  /* ---- scrollbar in the editor minimap's language: thumb box, heat-strip marks ---- */
  View.prototype._renderScrollbar = function () {
    var sb = this.sb, c = this.sbMarks, buf = this.term.buf;
    var h = sb.clientHeight, w = sb.clientWidth;
    if (!h) return;
    var dpr = window.devicePixelRatio || 1;
    c.width = Math.round(w * dpr); c.height = Math.round(h * dpr);
    var ctx = c.getContext('2d'); ctx.clearRect(0, 0, c.width, c.height);
    var total = buf.lines.length, first = buf.trimmed;
    sb.classList.toggle('pmt-sb-empty', total <= buf.rows || buf.isAlt);
    if (!buf.isAlt) {
      var cs = getComputedStyle(this.root);
      var colCmd = cs.getPropertyValue('--pmt-mark-cmd').trim() || 'rgba(128,128,128,.7)';
      var colBad = cs.getPropertyValue('--pmt-bad').trim() || '#e06c75';
      var colFind = cs.getPropertyValue('--pmt-warn').trim() || '#d19a66';
      var colCur = cs.getPropertyValue('--pmt-accent').trim() || '#61afef';
      var self = this;
      var y = function (abs) { return Math.round(((abs - first) / Math.max(1, total)) * c.height); };
      var markH = Math.max(2, Math.round(2 * dpr));
      this.term.commands.forEach(function (cmd) {
        if (!cmd.promptLine || (cmd.empty && cmd.state === 'done')) return;
        var a = buf.absOf(cmd.promptLine); if (a < 0) return;
        ctx.fillStyle = cmd.exit && cmd.exit !== 0 ? colBad : colCmd;
        var wide = cmd.exit && cmd.exit !== 0 ? 1 : 0.55;
        ctx.fillRect(Math.round(c.width * (1 - wide)), y(a), Math.round(c.width * wide), markH);
      });
      if (this.findState) this.findState.allMatches().forEach(function (mm) {
        ctx.fillStyle = mm.current ? colCur : colFind;
        ctx.fillRect(0, y(mm.abs), Math.round(c.width * 0.45), markH);
      });
      void self;
    }
    this._renderScrollbarThumb();
  };
  View.prototype._renderScrollbarThumb = function () {
    var buf = this.term.buf, h = this.sb.clientHeight; if (!h) return;
    var total = Math.max(buf.lines.length, 1), top = this.viewTop() - buf.trimmed;
    var th = Math.max(18, Math.round(h * buf.rows / total)), ty = Math.round((h - th) * (total > buf.rows ? top / (total - buf.rows) : 1));
    this.sbThumb.style.height = th + 'px'; this.sbThumb.style.transform = 'translateY(' + ty + 'px)';
  };
  View.prototype._bindScrollbar = function () {
    var self = this, sb = this.sb, drag = null;
    sb.addEventListener('pointerdown', function (e) {
      e.preventDefault();
      var r = sb.getBoundingClientRect(), buf = self.term.buf, total = buf.lines.length;
      var thumbR = self.sbThumb.getBoundingClientRect();
      if (e.clientY >= thumbR.top && e.clientY <= thumbR.bottom) drag = { y: e.clientY, top: self.viewTop() };
      else { var frac = (e.clientY - r.top) / r.height; self.scrollTo(buf.trimmed + frac * total - buf.rows / 2); drag = { y: e.clientY, top: self.viewTop() }; }
      sb.setPointerCapture(e.pointerId);
      sb.classList.add('pmt-sb-drag');
    });
    sb.addEventListener('pointermove', function (e) {
      if (!drag) return;
      var r = sb.getBoundingClientRect(), buf = self.term.buf, total = buf.lines.length;
      self.scrollTo(drag.top + (e.clientY - drag.y) / r.height * total);
    });
    sb.addEventListener('pointerup', function () { drag = null; sb.classList.remove('pmt-sb-drag'); });
  };

  /* ---- input ---- */
  View.prototype._bindInput = function () {
    var self = this, inp = this.input, composing = false;
    inp.addEventListener('focus', function () { self._setFocus(true); });
    inp.addEventListener('blur', function () { self._setFocus(false); });
    inp.addEventListener('compositionstart', function () { composing = true; self.root.classList.add('pmt-composing'); });
    inp.addEventListener('compositionend', function (e) { composing = false; self.root.classList.remove('pmt-composing'); if (e.data) self.type(e.data); inp.value = ''; });
    inp.addEventListener('input', function (e) {
      if (composing) { self._showPreedit(inp.value); return; }
      if (e.inputType === 'insertText' && e.data) { self.type(e.data); }
      inp.value = '';
    });
    inp.addEventListener('paste', function (e) { e.preventDefault(); var t = (e.clipboardData || window.clipboardData).getData('text'); self.paste(t); });
    inp.addEventListener('keydown', function (e) {
      if (composing || e.isComposing) return;
      self._wakeCursor();
      if (self.handleShortcut(e)) { e.preventDefault(); e.stopPropagation(); return; }
      var bytes = T.Input.encodeKey(e, self.term, self.opts);
      if (bytes === null) return;
      /* printable keys without modifiers come through 'input' so IME and dead keys work (DEL, Backspace's byte, sorts
         above the space but is not printable: the empty textarea fires no input event for it) */
      if (bytes.length === 1 && bytes >= ' ' && bytes !== '\x7f' && !e.ctrlKey && !e.altKey && !e.metaKey) return;
      e.preventDefault();
      self.type(bytes);
    });
    this.screen.addEventListener('focus', function () { inp.focus({ preventScroll: true }); });
  };
  View.prototype._showPreedit = function (text) {
    var p = this.preedit || (this.preedit = el('div', 'pmt-preedit'));
    if (!p.parentNode) this.overlays.appendChild(p);
    var m = this.metrics, cur = this.term.buf.cursor, at = this.cellToOverlay(cur.x, cur.y);
    p.textContent = text;
    p.style.left = at.left + 'px'; p.style.top = at.top + 'px';
    p.style.height = m.cellH + 'px';
    p.hidden = !text;
  };
  View.prototype.type = function (bytes) {
    if (this.preedit) this.preedit.hidden = true;
    if (this.session.state !== 'running') { if (/\r/.test(bytes) && this.endedRestart) this.endedRestart(); return; }
    if (!this.followBottom && !this.term.buf.isAlt) this.scrollTo(this.bottomAbs());
    if (this.selection && !this.selection.copyMode) this.clearSelection();
    var r = this.session.input(bytes, 'user');
    if (!r.ok) this.announce(r.reason === 'ended' ? 'The session has ended' : 'Input was not accepted');
  };
  View.prototype.paste = function (text) {
    if (!text) return;
    var self = this;
    var lines = text.replace(/\r\n?/g, '\n').split('\n');
    if (lines.length > 1 && lines[lines.length - 1] === '') lines.pop();
    if (lines.length > 1 && !this.term.modes.bracketedPaste) {
      /* multi-line paste without bracketed paste would run each line: ask first, inline, never a modal */
      this.notice({ id: 'paste', tone: 'warn', focus: true, text: 'Paste ' + lines.length + ' lines? Each line will run as a command.',
        actions: [{ label: 'Paste', primary: true, run: function () { self.session.input(T.Input.encodePaste(text, self.term), 'user'); self.focus(); } },
          { label: 'Paste as one line', run: function () { self.session.input(T.Input.encodePaste(lines.join(' '), self.term), 'user'); self.focus(); } },
          { label: 'Cancel', run: function () { self.focus(); } }] });
      return;
    }
    this.session.input(T.Input.encodePaste(text, this.term), 'user');
  };
  View.prototype._setFocus = function (on) {
    if (this.focused === on) return;
    this.focused = on;
    this.term.focused = on;
    this.root.classList.toggle('pmt-focused', on);
    var seq = T.Input.focus(on, this.term);
    if (seq && this.session.state === 'running' && this.session.shell) this.session.shell.deliver(seq, 'terminal');
    if (on && this.api && this.api.update) this.api.update({ attention: false });
    this._wakeCursor();
    this.schedule(true);
    this.emit('focus', on);
  };
  View.prototype.focus = function () { this.input.focus({ preventScroll: true }); };

  /* terminal-scoped shortcuts (T.keys has the map) */
  View.prototype.handleShortcut = function (e) {
    var k = T.keys.match(e);
    if (!k) return false;
    switch (k) {
      case 'find': this.openFind(); return true;
      case 'copy': if (this.selection) { this.copySelection(); return true; } return false;
      case 'paste': if (navigator.clipboard && navigator.clipboard.readText) { var self = this; navigator.clipboard.readText().then(function (t) { self.paste(t); }).catch(function () {}); return true; } return false;
      case 'prevCommand': this.jumpCommand(-1); return true;
      case 'nextCommand': this.jumpCommand(1); return true;
      case 'pageUp': this.scrollBy(-this.term.rows + 1); return true;
      case 'pageDown': this.scrollBy(this.term.rows - 1); return true;
      case 'top': this.scrollTo(this.topAbs()); return true;
      case 'bottom': this.scrollTo(this.bottomAbs()); return true;
      case 'copyMode': if (this.startCopyMode) this.startCopyMode(); return true;
      case 'quickSelect': if (this.startHints) this.startHints(); return true;
      case 'a11y': this.openA11y(); return true;
      case 'zoomIn': this.zoom(1); return true;
      case 'zoomOut': this.zoom(-1); return true;
      case 'zoomReset': this.zoom(0); return true;
      case 'clear': this.clearScreen(); return true;
      case 'split': this.split(); return true;
      case 'selectAll': if (this.selectAll) this.selectAll(); return true;
    }
    return false;
  };
  View.prototype.wantsKey = function (e) {
    /* the terminal keeps the shell's keys (Ctrl+W, Ctrl+K, Ctrl+T ...) and its own shortcuts, and gives the host back
       its navigation keys (CONTRACT.md section 9) */
    var k = e.key, ctrl = e.ctrlKey, alt = e.altKey, sh = e.shiftKey;
    if (T.keys.match(e)) return true;
    var digit = /^Digit[1-9]$/.test(e.code || '') || /^[1-9]$/.test(k);
    var arrow = /^Arrow(Up|Down|Left|Right)$/.test(k);
    var backtick = e.code === 'Backquote' || k === '`' || k === '~';
    if (alt && !ctrl && (digit || arrow)) return false;                         /* Alt(+Shift)+1..9, Alt(+Shift)+arrows */
    if (alt && !ctrl && (k === 't' || k === 'T' || k === 'w' || k === 'W' || backtick)) return false; /* browser stand-ins */
    if ((ctrl || alt) && (k === 'PageUp' || k === 'PageDown')) return false;     /* Ctrl(+Shift)+PgUp/PgDn; Alt+PgUp/PgDn in a browser */
    /* Ctrl(+Shift)+\\ split; AltGr (Windows reports it as Ctrl+Alt) types \\ and | on German layouts, so it stays here */
    var altGr = (e.getModifierState && e.getModifierState('AltGraph')) || (alt && ctrl);
    if (ctrl && !altGr && (k === '\\' || k === '|' || e.code === 'Backslash')) return false;
    if (sh && k === 'Escape') return false;                                      /* maximize / restore */
    if (ctrl && sh && (k === ' ' || e.code === 'Space' || backtick)) return false; /* "+" menu, new terminal */
    if (ctrl && k === 'Tab') return false;
    if (ctrl && !e.metaKey) return true;                                         /* every other Ctrl+key is the shell's */
    return false;
  };
  View.prototype.zoom = function (d) {
    var font = this.appearance.font;
    var base0 = this._baseSize || (this._baseSize = font.size);
    var size = d === 0 ? base0 : T.util.clamp(font.size + d, 8, 32);
    if (T.Appearance && T.Appearance.setTabFont) T.Appearance.setTabFont(this, { size: size });
    else { font.size = size; this.applyAppearance(this.appearance); }
    this.announce('Font size ' + size);
  };
  View.prototype.clearScreen = function () {
    var term = this.term;
    term.write('\x1b[H\x1b[2J\x1b[3J');
    if (this.session.shell && this.session.shell.ed) this.session.shell.ed.redrawPrompt(), this.session.shell.ed.refresh();
    this.scrollTo(this.bottomAbs());
  };

  /* ---- mouse ---- */
  View.prototype._bindMouse = function () {
    var self = this, scr = this.screen;
    scr.addEventListener('wheel', function (e) {
      e.preventDefault();
      if (!e.deltaY) return; /* a sideways swipe is not a vertical scroll */
      /* trackpads send many small pixel deltas: the remainder carries over between events, so a swipe moves as many
         lines as the fingers travelled instead of a line per event */
      var term = self.term, cellH = self.metrics ? self.metrics.cellH : 17;
      var px = e.deltaMode === 1 ? e.deltaY * cellH : e.deltaMode === 2 ? e.deltaY * cellH * term.rows : e.deltaY;
      if (self._wheelAcc && (self._wheelAcc < 0) !== (px < 0)) self._wheelAcc = 0; /* a change of direction starts over */
      self._wheelAcc = (self._wheelAcc || 0) + px;
      var lines = Math.trunc(self._wheelAcc / cellH);
      if (!lines) return;
      self._wheelAcc -= lines * cellH;
      if (term.modes.mouse && !e.shiftKey) {
        var cell = self.cellFromPoint(e.clientX, e.clientY); if (!cell) return;
        var seq = T.Input.encodeMouse('wheel', lines < 0 ? 64 : 65, T.Input.modBits(e), cell.col, cell.row, cell.px, cell.py, term);
        if (seq) for (var i = 0; i < Math.min(Math.abs(lines), 5); i++) self.session.input(seq, 'user');
        return;
      }
      if (term.buf.isAlt) {
        /* alternate scroll: arrows for full-screen programs without mouse reporting */
        var key = (term.modes.appCursor ? '\x1bO' : '\x1b[') + (lines < 0 ? 'A' : 'B');
        for (var j = 0; j < Math.min(Math.abs(lines), 5); j++) self.session.input(key, 'user');
        return;
      }
      self.wheelScroll(lines);
    }, { passive: false });
    if (T.Select && T.Select.bind) T.Select.bind(this);
    else scr.addEventListener('mousedown', function () { self.focus(); });
  };

  /* ---- notices: inline rows above the screen, never modals ---- */
  View.prototype.notice = function (n) {
    var self = this;
    /* a notice that replaces one with the same id takes its place and only its words change; a new one arrives */
    var old = this._notice(n.id);
    var row = el('div', 'pmt-notice pmt-calm pmt-notice-' + (n.tone || 'info'));
    row.setAttribute('data-pmt-notice', n.id);
    row.setAttribute('role', n.tone === 'warn' ? 'alert' : 'status');
    var text = el('span', 'pmt-notice-text'); text.textContent = n.text; row.appendChild(text);
    var acts = el('span', 'pmt-notice-actions');
    (n.actions || []).forEach(function (a) {
      var b = el('button', 'pmt-textbtn' + (a.primary ? ' pmt-textbtn-primary' : '')); b.type = 'button'; b.textContent = a.label;
      b.addEventListener('click', function () { if (!a.keep) self.dismissNotice(n.id); a.run && a.run(); });
      acts.appendChild(b);
    });
    row.appendChild(acts);
    text.classList.add('pmt-calm');
    if (old) { this.noticeEl.replaceChild(row, old); Motion.play(row, 'pmt-swap'); }
    else { this.noticeEl.appendChild(row); Motion.play(row); }
    this.layoutSoon();
    /* a notice takes the focus only when the caller says a user action caused it (a paste, closing the tab): program
       output and agents never pull the keyboard away from what the user is typing, here or elsewhere (D8) */
    var first = acts.querySelector('button'); if (first && n.focus === true) first.focus({ preventScroll: true });
    return row;
  };
  /* the notice with this id that is showing (not one on its way out) */
  View.prototype._notice = function (id) {
    var list = this.noticeEl.querySelectorAll('[data-pmt-notice]');
    for (var i = 0; i < list.length; i++) if (list[i].getAttribute('data-pmt-notice') === id && !list[i].classList.contains('pmt-out')) return list[i];
    return null;
  };
  /* the notice plays its exit, then gives its room back to the screen */
  View.prototype.dismissNotice = function (id) {
    var old = this._notice(id), self = this;
    if (!old) return;
    old.setAttribute('aria-hidden', 'true');
    old.inert = true;
    Motion.leave(old, function () { old.remove(); self.layout(); });
  };
  View.prototype.layoutSoon = function () { var self = this; requestAnimationFrame(function () { self.layout(); }); };

  View.prototype._ended = function (code) {
    var self = this;
    this.root.classList.add('pmt-ended');
    this._updateLabel();
    this.notice({ id: 'ended', tone: 'info', focus: false, text: 'Session ended' + (code ? ' with exit code ' + code : ''),
      actions: [{ label: 'Restart', primary: true, run: function () { self.restart(); } }, { label: 'Close tab', run: function () { if (self.api && self.api.close) self.api.close(); } }] });
    this.endedRestart = function () { self.restart(); };
    this.announce('Session ended');
  };
  View.prototype.restart = function () { this.emit('restart'); };

  View.prototype.announce = function (text) {
    if (this.api && this.api.announce) this.api.announce(text);
    else { this.live.textContent = ''; var l = this.live; setTimeout(function () { l.textContent = text; }, 30); }
  };
  View.prototype.copyText = function (t) {
    if (!t) return;
    var self = this, refused = function () { self.announce('Nothing was copied: this window may not use your clipboard.'); };
    try { navigator.clipboard.writeText(t).then(function () { self.announce('Copied'); }, refused); } catch (_) { refused(); }
  };
  View.prototype.menu = function (items, anchor, o) {
    if (this.api && this.api.menu) return this.api.menu(items, anchor, o);
    console.warn('[pmt] no host menu');
  };
  View.prototype.split = function () {
    var spec = { kind: 'terminal', profile: this.session.profile.id, cwd: this.session.shell ? this.session.shell.cwd : this.session.cwd };
    if (this.api && this.api.split) this.api.split('auto', spec);
  };
  View.prototype.toggleMaximize = function () {
    if (this.api && this.api.toggleMaximize) this.api.toggleMaximize();
    if (this.hrow) {
      var max = this.api.isMaximized && this.api.isMaximized();
      this.hrow.setAction('max', { label: max ? 'Restore' : 'Maximize', icon: max ? 'restore' : 'maximize' });
    }
  };

  /* ---- bell, progress, notifications (D13, D16) ---- */
  View.prototype.bell = function () {
    var now = T.util.now();
    if (this._lastBell && now - this._lastBell < 1000) return; /* at most one visual bell a second (WCAG 2.3.1) */
    this._lastBell = now;
    var r = this.root;
    /* Bell Off draws nothing in any look (Q15 #8: NieR's bracket snap and Reduced Motion's marker ran with it off);
       an unfocused terminal still asks for attention */
    if (r.getAttribute('data-pmt-bell') !== 'off') {
      r.classList.remove('pmt-bell'); void r.offsetWidth; r.classList.add('pmt-bell');
      setTimeout(function () { r.classList.remove('pmt-bell'); }, 420);
    }
    if (!this.focused && this.api && this.api.update) this.api.update({ attention: true });
  };
  View.prototype.setProgress = function (p) {
    var e = this.progressEl;
    e.hidden = !p.state;
    e.setAttribute('data-pmt-state', ['none', 'value', 'error', 'indeterminate', 'paused'][p.state] || 'none');
    e.style.setProperty('--pmt-progress', (p.state === 3 ? 100 : p.value) + '%');
    e.setAttribute('role', 'progressbar');
    e.setAttribute('aria-valuenow', String(p.value));
    e.setAttribute('aria-label', 'Progress');
  };
  View.prototype.notify = function (n) {
    this.announce((n.title ? n.title + ': ' : '') + n.body);
    if (!this.focused && this.api && this.api.update) this.api.update({ attention: true });
  };

  /* ---- accessible buffer view (D13): the scrollback as plain text with commands as headings ---- */
  View.prototype.openA11y = function () {
    var self = this;
    if (this.a11y) { this.a11y.remove(); this.a11y = null; this.focus(); return; }
    var pane = el('div', 'pmt-a11y');
    pane.setAttribute('role', 'document');
    pane.setAttribute('aria-label', 'Terminal buffer, plain text');
    pane.tabIndex = -1;
    var head = el('div', 'pmt-a11y-head');
    head.innerHTML = '<span>Plain-text buffer</span>';
    var close = el('button', 'pmt-textbtn'); close.type = 'button'; close.textContent = 'Back to terminal';
    close.addEventListener('click', function () { self.openA11y(); });
    head.appendChild(close);
    var bodyEl = el('div', 'pmt-a11y-body');
    var buf = this.term.primary, html = [], cmds = this.term.commands, ci = 0;
    var images = this.term.images;
    for (var i = 0; i < buf.lines.length; i++) {
      var line = buf.lines[i];
      if (line.mark && line.mark.kind === 'prompt' && line.mark.cmd && !line.mark.cmd.empty) {
        var c = line.mark.cmd;
        html.push('<h3 tabindex="-1">' + T.util.esc(c.cmdline || line.text()) + ' <span>' + (c.state === 'running' ? 'running' : c.exit === 0 ? 'exit 0' : c.indeterminate ? 'ended with the earlier session' : c.exit === null ? '' : 'exit ' + c.exit + ', failed') + '</span></h3>');
        continue;
      }
      var t = line.text();
      var imgs = images && images.describeLine ? images.describeLine(line) : null;
      if (imgs) t += (t ? ' ' : '') + imgs;
      html.push('<div class="pmt-a11y-line">' + (t ? T.util.esc(t) : '&nbsp;') + '</div>');
    }
    void cmds; void ci;
    bodyEl.innerHTML = html.join('');
    pane.appendChild(head); pane.appendChild(bodyEl);
    pane.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.preventDefault(); self.openA11y(); }
      if ((e.ctrlKey || e.metaKey) && (e.key === 'ArrowUp' || e.key === 'ArrowDown')) {
        e.preventDefault();
        var hs = [].slice.call(bodyEl.querySelectorAll('h3')), cur = document.activeElement, idx = hs.indexOf(cur);
        var next = hs[e.key === 'ArrowUp' ? (idx < 0 ? hs.length - 1 : idx - 1) : idx + 1];
        if (next) next.focus();
      }
    });
    this.root.appendChild(pane);
    this.a11y = pane;
    bodyEl.scrollTop = bodyEl.scrollHeight;
    pane.focus();
    this.announce('Plain-text buffer. Ctrl+Up and Ctrl+Down move between commands. Escape returns to the terminal.');
  };

  /* ---- lifecycle from the host ---- */
  View.prototype.onResize = function () {
    this.layout();
    this._groundSoon();
    /* the host may have maximized or restored the panel itself (its menu, a key): keep the action's label true */
    if (this.hrow && this.api && this.api.isMaximized) {
      var max = !!this.api.isMaximized();
      if (max !== this._max) { this._max = max; this.hrow.setAction('max', { label: max ? 'Restore' : 'Maximize', icon: max ? 'restore' : 'maximize' }); }
    }
  };
  /* A terminal is visible while the host shows its tab and its root is on screen; a page the host does not know about
     (Settings over Home) hides it as well (B6, 2026-10-16: rows drawn behind Settings cost about 72 ms on the frame its
     editor Customize opens). Hidden, nothing is drawn and nothing moves: the renderer, the effects, the bezel and image
     animation (SPEC section 7) all wait. The terminal itself (its grid, scrollback and programs) keeps going, and one full
     repaint follows when it shows again. show: the host showed its tab, which lays out and repaints even if it showed */
  View.prototype._visibility = function (show) {
    var on = !!(this.hostVisible && this.onScreen), was = this.visible;
    this.visible = on;
    this._timers();
    if (on !== was) { if (this.term.images) this.term.images.pause(!on); if (this.fx) this.fx.visible(on); }
    if (on && (on !== was || show)) { if (this._lookStale) this._applyLook(); this.layout(); this._groundSoon(); this.schedule(true); }
  };
  /* the cursor's blink and the header's 1 s clock run only while they have something to do: the blink while the
     terminal is visible (it did nothing otherwise), the clock while it is visible or a command runs, so a command's
     elapsed time is still current when a hidden terminal comes back. Every terminal kept both going behind other tabs
     and pages: about 5.5 blink and 3 clock callbacks a second at rest on Home and Settings (lane A, 2026-11-10) */
  View.prototype._timers = function () {
    var self = this, blink = this.visible && !this._gone, clock = !this._gone && (this.visible || !!this._running());
    if (blink && !this.blinkTimer) this.blinkTimer = setInterval(function () { self._blinkTick(); }, 530);
    else if (!blink && this.blinkTimer) { clearInterval(this.blinkTimer); this.blinkTimer = 0; }
    if (clock && !this.clockTimer) this.clockTimer = setInterval(function () { self._updateHeader(); }, 1000);
    else if (!clock && this.clockTimer) { clearInterval(this.clockTimer); this.clockTimer = 0; }
  };
  View.prototype.onShow = function () { this.hostVisible = true; this._visibility(true); };
  View.prototype.onHide = function () { this.hostVisible = false; this._visibility(); if (this.pop && this.closeAppearance) this.closeAppearance(true); };
  /* the host's look changed (theme, mode, NieR Mode, Reduced Motion). B5 (pm7-liquid-glass, P1000): applied at once
     inside the look's own switch, the terminal was the first to read the restyled page, about 930 ms of forced style and
     layout there. A terminal that is not visible keeps the change for when it shows again and measures nothing
     meanwhile. One that is visible applies it in the coming frame after that frame's style and layout (the shell's
     PM_AFTER_LAYOUT), where reading the page costs nothing and the new colours still reach the frame's paint. Without
     the shell's helper it applies at once, as before. A kept change is applied as the terminal shows, before the
     layout that showing does anyway, so it never shows a frame of the old look. Its parked Customize screen still
     hears the change at once (_czLook is then only its catch-up's quiet timer), or a catch-up already waiting for idle
     would measure in the switch's gaps */
  View.prototype._lookSigNow = function () {
    var h = document.documentElement;
    /* the resolved Reduced Motion flag too: the system setting can change with no attribute changing */
    var lk = this.api && this.api.look ? Object.assign(T.look(), this.api.look()) : T.look();
    return [h.getAttribute('data-theme'), h.getAttribute('data-o55-nier'), h.getAttribute('data-o55-nier-parts'), h.getAttribute('data-motion'), lk.reduced ? 'r' : ''].join('|');
  };
  View.prototype.onLook = function () {
    if (!this.visible) { this._lookStale = true; if (this._czLook) this._czLook(); return; }
    var self = this;
    if (typeof window.PM_AFTER_LAYOUT === 'function' && typeof window.PM_AFTER_LAYOUT.write === 'function') {
      var write = this._lookWrite || (this._lookWrite = function () {
        var p = self._pendingLook;
        self._pendingLook = null;
        if (!p || self._gone) return;
        if (!self.visible) { self._lookStale = true; return; }
        if (self._lookSigNow() !== p.sig) { self._applyLook(); return; }
        if (p.sig === self._lookSig) { self._lookStale = false; return; }
        self._lookStale = false;
        self._lookSig = p.sig;
        var cleanPass = (!window.PM_AFTER_LAYOUT || typeof window.PM_AFTER_LAYOUT.layoutWriteCount !== 'function' || window.PM_AFTER_LAYOUT.layoutWriteCount() === 0);
        var freshGeo = (self._geoGen || 0) === p.geoGen && cleanPass;
        self.applyAppearance(p.ap, freshGeo ? { _fromLookWrite: true, preW: p.preW, preH: p.preH, bodyRect: p.bodyRect } : { _fromLookWrite: true });
        if (self._czLook) self._czLook();
      });
      var read = this._lookRead || (this._lookRead = function () {
        if (self._gone) return;
        if (!self.visible) { self._lookStale = true; return; }
        var sig = self._lookSigNow();
        if (sig === self._lookSig) { self._lookStale = false; return; }
        var ap = T.Appearance ? T.Appearance.resolve(self) : self._fallbackAppearance();
        var preW = self.screen ? self.screen.clientWidth : 0;
        var preH = self.screen ? self.screen.clientHeight : 0;
        var bodyRect = ap && ap.background && (ap.background.paint || ap.background.motion) && self.bodyEl ? self.bodyEl.getBoundingClientRect() : null;
        self._pendingLook = { sig: sig, ap: ap, preW: preW, preH: preH, bodyRect: bodyRect, geoGen: self._geoGen || 0 };
        window.PM_AFTER_LAYOUT.write(write, { noLayout: true });
      });
      window.PM_AFTER_LAYOUT(read);
      return;
    }
    var run = this._lookRun || (this._lookRun = function () { if (self.visible) self._applyLook(); else self._lookStale = true; });
    if (typeof window.PM_AFTER_LAYOUT === 'function') {
      window.PM_AFTER_LAYOUT(run);
      return;
    }
    this._applyLook();
  };
  View.prototype._applyLook = function () {
    this._pendingLook = null;
    this._lookStale = false;
    var sig = this._lookSigNow();
    if (sig === this._lookSig) return;
    this._lookSig = sig;
    if (T.Appearance) this.applyAppearance(T.Appearance.resolve(this));
    else this.applyAppearance(this._fallbackAppearance());
    if (this._czLook) this._czLook();
  };
  View.prototype.setDimmed = function (on) { if (this.dimmed === on) return; this.dimmed = on; this.root.classList.toggle('pmt-inactive', on); this.schedule(true); };
  View.prototype.dispose = function () {
    /* out of the appearance registry, so a closed or restarted terminal is neither kept alive nor configured again;
       an open popover goes with its document listener, without taking the focus */
    this._pendingLook = null;
    this.hostVisible = false; this.visible = false; this._gone = true;
    if (this.closeAppearance) this.closeAppearance(true);
    if (T.Appearance && T.Appearance.forget) T.Appearance.forget(this);
    this.disposers.forEach(function (d) { try { d(); } catch (e) {} });
    clearInterval(this.blinkTimer); clearInterval(this.clockTimer); clearTimeout(this._groundTimer);
    if (this._dprOff) this._dprOff();
    if (this.raf) cancelAnimationFrame(this.raf);
    if (this.fx) { this.fx.dispose(); this.fx = null; }
    /* its case steps still queued on the page's idle-warm queue go too, so nothing holds the view (landing review IW-2) */
    if (T.Bezel && T.Bezel.unwarm) T.Bezel.unwarm(this);
    if (this.bezel) this.bezel.dispose();
    this.root.remove();
  };
})();
