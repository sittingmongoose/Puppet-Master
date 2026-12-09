
(function () {
  'use strict';
  /* ==========================================================
     PMConcept6 — Dashboard page runtime
     - 4 default widgets rendered live from PM_DEMO state
     - CTA cards (hitl_approval on run.gate, usage warning ambient)
     - Add Widget catalog (8 entries, all insert + render)
     - drag-to-reorder + edge-resize + grid snap (in-memory)
     - Tastebook editor content (static fallback in markup,
       richer bodies rendered here / from PM_DEMO_TEXT.files)
     ========================================================== */

  var D = {
    gateId: null,
    gateOpen: false,
    paused: false,
    complete: false,
    pct: 62,
    nodesDone: 23,
    cooldown: 41 * 60 + 12,
    usagePct: 78,
    metricIdx: 0,
    added: {},                 // catalog kind -> true
    layoutKey: 'widget_layout:v1:dashboard' // in-memory only; reload = pristine
  };

  function root() { return document.getElementById('panel-dashboard'); }
  function $(sel, scope) { return (scope || root() || document).querySelector(sel); }
  function $$(sel, scope) {
    var r = scope || root();
    return r ? Array.prototype.slice.call(r.querySelectorAll(sel)) : [];
  }
  function say(msg) { try { if (window.toast) window.toast(msg); } catch (e) {} }
  function reg(id, fn) {
    try {
      if (window.PM_DEMO && window.PM_DEMO.actions && window.PM_DEMO.actions.register) {
        window.PM_DEMO.actions.register(id, function (ctx) {
          try { fn(ctx); } catch (e) { try { console.error('[pm6-dash]', id, e); } catch (x) {} }
        });
      }
    } catch (e) {}
  }
  function on(topic, fn) {
    try {
      if (window.PM_DEMO && window.PM_DEMO.on) {
        window.PM_DEMO.on(topic, function (p, t) {
          try { fn(p, t); } catch (e) { try { console.error('[pm6-dash]', topic, e); } catch (x) {} }
        });
      }
    } catch (e) {}
  }
  function injectIcons(scope) {
    if (!window.PM_ICONS) return;
    $$('.pm6-ico[data-pm6-icon]', scope || root()).forEach(function (el) {
      var k = el.getAttribute('data-pm6-icon');
      if (window.PM_ICONS[k] && !el.firstElementChild) el.innerHTML = window.PM_ICONS[k];
    });
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  /* ==========================================================
     Tastebook editor files (pre-highlighted; PM_DEMO_TEXT wins)
     ========================================================== */
  function K(s) { return '<span style="color:var(--accent-magenta);">' + s + '</span>'; }   // keyword
  function C(s) { return '<span style="color:var(--text-muted);">' + s + '</span>'; }        // comment
  function S(s) { return '<span style="color:var(--accent-lime);">' + s + '</span>'; }       // string
  function F(s) { return '<span style="color:var(--accent-blue);">' + s + '</span>'; }       // fn/type

  var FILES = {
    'src/main.rs': { diffs: { 8: 'added', 9: 'added', 10: 'added' }, lines: [
      K('use') + ' axum::{' + F('Router') + ', routing::{get, post}};',
      K('use') + ' sqlx::postgres::' + F('PgPoolOptions') + ';',
      K('use') + ' tower_http::cors::' + F('CorsLayer') + ';',
      K('mod') + ' models; ' + K('mod') + ' routes;',
      '',
      C('/// Tastebook API — recipes, ratings, import-from-URL.'),
      '#[tokio::main]',
      K('async fn') + ' ' + F('main') + '() -&gt; anyhow::' + F('Result') + '&lt;()&gt; {',
      '    ' + K('let') + ' pool = ' + F('PgPoolOptions') + '::new()',
      '        .max_connections(8)',
      '        .connect(&amp;std::env::var(' + S('"DATABASE_URL"') + ')?).await?;',
      '    ' + K('let') + ' app = ' + F('Router') + '::new()',
      '        .route(' + S('"/api/recipes"') + ', get(routes::recipes::list))',
      '        .route(' + S('"/api/recipes"') + ', post(routes::recipes::create))',
      '        .route(' + S('"/api/import"') + ', post(routes::import::from_url))',
      '        .layer(' + F('CorsLayer') + '::permissive())',
      '        .with_state(pool);',
      '    ' + K('let') + ' listener = tokio::net::' + F('TcpListener') + '::bind(' + S('"0.0.0.0:8080"') + ').await?;',
      '    axum::serve(listener, app).await?;',
      '    ' + F('Ok') + '(())',
      '}'
    ] },
    'src/routes/recipes.rs': { diffs: { 6: 'modified', 12: 'added', 13: 'added', 14: 'added' }, lines: [
      K('use') + ' axum::{extract::{' + F('State') + ', ' + F('Path') + '}, ' + F('Json') + '};',
      K('use') + ' crate::models::recipe::{' + F('Recipe') + ', ' + F('NewRecipe') + '};',
      '',
      C('/// GET /api/recipes — newest first, rating attached.'),
      K('pub async fn') + ' ' + F('list') + '(' + F('State') + '(pool): ' + F('State') + '&lt;' + F('PgPool') + '&gt;)',
      '    -&gt; ' + F('Json') + '&lt;' + F('Vec') + '&lt;' + F('Recipe') + '&gt;&gt; {',
      '    ' + K('let') + ' rows = sqlx::query_as!(' + F('Recipe') + ', ' + S('"SELECT * FROM recipes ORDER BY created_at DESC LIMIT 50"') + ')',
      '        .fetch_all(&amp;pool).await.unwrap_or_default();',
      '    ' + F('Json') + '(rows)',
      '}',
      '',
      C('/// POST /api/recipes — validates ingredients, computes cook time.'),
      K('pub async fn') + ' ' + F('create') + '(' + F('State') + '(pool): ' + F('State') + '&lt;' + F('PgPool') + '&gt;,',
      '    ' + F('Json') + '(input): ' + F('Json') + '&lt;' + F('NewRecipe') + '&gt;) -&gt; ' + F('Json') + '&lt;' + F('Recipe') + '&gt; {',
      '    input.validate().expect(' + S('"ingredient list must not be empty"') + ');',
      '    ' + K('let') + ' rec = ' + F('Recipe') + '::insert(&amp;pool, input).await.unwrap();',
      '    ' + F('Json') + '(rec)',
      '}'
    ] },
    'src/models/recipe.rs': { diffs: { 9: 'added', 10: 'added' }, lines: [
      K('use') + ' serde::{' + F('Serialize') + ', ' + F('Deserialize') + '};',
      K('use') + ' sqlx::' + F('FromRow') + ';',
      '',
      '#[derive(' + F('Serialize') + ', ' + F('Deserialize') + ', ' + F('FromRow') + ')]',
      K('pub struct') + ' ' + F('Recipe') + ' {',
      '    ' + K('pub') + ' id: ' + F('i64') + ',',
      '    ' + K('pub') + ' title: ' + F('String') + ',',
      '    ' + K('pub') + ' minutes: ' + F('i32') + ',',
      '    ' + K('pub') + ' rating: ' + F('f32') + ',',
      '    ' + K('pub') + ' source_url: ' + F('Option') + '&lt;' + F('String') + '&gt;,',
      '    ' + K('pub') + ' created_at: chrono::' + F('DateTime') + '&lt;chrono::' + F('Utc') + '&gt;,',
      '}',
      '',
      '#[derive(' + F('Deserialize') + ')]',
      K('pub struct') + ' ' + F('NewRecipe') + ' {',
      '    ' + K('pub') + ' title: ' + F('String') + ',',
      '    ' + K('pub') + ' ingredients: ' + F('Vec') + '&lt;' + F('String') + '&gt;,',
      '}'
    ] },
    'web/src/routes/+page.svelte': { diffs: { 2: 'modified' }, lines: [
      '&lt;' + K('script') + '&gt;',
      '  ' + K('import') + ' ' + F('RecipeCard') + ' ' + K('from') + ' ' + S("'$lib/RecipeCard.svelte'") + ';',
      '  ' + K('export let') + ' data; ' + C('// recipes from +page.server.js'),
      '&lt;/' + K('script') + '&gt;',
      '',
      '&lt;' + F('h1') + '&gt;Share recipes you actually cook&lt;/' + F('h1') + '&gt;',
      '&lt;' + F('div') + ' class=' + S('"grid"') + '&gt;',
      '  {#each data.recipes ' + K('as') + ' r}',
      '    &lt;' + F('RecipeCard') + ' recipe={r} /&gt;',
      '  {/each}',
      '&lt;/' + F('div') + '&gt;'
    ] },
    'Cargo.toml': { diffs: {}, lines: [
      '[package]',
      'name = ' + S('"tastebook"'),
      'version = ' + S('"0.4.2"'),
      'edition = ' + S('"2021"'),
      '',
      '[dependencies]',
      'axum = ' + S('"0.7"'),
      'tokio = { version = ' + S('"1"') + ', features = [' + S('"full"') + '] }',
      'sqlx = { version = ' + S('"0.7"') + ', features = [' + S('"postgres"') + ', ' + S('"chrono"') + '] }',
      'serde = { version = ' + S('"1"') + ', features = [' + S('"derive"') + '] }',
      'anyhow = ' + S('"1"'),
      'tower-http = { version = ' + S('"0.5"') + ', features = [' + S('"cors"') + '] }'
    ] },
    'docker-compose.yml': { diffs: {}, lines: [
      'services:',
      '  api:',
      '    build: .',
      '    ports: [' + S('"8080:8080"') + ']',
      '    depends_on: [postgres, redis]',
      '  web:',
      '    build: ./web',
      '    ports: [' + S('"5173:5173"') + ']',
      '  postgres:',
      '    image: ' + S('postgres:16'),
      '    ports: [' + S('"5432:5432"') + ']',
      '  redis:',
      '    image: ' + S('redis:7'),
      '    ports: [' + S('"6379:6379"') + ']'
    ] },
    'Dockerfile': { diffs: {}, lines: [
      K('FROM') + ' rust:1.79 ' + K('AS') + ' build',
      K('WORKDIR') + ' /app',
      K('COPY') + ' . .',
      K('RUN') + ' cargo build --release',
      '',
      K('FROM') + ' debian:bookworm-slim',
      K('COPY') + ' --from=build /app/target/release/tastebook /usr/local/bin/',
      K('EXPOSE') + ' 8080',
      K('CMD') + ' [' + S('"tastebook"') + ']'
    ] },
    'README.md': { diffs: {}, lines: [
      '# Tastebook',
      '',
      'Share recipes you actually cook. SvelteKit + Rust/Axum + Postgres.',
      '',
      '## Dev',
      '- `docker compose up` then `cargo run`',
      '- web on :5173, API on :8080'
    ] }
  };
  var BASENAMES = {};
  Object.keys(FILES).forEach(function (p) {
    var b = p.split('/').pop();
    if (!BASENAMES[b]) BASENAMES[b] = p;
  });
  function resolveFile(name) {
    if (!name) return null;
    if (FILES[name]) return name;
    var tf = null;
    try { tf = window.PM_DEMO_TEXT && window.PM_DEMO_TEXT.files; } catch (e) {}
    if (tf && tf[name]) return name;
    var b = String(name).split('/').pop();
    if (BASENAMES[b]) return BASENAMES[b];
    if (tf) {
      var keys = Object.keys(tf);
      for (var i = 0; i < keys.length; i++) {
        if (keys[i].split('/').pop() === b) return keys[i];
      }
    }
    return null;
  }
  function fileBody(path) {
    try {
      var t = window.PM_DEMO_TEXT && window.PM_DEMO_TEXT.files && window.PM_DEMO_TEXT.files[path];
      if (t) {
        if (typeof t === 'string') return { lines: t.split('\n'), diffs: {} };
        if (t.lines) return t;
      }
    } catch (e) {}
    return FILES[path];
  }

  function updateMinimapVp(minimap, code) {
    if (!minimap || !code || document.documentElement.hasAttribute('data-o55-solid')) return;
    var vp = minimap.querySelector('.minimap-viewport');
    if (!vp) return;
    var mmH = minimap.offsetHeight || 200;
    var sh = code.scrollHeight || 1;
    vp.style.height = Math.max((code.clientHeight / sh) * mmH, 20) + 'px';
    vp.style.top = ((code.scrollTop / sh) * mmH) + 'px';
  }

  function setupDiffFlash(code) {
    if (!('IntersectionObserver' in window)) return;
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting && !entry.target._pm6Flashed) {
          entry.target._pm6Flashed = true;
          entry.target.classList.add('diff-scroll-flash');
          setTimeout(function () { entry.target.classList.remove('diff-scroll-flash'); }, 400);
        }
      });
    }, { root: code, threshold: 0.5 });
    var marked = code.querySelectorAll('.code-line.diff-added, .code-line.diff-modified, .code-line.diff-conflict');
    Array.prototype.forEach.call(marked, function (el) { obs.observe(el); });
  }

  function pm6RenderFile(name, prefix) {
    var path = resolveFile(name);
    var fd = path && fileBody(path);
    if (!fd) return false;
    var gutter = document.getElementById(prefix + 'Gutter');
    var code = document.getElementById(prefix + 'Code');
    var minimap = document.getElementById(prefix + 'Minimap');
    if (!gutter || !code) return false;
    /* rendering a real file: drop the context-host detail-view class so the
       pane reverts to its normal code/editor treatment (minimap-only
       scrollbar / no native bar, monospace, overflow), and restore the
       code-editor chrome the context view hid (line gutter + minimap). */
    code.classList.remove('pm6-ctx-host');
    gutter.style.display = '';
    if (minimap) minimap.style.display = '';
    var pre = { added: '+', deleted: '-', modified: '~', conflict: '!' };
    var g = '', c = '';
    fd.lines.forEach(function (line, i) {
      var dt = (fd.diffs && fd.diffs[i]) || '';
      g += '<div class="gutter-line"><span class="gutter-line-num' + (dt ? ' diff-' + dt : '') + '">' + (i + 1) + '</span></div>';
      var px = pre[dt] ? '<span class="diff-prefix ' + dt + '">' + pre[dt] + '</span>' : '<span class="diff-prefix">&nbsp;</span>';
      c += '<span class="code-line' + (dt ? ' diff-' + dt : '') + ' revealing" style="animation-delay:' + (i * 8) + 'ms">' + px + (line || '&nbsp;') + '</span>';
    });
    gutter.innerHTML = g;
    code.innerHTML = '<div class="cursor-line-highlight"></div>' + c;
    /* cursor line highlight follows the pointer exactly. A single rAF
       coalesces the mousemove stream so the overlay never lags the cursor
       and never produces a second highlight (the CSS :hover background is
       neutralized in pm6-css-global, leaving this overlay as the sole cue). */
    var hl = code.querySelector('.cursor-line-highlight');
    var edPendingY = null, edRaf = 0;
    /* The overlay snaps to the line under the cursor. Anchor to the FIRST
       .code-line element's real offsetTop and the rendered line-box height
       (offsetHeight), not to padding/computed line-height. The old hardcoded
       /18 math assumed lines began at padding-top with an 18px grid; in
       reality lines begin ~31px lower and the grid is the rendered box
       height, so the highlight landed ~1-2 lines above the cursor. */
    function edLineMetrics() {
      var first = code.querySelector('.code-line');
      var origin = first ? first.offsetTop : (parseFloat(getComputedStyle(code).paddingTop) || 0);
      var lh = first ? first.offsetHeight : (parseFloat(getComputedStyle(code).lineHeight) || 18);
      return { origin: origin, lh: lh || 18 };
    }
    function edApplyHighlight() {
      edRaf = 0;
      if (!hl || edPendingY == null) return;
      var m = edLineMetrics();
      var row = Math.floor((edPendingY - m.origin) / m.lh);
      if (row < 0) { hl.style.display = 'none'; return; }
      hl.style.top = (m.origin + row * m.lh) + 'px';
      hl.style.display = 'block';
    }
    code.onmousemove = function (e) {
      if (!hl) return;
      var rect = code.getBoundingClientRect();
      edPendingY = e.clientY - rect.top + code.scrollTop;
      if (!edRaf) edRaf = requestAnimationFrame(edApplyHighlight);
    };
    code.onmouseleave = function () {
      if (edRaf) { cancelAnimationFrame(edRaf); edRaf = 0; }
      edPendingY = null;
      if (hl) hl.style.display = 'none';
    };
    /* gutter follows code scroll; minimap viewport tracks on rAF */
    code.onscroll = function () {
      gutter.scrollTop = code.scrollTop;
      if (minimap) {
        requestAnimationFrame(function () { updateMinimapVp(minimap, code); });
      }
    };
    if (minimap) {
      try {
        var canvas = minimap.querySelector('.minimap-canvas');
        if (canvas) {
          var w = minimap.offsetWidth || 28, h = minimap.offsetHeight || 200;
          canvas.width = w; canvas.height = h;
          var ctx = canvas.getContext('2d');
          ctx.clearRect(0, 0, w, h);
          var cs = getComputedStyle(document.documentElement);
          var n = fd.lines.length || 1, lh = Math.max(h / n - 0.5, 1);
          fd.lines.forEach(function (line, i) {
            var plain = String(line).replace(/<[^>]*>/g, '').replace(/&[a-z]+;/g, 'x');
            var dt = (fd.diffs && fd.diffs[i]) || '';
            ctx.fillStyle = (dt === 'added' ? cs.getPropertyValue('--accent-lime') :
                             dt === 'modified' ? cs.getPropertyValue('--accent-blue') :
                             dt === 'conflict' ? cs.getPropertyValue('--accent-orange') :
                             cs.getPropertyValue('--text-muted')).trim() || '#666';
            ctx.globalAlpha = dt ? 0.4 : 0.14;
            ctx.fillRect(1, (i / n) * h, Math.max(Math.min(plain.trim().length * 0.4, w - 6), 1), lh);
          });
          ctx.globalAlpha = 1;
          /* viewport thumb sized to the visible fraction (min 20px), tracks scroll */
          requestAnimationFrame(function () { updateMinimapVp(minimap, code); });
        }
      } catch (e) {}
      /* Minimap is the only scrollbar for code files: click/drag jumps scroll.
         Inverse of updateMinimapVp — center the viewport thumb on the pointer. */
      if (minimap._pm6MmCleanup) minimap._pm6MmCleanup();
      var mmDragging = false;
      function scrollCodeFromMinimapY(clientY) {
        var rect = minimap.getBoundingClientRect();
        var mmH = minimap.offsetHeight || 200;
        var sh = code.scrollHeight || 1;
        var maxScroll = Math.max(0, sh - code.clientHeight);
        var y = clientY - rect.top;
        var vpH = Math.max((code.clientHeight / sh) * mmH, 20);
        var top = y - vpH / 2;
        code.scrollTop = Math.max(0, Math.min(maxScroll, (top / mmH) * sh));
      }
      function onMmPointerDown(e) {
        mmDragging = true;
        try { minimap.setPointerCapture(e.pointerId); } catch (err) {}
        e.preventDefault();
        scrollCodeFromMinimapY(e.clientY);
      }
      function onMmPointerMove(e) {
        if (!mmDragging) return;
        e.preventDefault();
        scrollCodeFromMinimapY(e.clientY);
      }
      function onMmPointerUp(e) {
        mmDragging = false;
        try { minimap.releasePointerCapture(e.pointerId); } catch (err) {}
      }
      minimap.addEventListener('pointerdown', onMmPointerDown);
      minimap.addEventListener('pointermove', onMmPointerMove);
      minimap.addEventListener('pointerup', onMmPointerUp);
      minimap.addEventListener('pointercancel', onMmPointerUp);
      minimap._pm6MmCleanup = function () {
        minimap.removeEventListener('pointerdown', onMmPointerDown);
        minimap.removeEventListener('pointermove', onMmPointerMove);
        minimap.removeEventListener('pointerup', onMmPointerUp);
        minimap.removeEventListener('pointercancel', onMmPointerUp);
        delete minimap._pm6MmCleanup;
      };
    }
    setupDiffFlash(code);
    return true;
  }
  window.PM6_RENDER_FILE = pm6RenderFile;

  function activatePaneTab(paneId, fname, codeOnly) {
    var pane = document.getElementById(paneId);
    if (!pane) return;
    var sel = codeOnly ? '.editor-tabs .tab[data-tab-type="code"]' : '.editor-tabs .tab';
    pane.querySelectorAll(sel).forEach(function (t) { t.classList.remove('active'); });
    var target = pane.querySelector('.editor-tabs .tab[data-file="' + fname + '"]');
    if (target) target.classList.add('active');
  }

  function wrapEditorFns() {
    var orig1 = window.switchEditorPane1Tab;
    window.switchEditorPane1Tab = function (fn) {
      if (resolveFile(fn)) {
        activatePaneTab('editorPane1', fn, false);
        pm6RenderFile(fn, 'pane1');
        return;
      }
      if (typeof orig1 === 'function') orig1(fn);
    };
    var orig2 = window.switchEditorPane2CodeTab;
    window.switchEditorPane2CodeTab = function (fn) {
      if (resolveFile(fn)) {
        activatePaneTab('editorPane2', fn, true);
        var codeArea = document.getElementById('editorPane2CodeArea');
        var browserContent = document.getElementById('browserTabContent');
        if (codeArea) codeArea.style.display = '';
        if (browserContent) browserContent.style.display = 'none';
        pm6RenderFile(fn, 'pane2');
        return;
      }
      if (typeof orig2 === 'function') orig2(fn);
    };
    var origB = window.switchEditorPane2Tab;
    if (typeof origB === 'function') {
      window.switchEditorPane2Tab = function (tabType) {
        origB(tabType);
        var bar = document.getElementById('browserAddressBar');
        if (bar && bar.value) bar.value = bar.value.replace('localhost:3000', 'localhost:5173');
      };
    }
  }

  /* ==========================================================
     Editor tab lifecycle — the pane1 strip is owned by the demo
     model (S.files.openTabs / S.files.activeTab): seeded once
     from the static markup, then rendered exclusively from state.
     Tab clicks route through filesFacade.open (PM6_RENDER_FILE
     pipeline + wrapEditorFns wrappers stay intact); a no-op guard
     on the already-active tab prevents render loops.

     CONTEXT-TAB COMPATIBILITY CONTRACT (reserved for the chat
     workstream): S.files.openTabs entries may be pseudo-paths of
     the form "context:<threadId>". The renderer branches on that
     prefix and calls window.PM6_RENDER_CONTEXT(threadId, 'pane1')
     when defined (else it renders a fallback notice into pane1).
     Labels come from the optional S.files.tabLabels map keyed by
     the full (pseudo-)path; closeTab() and the overflow chip are
     path-agnostic, so context tabs close and collapse like file
     tabs. The #contextDetailPane strip itself stays owned by
     PM6_CONTEXT_TAB (29x-pm6-js-chat): its X still closes through
     that facade — we only recompute resizer/empty-state chrome.
     ========================================================== */
  var ED_X_SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>';
  var edLocalState = { openTabs: [], activeTab: null }; /* fallback when PM_DEMO is absent */
  var edDirty = {};      /* path -> true (dirty dot carried over from the seed markup) */
  var edHidden = [];     /* paths collapsed into the +N chip (derived on every fit) */
  var edMenuEl = null;
  var edFitQueued = false;
  var edSeeded = false;

  function edState() {
    try {
      if (window.PM_DEMO && window.PM_DEMO.state && window.PM_DEMO.state.files) return window.PM_DEMO.state.files;
    } catch (e) {}
    return edLocalState;
  }
  function edStrip() { return document.querySelector('#editorPane1 .editor-tabs'); }
  function edIsContext(path) { return String(path).indexOf('context:') === 0; }
  function edLabel(path) {
    var st = edState();
    if (st.tabLabels && st.tabLabels[path]) return st.tabLabels[path];
    if (edIsContext(path)) return 'Context: ' + String(path).slice(8);
    return String(path).split('/').pop();
  }

  /* static-markup seed, captured at script eval (part 14 precedes us) so a
     pre-boot engine render cannot wipe the strip before we read it */
  var edSeed = (function () {
    var out = { paths: [], active: null, dirty: {} };
    var strip = edStrip();
    if (!strip) return out;
    var tabs = strip.querySelectorAll('.tab[data-file]');
    for (var i = 0; i < tabs.length; i++) {
      var p = tabs[i].getAttribute('data-file');
      if (!p) continue;
      out.paths.push(p);
      if (tabs[i].classList.contains('active')) out.active = p;
      if (tabs[i].querySelector('.dot')) out.dirty[p] = true;
    }
    return out;
  })();
  function edEnsureSeed() {
    if (edSeeded) return;
    edSeeded = true;
    var st = edState();
    edDirty = edSeed.dirty;
    /* statics go in front (markup order); anything the engine opened before
       boot stays appended after them */
    for (var i = edSeed.paths.length - 1; i >= 0; i--) {
      if (st.openTabs.indexOf(edSeed.paths[i]) === -1) st.openTabs.unshift(edSeed.paths[i]);
    }
    if (!st.activeTab) st.activeTab = edSeed.active || st.openTabs[0] || null;
  }

  function renderEditorTabs() {
    var strip = edStrip();
    if (!strip) return;
    edEnsureSeed();
    edCloseOverflowMenu();
    var st = edState();
    var old = strip.querySelectorAll('.tab, .pm-ed-overflow');
    for (var i = 0; i < old.length; i++) strip.removeChild(old[i]);
    var actions = strip.querySelector('.pane-tabbar-actions');
    st.openTabs.forEach(function (path) {
      var tab = document.createElement('span');
      tab.className = 'tab' + (path === st.activeTab ? ' active' : '');
      tab.setAttribute('data-file', path);
      tab.title = path;
      tab.appendChild(document.createTextNode(edLabel(path)));
      if (edDirty[path]) {
        var dot = document.createElement('span');
        dot.className = 'dot';
        dot.textContent = '*';
        tab.appendChild(dot);
      }
      var x = document.createElement('button');
      x.type = 'button';
      x.className = 'tab-close-btn';
      x.title = 'Close tab';
      x.setAttribute('aria-label', 'Close ' + edLabel(path));
      x.innerHTML = ED_X_SVG;
      tab.appendChild(x);
      tab.onclick = function (e) {
        if (e && e.target && e.target.closest && e.target.closest('.tab-close-btn')) return;
        edOpen(path);
      };
      strip.insertBefore(tab, actions);
    });
    edFitOverflow();
  }
  window.PM6_RENDER_EDITOR_TABS = renderEditorTabs;

  function edOpen(path) {
    var st = edState();
    if (st.activeTab === path) return; /* no-op guard: double-render protection */
    if (edIsContext(path)) {
      if (st.openTabs.indexOf(path) === -1) st.openTabs.push(path);
      st.activeTab = path;
      renderEditorTabs();
      edRenderBody(path);
      return;
    }
    try {
      if (window.PM_DEMO && window.PM_DEMO.files && window.PM_DEMO.files.open) {
        window.PM_DEMO.files.open(path);
        return;
      }
    } catch (e) {}
    /* engine absent: local bookkeeping + direct render */
    if (st.openTabs.indexOf(path) === -1) st.openTabs.push(path);
    st.activeTab = path;
    renderEditorTabs();
    edRenderBody(path);
  }

  function edRenderBody(path) {
    if (edIsContext(path)) {
      var tid = String(path).slice(8);
      if (typeof window.PM6_RENDER_CONTEXT === 'function') {
        try { window.PM6_RENDER_CONTEXT(tid, 'pane1'); return; } catch (e) {}
      }
      var gutter = document.getElementById('pane1Gutter');
      var code = document.getElementById('pane1Code');
      if (gutter) gutter.innerHTML = '';
      if (code) {
        code.innerHTML = '<span class="code-line"><span style="color:var(--text-muted);">// Context details for thread &quot;' +
          esc(tid) + '&quot; render here once the shared context renderer lands (demo_scope).</span></span>';
      }
      return;
    }
    var ok = false;
    /* pm6RenderFile also clears pm6-ctx-host; the removal here covers the
       fallback path where the file isn't resolved and we defer to the engine. */
    var code1 = document.getElementById('pane1Code');
    if (code1) code1.classList.remove('pm6-ctx-host');
    try { ok = !!pm6RenderFile(path, 'pane1'); } catch (e2) {}
    if (!ok) {
      try {
        if (window.PM_DEMO && window.PM_DEMO.files && window.PM_DEMO.files.open) window.PM_DEMO.files.open(path);
      } catch (e3) {}
    }
  }

  function edClearPane1() {
    var gutter = document.getElementById('pane1Gutter');
    var code = document.getElementById('pane1Code');
    if (gutter) gutter.innerHTML = '';
    if (code) code.innerHTML = '';
  }

  /* ==========================================================
     CONTEXT-TAB renderer: opens "More details" from the chat as a
     tab in the editor pane (pane1) via the "context:<threadId>"
     pseudo-path, instead of the standalone #contextDetailPane.
     Fields mirror PM6_CONTEXT_TAB.open so the content is identical.
     (esc() is defined earlier in this block.)
     ========================================================== */
  function pm6ContextFields(threadId) {
    var ui = null;
    try { if (window.PM6_CHAT_THREADS) ui = window.PM6_CHAT_THREADS[threadId] || null; } catch (e) {}
    var title = (ui && (ui.titleHtml || ui.title)) || threadId || 'thread';
    title = String(title).replace(/<[^>]+>/g, '').trim();
    var messages = (ui && ui.context && ui.context.messages) || 0;
    if (!messages) {
      try {
        var st = document.querySelector('#chatPanel .messageStream, #floatingChat .messageStream');
        if (st) messages = st.querySelectorAll('.message').length;
      } catch (e2) {}
    }
    var used = 42180, max = 128000;
    try {
      var d = window.PM_DEMO;
      var c = d && d.state && d.state.chat && d.state.chat.context;
      if (c && c.max) { used = c.used || used; max = c.max; }
    } catch (e3) {}
    return {
      thread: title,
      messages: String(messages || 6),
      provider: 'Claude',
      model: 'Sonnet 4.6',
      mode: 'Agent',
      persona: 'Product Manager',
      worker: 'assistant',
      tokens: Number(used).toLocaleString() + ' / ' + Number(max).toLocaleString(),
      pct: Math.min(100, Math.round((used / max) * 100))
    };
  }
  function pm6ContextHtml(f) {
    /* Mirrors the standalone #contextDetailPane (part 14) curated + raw views:
       Overview (with Worker), Breakdown (legend + By-Role), Browser Context,
       Messages (expandable rows), and the Raw/JSON toggle. Inline styles
       reuse the same .cdp-* classes so existing theme rules apply; the few
       color/style bits come straight from the static markup. */
    var onCur = 'this.closest(\'.pm6-ctx-tab\').querySelectorAll(\'.cdp-tab\').forEach(function(t){t.classList.remove(\'active\');});this.classList.add(\'active\');var r=this.closest(\'.pm6-ctx-tab\');r.querySelector(\'.cdp-curated\').style.display=\'block\';r.querySelector(\'.cdp-raw-view\').style.display=\'none\';';
    var onRaw = 'this.closest(\'.pm6-ctx-tab\').querySelectorAll(\'.cdp-tab\').forEach(function(t){t.classList.remove(\'active\');});this.classList.add(\'active\');var r=this.closest(\'.pm6-ctx-tab\');r.querySelector(\'.cdp-curated\').style.display=\'none\';r.querySelector(\'.cdp-raw-view\').style.display=\'block\';';
    return '<div class="pm6-ctx-tab">' +
      '<div class="cdp-tab-bar">' +
        '<div class="cdp-tab active" onclick="' + onCur + '">Curated</div>' +
        '<div class="cdp-tab" onclick="' + onRaw + '">Raw</div>' +
      '</div>' +
      '<div class="cdp-curated" style="display:block;">' +
        /* Overview */
        '<div class="cdp-section">' +
          '<div class="cdp-section-title">Overview</div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">Thread</span><span class="cdp-kv-value">' + esc(f.thread) + '</span></div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">Messages</span><span class="cdp-kv-value">' + esc(f.messages) + '</span></div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">Provider</span><span class="cdp-kv-value">' + esc(f.provider) + '</span></div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">Model</span><span class="cdp-kv-value">' + esc(f.model) + '</span></div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">Mode</span><span class="cdp-kv-value">' + esc(f.mode) + '</span></div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">Persona</span><span class="cdp-kv-value">' + esc(f.persona) + '</span></div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">Worker</span><span class="cdp-kv-value">' + esc(f.worker) + '</span></div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">Tokens</span><span class="cdp-kv-value">' + esc(f.tokens) + '</span></div>' +
        '</div>' +
        /* Breakdown */
        '<div class="cdp-section" style="border-top: 1px solid var(--border-light);">' +
          '<div class="cdp-section-title">Breakdown</div>' +
          '<div style="font-size:10px; color:var(--text-muted); margin-bottom:var(--xs);">Context Usage &mdash; ' + f.pct + '%</div>' +
          '<div class="cdp-bar">' +
            '<div class="cdp-bar-segment" style="width:19.5%; background:var(--accent-blue);"></div>' +
            '<div class="cdp-bar-segment" style="width:29.4%; background:var(--accent-lime);"></div>' +
            '<div class="cdp-bar-segment" style="width:43%; background:var(--accent-orange);"></div>' +
            '<div class="cdp-bar-segment" style="width:8.1%; background:var(--accent-magenta);"></div>' +
          '</div>' +
          '<div style="display:flex; gap:var(--md); font-size:10px; flex-wrap:wrap; margin-bottom:var(--sm);">' +
            '<span><span style="display:inline-block; width:8px; height:8px; background:var(--accent-blue); border-radius:2px; margin-right:3px;"></span>System 8.2k</span>' +
            '<span><span style="display:inline-block; width:8px; height:8px; background:var(--accent-lime); border-radius:2px; margin-right:3px;"></span>User 12.4k</span>' +
            '<span><span style="display:inline-block; width:8px; height:8px; background:var(--accent-orange); border-radius:2px; margin-right:3px;"></span>Assistant 18.1k</span>' +
            '<span><span style="display:inline-block; width:8px; height:8px; background:var(--accent-magenta); border-radius:2px; margin-right:3px;"></span>Tool 3.5k</span>' +
          '</div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">By Role</span><span class="cdp-kv-value"></span></div>' +
          '<div class="cdp-kv-row" style="padding-left:var(--md);"><span class="cdp-kv-label">User</span><span class="cdp-kv-value">12,400</span></div>' +
          '<div class="cdp-kv-row" style="padding-left:var(--md);"><span class="cdp-kv-label">Assistant</span><span class="cdp-kv-value">18,100</span></div>' +
          '<div class="cdp-kv-row" style="padding-left:var(--md);"><span class="cdp-kv-label">System</span><span class="cdp-kv-value">8,200</span></div>' +
          '<div class="cdp-kv-row" style="padding-left:var(--md);"><span class="cdp-kv-label">Tool</span><span class="cdp-kv-value">3,480</span></div>' +
          '<div class="cdp-kv-row" style="padding-left:var(--md);"><span class="cdp-kv-label">Reasoning</span><span class="cdp-kv-value">4,200</span></div>' +
          '<div class="cdp-kv-row" style="padding-left:var(--md);"><span class="cdp-kv-label">Cache Read</span><span class="cdp-kv-value">2,100</span></div>' +
          '<div class="cdp-kv-row" style="padding-left:var(--md);"><span class="cdp-kv-label">Cache Write</span><span class="cdp-kv-value">800</span></div>' +
        '</div>' +
        /* Browser Context */
        '<div class="cdp-section" style="border-top: 1px solid var(--border-light);">' +
          '<div class="cdp-section-title">Browser Context</div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">Active Sessions</span><span class="cdp-kv-value">2</span></div>' +
          '<div class="cdp-kv-row" style="padding-left:var(--md);"><span class="cdp-kv-label">workspace_preview</span><span class="cdp-kv-value" style="color:var(--accent-lime);">localhost:5173</span></div>' +
          '<div class="cdp-kv-row" style="padding-left:var(--md);"><span class="cdp-kv-label">automation_session</span><span class="cdp-kv-value" style="color:var(--accent-orange);">test-runner (paused)</span></div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">Captured Elements</span><span class="cdp-kv-value">3</span></div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">Screenshots</span><span class="cdp-kv-value">1</span></div>' +
          '<div class="cdp-kv-row"><span class="cdp-kv-label">Traces</span><span class="cdp-kv-value">1</span></div>' +
        '</div>' +
        /* Messages */
        '<div class="cdp-section" style="border-top: 1px solid var(--border-light);">' +
          '<div class="cdp-section-title">Messages</div>' +
          '<div class="cdp-msg-row" onclick="this.nextElementSibling.classList.toggle(\'expanded\')">' +
            '<span style="display:flex; gap:var(--sm); align-items:center;"><span style="color:var(--accent-lime);">user</span> <span class="sep" style="opacity:0.4;">|</span> Agent <span class="sep" style="opacity:0.4;">|</span> Sonnet 4.6</span>' +
            '<span style="display:flex; gap:var(--sm); align-items:center;"><span>1,240 tok</span></span>' +
          '</div>' +
          '<div class="cdp-msg-detail">' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Provider</span><span class="cdp-kv-value">Claude</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Model</span><span class="cdp-kv-value">Sonnet 4.6</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Effort</span><span class="cdp-kv-value">High</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Persona</span><span class="cdp-kv-value">default</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Input Tokens</span><span class="cdp-kv-value">1,240</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Context at Send</span><span class="cdp-kv-value">8,200 / 128,000</span></div>' +
          '</div>' +
          '<div class="cdp-msg-row" onclick="this.nextElementSibling.classList.toggle(\'expanded\')">' +
            '<span style="display:flex; gap:var(--sm); align-items:center;"><span style="color:var(--accent-blue);">assistant</span> <span class="sep" style="opacity:0.4;">|</span> Agent <span class="sep" style="opacity:0.4;">|</span> Sonnet 4.6 <span class="sep" style="opacity:0.4;">|</span> 12s</span>' +
            '<span style="display:flex; gap:var(--sm); align-items:center;"><span>8,420 tok</span></span>' +
          '</div>' +
          '<div class="cdp-msg-detail expanded">' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Provider</span><span class="cdp-kv-value">Claude</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Model</span><span class="cdp-kv-value">Sonnet 4.6</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Effort</span><span class="cdp-kv-value">High</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Persona</span><span class="cdp-kv-value">product-manager</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Input Tokens</span><span class="cdp-kv-value">9,440</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Output Tokens</span><span class="cdp-kv-value">8,420</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Thinking</span><span class="cdp-kv-value">12s</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Context at Send</span><span class="cdp-kv-value">9,440 / 128,000</span></div>' +
            '<div class="cdp-kv-row" style="border-top:1px dashed var(--border-light); padding-top:var(--xs); margin-top:var(--xs);"><span class="cdp-kv-label">Requested Model</span><span class="cdp-kv-value">Opus 4</span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Effective Model</span><span class="cdp-kv-value" style="color:var(--accent-orange);">Sonnet 4.6 <span style="font-size:9px; font-weight:400;">(fallback: rate_limit_5h)</span></span></div>' +
            '<div class="cdp-kv-row"><span class="cdp-kv-label">Reasoning Tokens</span><span class="cdp-kv-value">1,840</span></div>' +
            '<div style="margin-top:var(--sm); padding-top:var(--xs); border-top:1px dashed var(--border-light); font-size:9px; color:var(--text-muted);">Tools: run_shell_command (0.4s), web_search (1.2s)</div>' +
          '</div>' +
          '<div class="cdp-msg-row">' +
            '<span style="display:flex; gap:var(--sm); align-items:center;"><span style="color:var(--accent-blue);">assistant</span> <span class="sep" style="opacity:0.4;">|</span> Agent <span class="sep" style="opacity:0.4;">|</span> Sonnet 4.6 <span class="sep" style="opacity:0.4;">|</span> 4s</span>' +
            '<span style="display:flex; gap:var(--sm); align-items:center;"><span>3,200 tok</span></span>' +
          '</div>' +
          '<div class="cdp-msg-row">' +
            '<span style="display:flex; gap:var(--sm); align-items:center;"><span style="color:var(--accent-lime);">user</span> <span class="sep" style="opacity:0.4;">|</span> Agent <span class="sep" style="opacity:0.4;">|</span> Sonnet 4.6</span>' +
            '<span style="display:flex; gap:var(--sm); align-items:center;"><span>980 tok</span></span>' +
          '</div>' +
          '<div class="cdp-msg-row">' +
            '<span style="display:flex; gap:var(--sm); align-items:center;"><span style="color:var(--accent-blue);">assistant</span> <span class="sep" style="opacity:0.4;">|</span> Agent <span class="sep" style="opacity:0.4;">|</span> Sonnet 4.6 <span class="sep" style="opacity:0.4;">|</span> 8s</span>' +
            '<span style="display:flex; gap:var(--sm); align-items:center;"><span>6,340 tok</span></span>' +
          '</div>' +
          '<div class="cdp-msg-row">' +
            '<span style="display:flex; gap:var(--sm); align-items:center;"><span style="color:var(--accent-lime);">user</span> <span class="sep" style="opacity:0.4;">|</span> Agent <span class="sep" style="opacity:0.4;">|</span> Sonnet 4.6</span>' +
            '<span style="display:flex; gap:var(--sm); align-items:center;"><span>1,100 tok</span></span>' +
          '</div>' +
        '</div>' +
      '</div>' +
      /* Raw view */
      '<div class="cdp-raw-view" style="display:none;">{' + "\n" +
        '  "thread_id": ' + JSON.stringify(String(f.thread).toLowerCase().replace(/\s+/g, '-')) + ',' + "\n" +
        '  "title": ' + JSON.stringify(f.thread) + ',' + "\n" +
        '  "provider": ' + JSON.stringify(f.provider) + ',' + "\n" +
        '  "model": ' + JSON.stringify(f.model) + ',' + "\n" +
        '  "mode": ' + JSON.stringify(f.mode.toLowerCase()) + ',' + "\n" +
        '  "persona": ' + JSON.stringify(f.persona.toLowerCase().replace(/\s+/g, '-')) + ',' + "\n" +
        '  "context": {' + "\n" +
        '    "used": ' + JSON.stringify(f.pct === 0 ? 0 : 42180) + ',' + "\n" +
        '    "limit": 128000' + "\n" +
        '  }' + "\n" +
      '}</div>' +
    '</div>';
  }
  /* PM6_RENDER_CONTEXT: called by edRenderBody for "context:<id>" tabs.
     Renders into pane1's code area (gutter cleared — this is a detail view). */
  window.PM6_RENDER_CONTEXT = function (threadId, paneId) {
    var pid = paneId === 'pane2' ? 'pane2' : 'pane1';
    var gutter = document.getElementById(pid + 'Gutter');
    var code = document.getElementById(pid + 'Code');
    var minimap = document.getElementById(pid + 'Minimap');
    /* Detail view: hide the code-editor chrome (line gutter + minimap) —
       they're meaningless for a context breakdown and the minimap's moving
       viewport reads as a second scrollbar next to the content. */
    if (gutter) { gutter.innerHTML = ''; gutter.style.display = 'none'; }
    if (minimap) minimap.style.display = 'none';
    if (!code) return;
    code.classList.add('pm6-ctx-host');
    code.innerHTML = pm6ContextHtml(pm6ContextFields(threadId));
  };
  /* PM6_OPEN_CONTEXT_TAB: opens (or activates) a context tab in pane1.
     The chat's "More details" link calls this. Reveals the editor view + the
     pane1 tab strip first so the new tab is reachable, then routes through
     edOpen. When the tab is already active, edRenderBody refreshes it
     directly (edOpen otherwise no-ops). */
  window.PM6_OPEN_CONTEXT_TAB = function (threadId, label) {
    var path = 'context:' + threadId;
    edEnsureSeed();
    var st = edState();
    if (st.tabLabels) st.tabLabels[path] = label || ('Context: ' + threadId);
    /* reveal the editor so the tab strip and body are visible */
    try {
      if (typeof window.pm6ReopenEditorPane === 'function') {
        window.pm6ReopenEditorPane('editorPane1');
      } else {
        var p1 = document.getElementById('editorPane1');
        if (p1) p1.style.display = 'flex';
      }
      var ev = document.getElementById('editorView');
      if (ev) ev.style.display = 'flex';
      edRecomputeChrome();
    } catch (ec) {}
    if (st.activeTab === path) { edRenderBody(path); return { ok: true }; }
    edOpen(path);
    return { ok: true };
  };

  function closeTab(path) {
    edEnsureSeed();
    var st = edState();
    var i = st.openTabs.indexOf(path);
    if (i === -1) {
      /* path-agnostic: accept a basename for file tabs */
      for (var k = 0; k < st.openTabs.length; k++) {
        if (!edIsContext(st.openTabs[k]) && String(st.openTabs[k]).split('/').pop() === path) { i = k; break; }
      }
    }
    if (i === -1) return { disabled: true, reason: 'already_done' };
    var closed = st.openTabs[i];
    var wasActive = st.activeTab === closed;
    st.openTabs.splice(i, 1);
    if (wasActive) st.activeTab = st.openTabs[i - 1] || st.openTabs[i] || null; /* left neighbor, else right */
    try {
      if (window.PM_DEMO && window.PM_DEMO.emit) window.PM_DEMO.emit('files.close', { path: closed, tabs: st.openTabs.slice() });
    } catch (e) {}
    renderEditorTabs();
    if (!st.openTabs.length) {
      st.activeTab = null;
      edClearPane1();
      edClosePane('editorPane1'); /* pane-visibility logic (empty state et al) */
    } else if (wasActive && st.activeTab) {
      edRenderBody(st.activeTab);
    }
    return { ok: true };
  }
  window.PM6_CLOSE_EDITOR_TAB = closeTab;

  /* ---------- width-aware overflow: collapse tabs into a "+N more" chip ---------- */
  function edFitOverflow() {
    var strip = edStrip();
    if (!strip) return;
    edMeasureActions(strip);
    edMakeTabsFocusable(strip);
    /* Reuse the chip via display toggles instead of remove/recreate: childList
       mutations here ping-pong with the Home overlay's chrome MutationObserver
       (every fit re-triggered a reseat re-triggered a fit ...). Style and
       hidden-text writes below do not fire childList observers. */
    var chip = strip.querySelector('.pm-ed-overflow');
    /* keep the chip immediately left of the actions cluster: a drag-reorder
       insert can land a tab to the chip's right. Positional guard = zero
       mutations in steady state, so no observer ping-pong. */
    var actionsEl = strip.querySelector('.pane-tabbar-actions');
    if (chip && actionsEl && chip.nextElementSibling !== actionsEl) strip.insertBefore(chip, actionsEl);
    if (chip) chip.style.display = 'none';
    edHidden = [];
    var all = strip.querySelectorAll('.tab');
    var i;
    for (i = 0; i < all.length; i++) all[i].style.display = '';
    if (!strip.clientWidth) return; /* strip not laid out — refit runs on resize */
    var guard = all.length + 1;
    while (edStripContentOverflows(strip) && guard-- > 0) {
      var visible = 0;
      for (i = 0; i < all.length; i++) { if (all[i].style.display !== 'none') visible++; }
      if (visible <= 1) break;
      var pick = null;
      for (i = all.length - 1; i >= 0; i--) {
        if (all[i].style.display === 'none') continue;
        if (all[i].classList.contains('active')) continue; /* active tab always stays visible */
        pick = all[i];
        break;
      }
      if (!pick) break;
      pick.style.display = 'none';
      edHidden.unshift(pick.getAttribute('data-file'));
      if (!chip) {
        chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'pm-ed-overflow';
        chip.title = 'Collapsed editor tabs';
        chip.onclick = edToggleOverflowMenu;
        strip.insertBefore(chip, strip.querySelector('.pane-tabbar-actions'));
      }
      chip.style.display = '';
      var label = '+' + edHidden.length + ' more';
      if (chip.textContent !== label) chip.textContent = label;
    }
    if (chip && !edHidden.length) chip.style.display = 'none';
    if (window.PM6_EDTAB_SHAPE) window.PM6_EDTAB_SHAPE.sync(strip, false);
  }
  function edScheduleFit() {
    if (edFitQueued) return;
    edFitQueued = true;
    var run = function () {
      edFitQueued = false;
      edFitOverflow();
    };
    /* rAF is paused in hidden documents — do not defer refits forever */
    if (document.hidden) { setTimeout(run, 50); return; }
    requestAnimationFrame(run);
  }

  /* body-appended picker (terminal overflow-menu pattern): row click
     promotes the tab into the bar, the per-row X closes it */
  /* the overflow pickers open and close through the menu sprout (PM6_SPROUT); a closed one leaves the page */
  function edSproutClose(menu) {
    if (menu) window.PM6_SPROUT.close(menu, function () { if (menu.parentNode) menu.parentNode.removeChild(menu); });
  }
  function edCloseOverflowMenu() {
    edSproutClose(edMenuEl);
    edMenuEl = null;
    document.removeEventListener('click', edMenuOutside, true);
    var strip = edStrip();
    var chip = strip && strip.querySelector('.pm-ed-overflow');
    if (chip) chip.classList.remove('active');
  }
  function edMenuOutside(e) {
    if (!edMenuEl) return;
    var t = e.target;
    if (edMenuEl.contains(t)) return;
    if (t && t.closest && t.closest('.pm-ed-overflow')) return;
    edCloseOverflowMenu();
  }
  function edToggleOverflowMenu(e) {
    if (e && e.stopPropagation) e.stopPropagation();
    if (edMenuEl) { edCloseOverflowMenu(); return; }
    var strip = edStrip();
    var chip = strip && strip.querySelector('.pm-ed-overflow');
    if (!chip) return;
    var menu = document.createElement('div');
    menu.className = 'pm-ed-overflow-menu pm-sprout';
    edHidden.forEach(function (path) {
      var row = document.createElement('button');
      row.type = 'button';
      var lbl = document.createElement('span');
      lbl.className = 'pm-ed-overflow-label';
      lbl.textContent = edLabel(path);
      lbl.title = path;
      var x = document.createElement('span');
      x.className = 'pm-ed-overflow-x';
      x.title = 'Close tab';
      x.innerHTML = ED_X_SVG;
      row.appendChild(lbl);
      row.appendChild(x);
      row.onclick = function (ev) {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        var closeHit = ev && ev.target && ev.target.closest && ev.target.closest('.pm-ed-overflow-x');
        edCloseOverflowMenu();
        if (closeHit) { closeTab(path); return; }
        edPromote(path);
      };
      menu.appendChild(row);
    });
    document.body.appendChild(menu);
    var r = chip.getBoundingClientRect();
    var left = Math.max(8, Math.min(r.left, window.innerWidth - menu.offsetWidth - 8));
    menu.style.left = left + 'px';
    menu.style.top = (r.bottom + 4) + 'px';
    chip.classList.add('active');
    window.PM6_SPROUT.open(menu, null, chip, { display: false });
    edMenuEl = menu;
    document.addEventListener('click', edMenuOutside, true);
  }
  function edPromote(path) {
    var st = edState();
    if (st.openTabs.indexOf(path) === -1) return;
    /* promoteGroupIntoBar semantics: swap the hidden tab with the last
       visible slot, then activate it */
    var strip = edStrip();
    var displaced = null;
    if (strip) {
      var tabs = strip.querySelectorAll('.tab');
      for (var i = tabs.length - 1; i >= 0; i--) {
        if (tabs[i].style.display === 'none') continue;
        if (tabs[i].getAttribute('data-file') === path) continue;
        displaced = tabs[i].getAttribute('data-file');
        break;
      }
    }
    var a = st.openTabs.indexOf(path);
    var b = displaced == null ? -1 : st.openTabs.indexOf(displaced);
    if (a !== -1 && b !== -1 && a !== b) {
      st.openTabs[a] = displaced;
      st.openTabs[b] = path;
    }
    edOpen(path);
  }

  /* ---------- pane close / reopen + editor chrome recompute ---------- */
  function edPaneVisible(id) {
    var el = document.getElementById(id);
    return !!(el && el.style.display !== 'none');
  }
  function edRecomputeChrome() {
    var vis = 0;
    ['editorPane1', 'editorPane2', 'contextDetailPane'].forEach(function (id) {
      if (edPaneVisible(id)) vis++;
    });
    /* split resizer: visible only when at least 2 of the 3 sibling panes
       are visible — the same rule PM6_CONTEXT_TAB's show contract drives */
    var rz = document.getElementById('editorSplitResizer');
    if (rz) rz.style.display = vis >= 2 ? 'block' : 'none';
    var edView = document.getElementById('editorView');
    var empty = document.getElementById('editorEmptyState');
    if (vis === 0) {
      var dash = document.getElementById('dashboardView');
      if (dash && dash.style.display !== 'none') {
        /* dashboard grid sits behind: same behavior as part 25's
           hideEditorViewIfNoVisiblePanes() */
        if (edView) edView.style.display = 'none';
        if (empty) empty.style.display = 'none';
      } else {
        /* editorView must stay (nothing behind it): show the empty state */
        if (edView) edView.style.display = 'flex';
        if (empty) empty.style.display = 'flex';
      }
    } else if (empty) {
      empty.style.display = 'none';
    }
    edScheduleFit();
  }
  function edClosePane(paneId) {
    var pane = paneId && document.getElementById(paneId);
    if (!pane) return;
    pane.style.display = 'none';
    /* sibling fills the freed width: drop resizer-pinned inline sizing */
    ['editorPane1', 'editorPane2'].forEach(function (id) {
      if (id === paneId) return;
      var sib = document.getElementById(id);
      if (sib && sib.style.display !== 'none') { sib.style.width = ''; sib.style.flex = ''; }
    });
    edRecomputeChrome();
  }
  window.pm6ReopenEditorPane = function (id) {
    if (id !== 'editorPane1' && id !== 'editorPane2' && id !== 'contextDetailPane') return { ok: false };
    var pane = document.getElementById(id);
    if (!pane) return { ok: false };
    var wasHidden = pane.style.display === 'none';
    pane.style.display = 'flex';
    var edView = document.getElementById('editorView');
    if (edView) edView.style.display = 'flex';
    edRecomputeChrome();
    if (id === 'editorPane1' && wasHidden) renderEditorTabs();
    return { ok: true };
  };

  /* ---------- pane2 / browser tabs: delegation over the legacy X svgs ---------- */
  function edPane2Neighbor(tab) {
    var sib = tab.previousElementSibling;
    while (sib && !(sib.classList && sib.classList.contains('tab') && sib.style.display !== 'none')) sib = sib.previousElementSibling;
    if (!sib) {
      sib = tab.nextElementSibling;
      while (sib && !(sib.classList && sib.classList.contains('tab') && sib.style.display !== 'none')) sib = sib.nextElementSibling;
    }
    return sib;
  }
  function edActivatePane2(tab) {
    if (!tab) return;
    var tt = tab.getAttribute('data-tab-type');
    if ((tt === 'browser' || tt === 'automation') && typeof window.switchEditorPane2Tab === 'function') {
      window.switchEditorPane2Tab(tt);
      return;
    }
    var f = tab.getAttribute('data-file');
    if (f && typeof window.switchEditorPane2CodeTab === 'function') window.switchEditorPane2CodeTab(f);
  }
  function edClosePane2Tab(tab) {
    if (!tab || !tab.parentNode) return;
    var wasActive = tab.classList.contains('active');
    var neighbor = edPane2Neighbor(tab);
    var strip = tab.parentNode;
    strip.removeChild(tab); /* no S.files bookkeeping for pane2 — the strip IS the model */
    var rest = strip.querySelectorAll('.tab');
    var visibleLeft = 0;
    for (var i = 0; i < rest.length; i++) { if (rest[i].style.display !== 'none') visibleLeft++; }
    if (!visibleLeft) {
      edClosePane('editorPane2');
      return;
    }
    if (wasActive) edActivatePane2(neighbor);
    ed2FitOverflow();
  }

  /* one delegated capture listener for all editor close chrome; it runs
     ahead of part 25's legacy body click handler (which would remove tab
     nodes without model bookkeeping or neighbor activation) */
  function edDelegatedClose(e) {
    var t = e.target;
    if (!t || !t.closest) return;
    var pcb = t.closest('.pane-close-btn');
    if (pcb) {
      e.preventDefault();
      e.stopPropagation();
      var paneEl = pcb.closest('.editor-pane');
      edClosePane(pcb.getAttribute('data-pane') || (paneEl && paneEl.id));
      return;
    }
    var x1 = t.closest('#editorPane1 .editor-tabs .tab-close-btn');
    if (x1) {
      e.preventDefault();
      e.stopPropagation();
      var tab1 = x1.closest('.tab');
      if (tab1) closeTab(tab1.getAttribute('data-file'));
      return;
    }
    var x2 = t.closest('#editorPane2 .editor-tabs .tab-close');
    if (x2) {
      /* legacy decorative X in pane2 (incl. #browserPreviewTab) */
      e.preventDefault();
      e.stopPropagation();
      edClosePane2Tab(x2.closest('.tab'));
      return;
    }
    var xc = t.closest('#contextDetailPane .editor-tabs .tab-close');
    if (xc) {
      /* close through PM6_CONTEXT_TAB so its show/hide contract holds
         (part 25's legacy handler would otherwise delete the tab node) */
      e.preventDefault();
      e.stopPropagation();
      try {
        if (window.PM6_CONTEXT_TAB && window.PM6_CONTEXT_TAB.close) window.PM6_CONTEXT_TAB.close();
      } catch (ec) {}
      edRecomputeChrome();
      return;
    }
  }

  /* ---------- pane 2 width-aware overflow: "+N more" chip (parity with pane 1,
     but self-contained — pane 2's model IS its DOM strip, so hidden tabs are
     tracked by tab element order, not S.files.openTabs). ---------- */
  var ed2Hidden = [];     /* collapsed tab elements (right-most first) */
  var ed2MenuEl = null;
  var ed2FitQueued = false;
  function ed2Strip() { return document.querySelector('#editorPane2 .editor-tabs'); }
  function ed2Label(tab) {
    var nm = tab.querySelector('.pm6-mode-name, .pm6-ed-name');
    if (nm) return nm.textContent.trim();
    return tab.textContent.replace(/\s+/g, ' ').trim();
  }
  function ed2FitOverflow() {
    var strip = ed2Strip();
    if (!strip) return;
    edMeasureActions(strip);
    edMakeTabsFocusable(strip);
    edReassertOrder(strip); /* strips that keep order in the DOM re-apply the
                               persisted drag order before every fit, so any
                               re-render source is self-healing */
    /* Reuse the chip via display toggles instead of remove/recreate: childList
       mutations here ping-pong with the Home overlay's chrome observer. */
    var chip = strip.querySelector('.pm-ed-overflow');
    /* keep the chip immediately left of the actions cluster: a drag-reorder
       insert can land a tab to the chip's right. Positional guard = zero
       mutations in steady state, so no observer ping-pong. */
    var actionsEl = strip.querySelector('.pane-tabbar-actions');
    if (chip && actionsEl && chip.nextElementSibling !== actionsEl) strip.insertBefore(chip, actionsEl);
    if (chip) chip.style.display = 'none';
    /* restore only tabs THIS fitter previously hid (data-ed2-hidden). NEVER
       clear display on tabs hidden for other reasons (e.g. the static
       [auto] automation tab, which is conditionally shown by
       switchEditorPane2Tab) — clearing them would un-hide them. */
    var managed = strip.querySelectorAll('.tab[data-ed2-hidden]');
    for (var m = 0; m < managed.length; m++) {
      managed[m].style.display = '';
      managed[m].removeAttribute('data-ed2-hidden');
    }
    ed2Hidden = [];
    /* candidate tabs = those currently in normal flow (not pre-hidden) */
    var all = Array.prototype.filter.call(strip.querySelectorAll('.tab'), function (t) {
      return t.style.display !== 'none';
    });
    if (!strip.clientWidth) return;
    var i;
    var guard = all.length + 1;
    while (edStripContentOverflows(strip) && guard-- > 0) {
      if (all.length <= 1) break;
      var pick = null;
      for (i = all.length - 1; i >= 0; i--) {
        if (all[i].style.display === 'none') continue;
        if (all[i].classList.contains('active')) continue;
        pick = all[i];
        break;
      }
      if (!pick) break;
      pick.style.display = 'none';
      pick.setAttribute('data-ed2-hidden', '1');
      ed2Hidden.unshift(pick);
      /* remove from candidate list so the visible-count reflects reality */
      var idx = all.indexOf(pick);
      if (idx !== -1) all.splice(idx, 1);
      if (!chip) {
        chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'pm-ed-overflow';
        chip.title = 'Collapsed editor tabs';
        chip.onclick = ed2ToggleMenu;
        var actions = strip.querySelector('.pane-tabbar-actions');
        strip.insertBefore(chip, actions);
      }
      chip.style.display = '';
      var label2 = '+' + ed2Hidden.length + ' more';
      if (chip.textContent !== label2) chip.textContent = label2;
    }
    if (chip && !ed2Hidden.length) chip.style.display = 'none';
    if (window.PM6_EDTAB_SHAPE) window.PM6_EDTAB_SHAPE.sync(strip, false);
  }
  function ed2ScheduleFit() {
    if (ed2FitQueued) return;
    ed2FitQueued = true;
    var run = function () { ed2FitQueued = false; ed2FitOverflow(); };
    if (document.hidden) { setTimeout(run, 50); return; }
    requestAnimationFrame(run);
  }
  function ed2CloseMenu() {
    edSproutClose(ed2MenuEl);
    ed2MenuEl = null;
    document.removeEventListener('click', ed2MenuOutside, true);
    var strip = ed2Strip();
    var chip = strip && strip.querySelector('.pm-ed-overflow');
    if (chip) chip.classList.remove('active');
  }
  function ed2MenuOutside(e) {
    if (!ed2MenuEl) return;
    if (ed2MenuEl.contains(e.target)) return;
    if (e.target && e.target.closest && e.target.closest('.pm-ed-overflow')) return;
    ed2CloseMenu();
  }
  function ed2ToggleMenu(e) {
    if (e && e.stopPropagation) e.stopPropagation();
    if (ed2MenuEl) { ed2CloseMenu(); return; }
    var strip = ed2Strip();
    var chip = strip && strip.querySelector('.pm-ed-overflow');
    if (!chip) return;
    var menu = document.createElement('div');
    menu.className = 'pm-ed-overflow-menu pm-sprout';
    ed2Hidden.forEach(function (tab) {
      var row = document.createElement('button');
      row.type = 'button';
      var lbl = document.createElement('span');
      lbl.className = 'pm-ed-overflow-label';
      lbl.textContent = ed2Label(tab);
      row.appendChild(lbl);
      row.onclick = function (ev) {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        ed2CloseMenu();
        ed2Promote(tab);
      };
      menu.appendChild(row);
    });
    document.body.appendChild(menu);
    var r = chip.getBoundingClientRect();
    menu.style.left = Math.max(8, Math.min(r.left, window.innerWidth - menu.offsetWidth - 8)) + 'px';
    menu.style.top = (r.bottom + 4) + 'px';
    chip.classList.add('active');
    window.PM6_SPROUT.open(menu, null, chip, { display: false });
    ed2MenuEl = menu;
    document.addEventListener('click', ed2MenuOutside, true);
  }
  /* promote a hidden pane2 tab: swap it back into the last visible slot, then activate */
  function ed2Promote(tab) {
    var strip = ed2Strip();
    if (!strip || !tab || !tab.parentNode) return;
    /* find current last visible tab to displace */
    var tabs = strip.querySelectorAll('.tab');
    var displaced = null;
    for (var i = tabs.length - 1; i >= 0; i--) {
      if (tabs[i] === tab) continue;
      if (tabs[i].style.display === 'none') continue;
      displaced = tabs[i];
      break;
    }
    tab.style.display = '';
    if (displaced && displaced !== tab) {
      strip.insertBefore(tab, displaced);
    }
    ed2FitOverflow();
    edActivatePane2(tab);
  }

  /* ==================================================================
     Contact-aware active-tab silhouette controller (editor strips AND
     the dashboard's Main/Metrics/Monitoring strip).

     One shared shape travels between tabs. Its corner geometry is derived
     from GEOMETRIC CONTACT with the rail's edges, recomputed in the same
     frame as the position -- never eased independently -- so a drag stays
     one-to-one with the pointer and a flush edge never leaves a notch.

       leftProgress  = clamp(leftGap  / MORPH, 0, 1)
       rightProgress = clamp(rightGap / MORPH, 0, 1)

     JS writes ONLY position (--ed-shape-x/--ed-shape-w) and unitless
     progress (--ed-lp/--ed-rp); the 10x-global stylesheet multiplies
     progress by the per-theme radius maxima (--ed-*-rx-max), so themes
     retune corner language without touching this controller. Only the
     HORIZONTAL radius animates: the corner flattens sideways instead of
     shrinking uniformly into a circular dimple.
     ================================================================== */
  var EDSHAPE = (function () {
    var MORPH = 20;                        /* reference canon (explainer HUD):
                                              progress = clamp(gap/20px, 0, 1),
                                              LINEAR -- both the convex neck
                                              and the concave flare share the
                                              one 20px window */
    var STIFF = 520, DAMP = 46;            /* critically damped: the reference
                                              settle decays ~65%/frame with
                                              ZERO overshoot (measured off the
                                              clip at 60fps) */
    /* Glass-only liquid stretch/jiggle (Slint-portable: path rebuild + springs).
       Polish: smoothstep stretch, softer peak, fly→settle blend, short-hop skip. */
    var LIQUID_V_REF = 280;                /* |vx| that maps to full stretch */
    var LIQUID_DIST_REF = 70;              /* remaining travel (px) that sustains stretch */
    var LIQUID_STRETCH_MAX = 0.20;         /* max width inflate fraction */
    var LIQUID_JIGGLE_MS = 300;            /* settle pulse duration */
    var LIQUID_JIGGLE_AMP = 0.08;          /* crown / squash peak (~8%) */
    var LIQUID_BLEND_MS = 70;              /* fly→settle crossfade */
    var LIQUID_MIN_TRAVEL = 28;            /* px — shorter hops skip settle jiggle */
    var shapes = typeof WeakMap === 'function' ? new WeakMap() : null;

    function reduced() {
      if (document.documentElement.getAttribute('data-motion') === 'reduced') return true;
      if (document.documentElement.getAttribute('data-reduced-motion') === '1') return true;
      return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    }

    function isGlassTheme() {
      var t = document.documentElement.getAttribute('data-theme') || '';
      return t.indexOf('glass') === 0;
    }

    function smoothstep(t) {
      t = Math.max(0, Math.min(1, t));
      return t * t * (3 - 2 * t);
    }

    function state(strip) {
      if (!shapes) return null;
      var s = shapes.get(strip);
      if (!s) {
        s = {
          x: null, w: null, vx: 0, vw: 0, tx: 0, tw: 0, raf: 0, track: null,
          lastActive: undefined,
          jiggleT: 0,          /* ms remaining in settle jiggle; 0 = idle */
          jiggleLead: 1,       /* last travel direction for lead flare bias */
          liquidScaleY: 1,     /* CSS scaleY during jiggle (1 = rest) */
          travelAccum: 0,      /* |Δx| this selection spring; gates settle */
          blendT: 0,           /* ms remaining in fly→settle blend */
          lastStretch: 0,      /* residual stretch at blend start */
          hopArmed: false      /* true when travelAccum crossed MIN_TRAVEL */
        };
        shapes.set(strip, s);
      }
      return s;
    }

    /* Chrome contract with the Home overlay (attachSurfaceControls in
       pm7-tools/home_workspace_source.py): the T20 move grip now lives at the
       surface's top-RIGHT corner, not in this strip, but the operative rule
       is unchanged -- the shape layer is absolutely positioned, so flex order
       is irrelevant to it: mount it LAST and never insert at firstChild, so
       overlay chrome reseats never fight this layer for the leading slot. */
    function ensure(strip) {
      var el = strip.querySelector(':scope > .ed-tab-shape');
      if (!el) {
        el = document.createElement('span');
        el.className = 'ed-tab-shape';
        el.setAttribute('aria-hidden', 'true');
        strip.appendChild(el);
      }
      strip.classList.add('ed-shape-on');
      return el;
    }

    /* Target box for the active tab in rail-local coordinates, plus the
       STATIC references the contact morph measures against.

       The old track (first/last laid tab's live rects) had two verified
       failure modes: dragging the DOM-first tab right made trackLeft its own
       moving edge (left gap frozen at 0, morph dead, then a one-frame pop on
       re-slot; mirrored on the right), and mid-FLIP neighbours wobbled the
       endpoints by up to a tab-width. The reference canon measures the gap
       to the NEAREST CONTACT per side -- the canvas/strip boundary or the
       adjacent tab's edge, whichever is closer -- against STATIC geometry:
       * canvas boundary = the strip's content box (padding-left is 0 by
         design; the right reserve is the pinned actions/kebab lane)
       * neighbour edges = offsetLeft/offsetWidth, which are LAYOUT values:
         immune to the drag glide and the neighbour FLIP transforms alike.
       The active tab's own box stays PAINTED (transform-inclusive) -- the
       fusion invariant: the surface rides the tab, and while it overlaps a
       neighbour the gap clamps to 0 (contact = flat), exactly the
       reference's ride-over reading. */
    function target(strip) {
      var active = strip.querySelector('.tab.active');
      if (!active || active.style.display === 'none') return null;
      var sr = strip.getBoundingClientRect();
      var ar = active.getBoundingClientRect();
      if (!ar.width) return null;
      /* Two reference frames:
         * caps (--ed-lp/rp) key off the strip BOX edges -- the canvas's real
           outer corners. The tab can never cross the trailing actions lane,
           so the right cap simply never flattens: truthful, it is never
           touched.
         * the SHAPE's flare contacts the CONTENT edge (the actions lane is
           furniture the tab can dock against) and the nearest neighbour. */
      var boxRight = strip.clientWidth;
      var contentRight = boxRight - (parseFloat(getComputedStyle(strip).paddingRight) || 0);
      var prevEdge = 0, nextEdge = contentRight;
      var tabs = strip.querySelectorAll('.tab');
      var seenActive = false;
      for (var i = 0; i < tabs.length; i++) {
        var t = tabs[i];
        if (t === active) { seenActive = true; continue; }
        if (t.style.display === 'none' || !t.offsetWidth) continue;
        if (!seenActive) prevEdge = Math.max(prevEdge, t.offsetLeft + t.offsetWidth);
        else { nextEdge = Math.min(nextEdge, t.offsetLeft); break; }
      }
      return { x: ar.left - sr.left, w: ar.width,
               trackLeft: 0, trackRight: boxRight,
               prevEdge: prevEdge, nextEdge: nextEdge };
    }

    /* Per-strip geometry cache: theme tokens + the shape element's box.
       Refreshed by sync() (boot, resize, theme change all route through it);
       per-frame paint() must not re-read computed styles. */
    function geo(strip) {
      var s = state(strip);
      if (s && s.geo) return s.geo;
      var cs = getComputedStyle(strip);
      var el = strip.querySelector(':scope > .ed-tab-shape');
      var g = {
        crownR: parseFloat(cs.getPropertyValue('--ed-top-radius')) || 13,
        shMax: parseFloat(cs.getPropertyValue('--ed-shoulder-rx-max')) || 10,
        cvMax: parseFloat(cs.getPropertyValue('--ed-canvas-rx-max')) || 12,
        flare: parseFloat(cs.getPropertyValue('--ed-flare')) || 22,
        h: el ? el.offsetHeight : (strip.offsetHeight - 1)
      };
      if (s) s.geo = g;
      return g;
    }

    /* One continuous silhouette as an SVG path (element-local px), replacing
       border-radius + masked shoulder pseudos. This is the bezier-path
       construction from the newest reference iteration: crown corners are
       superellipse-approximating cubics whose handle length morphs with the
       side's progress (arc at contact, squircle in the open -- the same
       1.0->1.6 character corner-shape gave Chromium, now identical in
       Safari), and each side descends through an ogee: a concave flare
       (cutout r = shoulder token x p) blending into a convex foot (neck r =
       canvas token x p) that lands tangent on the canvas line. clip-path
       clips the crown/canvas background stack, so the morph is the SHAPE
       itself -- visible in every theme regardless of cap contrast. */
    /* distort (optional, glass liquid): { stretch, lead, crownPulse }
       stretch = 0..STRETCH_MAX; lead = -1|1 travel dir; crownPulse = settle. */
    function edShapePath(g, w, lp, rp, distort) {
      var T = g.flare;                     /* static side margin in the box */
      var H = g.h;
      var crown = Math.min(g.crownR, w / 2);
      var stretch = distort && distort.stretch ? distort.stretch : 0;
      var lead = distort && distort.lead ? distort.lead : 0;
      var crownPulse = distort && distort.crownPulse ? distort.crownPulse : 0;
      if (crownPulse) {
        crown = Math.max(2, crown * (1 + crownPulse));
        H = Math.max(crown + 4, H * (1 - Math.abs(crownPulse) * 0.55));
      }
      /* Reference model (explainer HUD): the tab's side is ONE CONCAVE
         QUARTER-ARC -- vertical tangent at the wall, horizontal tangent on
         the canvas line, radius = shoulder token x progress. The convex
         "canvas r" corner is the PANEL's own corner (the strip-end caps),
         not part of this outline. The earlier ogee attempts stacked a convex
         foot under the cutout and read wrong at every handle tuning. */
      var K = 0.5523;                      /* quarter-arc kappa */
      var maxFl = Math.min(g.shMax, T, H - crown - 1);
      var flL = maxFl * lp, flR = maxFl * rp;
      /* Leading edge flares more while stretching; trailing slightly less. */
      if (stretch > 0.001 && lead) {
        if (lead > 0) {
          flR = Math.min(maxFl * 1.55, flR * (1 + stretch * 2.6));
          flL = flL * (1 - stretch * 0.55);
        } else {
          flL = Math.min(maxFl * 1.55, flL * (1 + stretch * 2.6));
          flR = flR * (1 - stretch * 0.55);
        }
      }
      var L = T, R = T + w;                /* tab walls */
      var kL = K + 0.25 * lp, kR = K + 0.25 * rp; /* crown superellipse morph */
      function n(v) { return (Math.round(v * 100) / 100); }
      var p = 'M ' + n(L - flL) + ' ' + n(H);
      if (flL >= 0.1) {
        /* concave quarter up: canvas -> wall */
        p += ' C ' + n(L - flL + K * flL) + ' ' + n(H) +
             ' ' + n(L) + ' ' + n(H - flL + K * flL) +
             ' ' + n(L) + ' ' + n(H - flL);
      }
      p += ' L ' + n(L) + ' ' + n(crown);
      p += ' C ' + n(L) + ' ' + n(crown - kL * crown) + ' ' + n(L + crown - kL * crown) + ' 0 ' + n(L + crown) + ' 0';
      p += ' L ' + n(R - crown) + ' 0';
      p += ' C ' + n(R - crown + kR * crown) + ' 0 ' + n(R) + ' ' + n(crown - kR * crown) + ' ' + n(R) + ' ' + n(crown);
      p += ' L ' + n(R) + ' ' + n(H - flR);
      if (flR >= 0.1) {
        /* concave quarter down: wall -> canvas */
        p += ' C ' + n(R) + ' ' + n(H - flR + K * flR) +
             ' ' + n(R + flR - K * flR) + ' ' + n(H) +
             ' ' + n(R + flR) + ' ' + n(H);
      }
      p += ' Z';
      return p;
    }

    /* Write position AND contact progress together. Progress is a pure
       function of the position passed in, so an animated frame and a dragged
       frame produce exactly the same shape for the same x.
       Two progress pairs with different references:
       * the SHAPE's per-side progress = gap to the NEAREST contact (canvas
         boundary or neighbour edge) -- consumed by the path builder here;
       * the CSS --ed-lp/--ed-rp = gap to the canvas boundary ONLY --
         consumed by the strip-end corner caps and the dashboard header caps,
         which are edge furniture and must not shrink when the tab merely
         nears a NEIGHBOUR mid-strip. */
    function paint(strip, x, w, track, distort) {
      if (!(w > 0)) return; /* never persist a degenerate (collapsed) shape */
      var tl = track ? track.left : 0;
      var tr = track ? track.right : x + w;
      var edgeLp = Math.max(0, Math.min(1, Math.max(0, x - tl) / MORPH));
      var edgeRp = Math.max(0, Math.min(1, Math.max(0, tr - (x + w)) / MORPH));
      var pe = track && track.prevEdge !== undefined ? track.prevEdge : tl;
      var ne = track && track.nextEdge !== undefined ? track.nextEdge : tr;
      var shapeLp = Math.max(0, Math.min(1, Math.max(0, x - pe) / MORPH));
      var shapeRp = Math.max(0, Math.min(1, Math.max(0, ne - (x + w)) / MORPH));
      var paintW = w;
      var paintX = x;
      if (distort && distort.stretch > 0.001) {
        /* Width inflate without changing spring target tw; bias toward lead.
           Kept below CSS scale so the two don't double-count as rubbery. */
        var inflate = w * distort.stretch * 0.7;
        paintW = w + inflate;
        if (distort.lead > 0) paintX = x - inflate * 0.15;
        else if (distort.lead < 0) paintX = x - inflate * 0.85;
        else paintX = x - inflate * 0.5;
      }
      strip.style.setProperty('--ed-shape-x', paintX.toFixed(2) + 'px');
      strip.style.setProperty('--ed-shape-w', paintW.toFixed(2) + 'px');
      strip.style.setProperty('--ed-lp', edgeLp.toFixed(3));
      strip.style.setProperty('--ed-rp', edgeRp.toFixed(3));
      var host = strip.parentElement;
      if (host) {
        host.style.setProperty('--ed-lp', edgeLp.toFixed(3));
        host.style.setProperty('--ed-rp', edgeRp.toFixed(3));
      }
      var el = strip.querySelector(':scope > .ed-tab-shape');
      if (el) {
        var g = geo(strip);
        el.style.clipPath = 'path("' + edShapePath(g, paintW, shapeLp, shapeRp, distort) + '")';
        var sx = distort && distort.scaleX != null ? distort.scaleX : 1;
        var sy = distort && distort.scaleY != null ? distort.scaleY : 1;
        if (sx !== 1 || sy !== 1) {
          /* Stretch forward along travel; squash from the canvas join. */
          var ox = '50%';
          if (distort && distort.lead > 0) ox = '12%';
          else if (distort && distort.lead < 0) ox = '88%';
          el.style.transformOrigin = ox + ' 100%';
          el.style.transform = 'scale(' + sx.toFixed(4) + ', ' + sy.toFixed(4) + ')';
        } else {
          el.style.transform = '';
          el.style.transformOrigin = '';
        }
      }
    }

    /* Glass-only velocity stretch + settle jiggle. Returns null when idle.
       mode: 'fly' | 'jiggle' | 'blend' */
    function liquidDistort(s, mode) {
      if (!s || !isGlassTheme() || reduced()) return null;
      var stretch = 0;
      var lead = s.jiggleLead || 0;
      var crownPulse = 0;
      var scaleX = 1;
      var scaleY = 1;

      function flyStretch() {
        var avx = Math.abs(s.vx);
        var dist = Math.abs(s.tx - s.x);
        var fromVel = smoothstep(Math.min(1, avx / LIQUID_V_REF)) * LIQUID_STRETCH_MAX;
        var fromDist = smoothstep(Math.min(1, dist / LIQUID_DIST_REF)) * LIQUID_STRETCH_MAX * 0.85;
        var st = Math.max(fromVel, fromDist);
        if (avx > 0.5) lead = s.vx >= 0 ? 1 : -1;
        else if (dist > 0.5) lead = (s.tx - s.x) >= 0 ? 1 : -1;
        if (lead) s.jiggleLead = lead;
        return st;
      }

      function applyFly(st) {
        stretch = st;
        /* Softer scale so CSS scale + path inflate don't stack rubbery. */
        scaleX = 1 + stretch * 0.55;
        scaleY = 1 - stretch * 0.28;
        crownPulse = stretch * 0.06;
        s.lastStretch = stretch;
      }

      function applyJiggle() {
        /* One slow cycle — soft jelly land, not a bounce train. */
        var u = 1 - (s.jiggleT / LIQUID_JIGGLE_MS);
        var env = Math.exp(-3.6 * u);
        var wave = Math.sin(u * Math.PI * 2);
        crownPulse = LIQUID_JIGGLE_AMP * env * wave;
        scaleX = 1 + crownPulse * 0.7;
        scaleY = 1 - crownPulse * 0.85;
        s.liquidScaleY = scaleY;
        lead = s.jiggleLead || 0;
      }

      if (mode === 'fly') {
        applyFly(flyStretch());
      } else if (mode === 'jiggle' && s.jiggleT > 0) {
        applyJiggle();
      } else if (mode === 'blend' && s.blendT > 0) {
        /* Crossfade residual fly stretch into settle pulse. */
        var bu = 1 - (s.blendT / LIQUID_BLEND_MS);
        var be = smoothstep(bu);
        var residual = (s.lastStretch || 0) * (1 - be);
        applyFly(residual);
        if (s.jiggleT > 0) {
          var ju = 1 - (s.jiggleT / LIQUID_JIGGLE_MS);
          var jenv = Math.exp(-3.6 * ju);
          var jwave = Math.sin(ju * Math.PI * 2);
          var jp = LIQUID_JIGGLE_AMP * jenv * jwave * be;
          crownPulse += jp;
          scaleX += jp * 0.7;
          scaleY -= jp * 0.85;
        }
        lead = s.jiggleLead || 0;
      }

      if (stretch < 0.002 && Math.abs(crownPulse) < 0.002 &&
          Math.abs(scaleX - 1) < 0.002 && Math.abs(scaleY - 1) < 0.002) return null;
      return {
        stretch: stretch, lead: lead, crownPulse: crownPulse,
        scaleX: scaleX, scaleY: scaleY
      };
    }

    function step(strip) {
      var s = state(strip);
      if (!s) return;
      s.raf = 0;
      var dt = 1 / 60;
      var glassLiquid = isGlassTheme() && !reduced();
      var draggingLive = Boolean(strip.querySelector('.tab.dragging'));
      if (draggingLive) {
        s.jiggleT = 0;
        s.blendT = 0;
        s._wantJiggle = false;
        s.hopArmed = false;
        s.travelAccum = 0;
        s.liquidScaleY = 1;
        s.lastStretch = 0;
      }
      var ax = (-STIFF * (s.x - s.tx) - DAMP * s.vx);
      var aw = (-STIFF * (s.w - s.tw) - DAMP * s.vw);
      s.vx += ax * dt; s.x += s.vx * dt;
      s.vw += aw * dt; s.w += s.vw * dt;
      if (glassLiquid && !draggingLive && s.x !== null) {
        var origin = (s._travelOriginX != null) ? s._travelOriginX : s.x;
        s.travelAccum = Math.max(s.travelAccum || 0, Math.abs((s.tx || 0) - origin));
        if (s.travelAccum >= LIQUID_MIN_TRAVEL) s.hopArmed = true;
      }
      var nearRest = Math.abs(s.x - s.tx) < 2.5 && Math.abs(s.vx) < 40 &&
                     Math.abs(s.w - s.tw) < 2.5 && Math.abs(s.vw) < 40;
      var done = Math.abs(s.x - s.tx) < 0.3 && Math.abs(s.vx) < 2 &&
                 Math.abs(s.w - s.tw) < 0.3 && Math.abs(s.vw) < 2;
      if (done) {
        s.x = s.tx; s.w = s.tw; s.vx = 0; s.vw = 0;
      }
      /* Arm settle when entering near-rest with enough travel; blend handoff. */
      if (glassLiquid && !draggingLive && nearRest && s.jiggleT <= 0 && s.blendT <= 0 && s.hopArmed) {
        s.blendT = LIQUID_BLEND_MS;
        s.jiggleT = LIQUID_JIGGLE_MS;
        s.hopArmed = false;
        s._wantJiggle = false;
      } else if (glassLiquid && !draggingLive && !nearRest) {
        s._wantJiggle = true;
      }
      if (s.blendT > 0) {
        s.blendT = Math.max(0, s.blendT - dt * 1000);
      }
      if (s.jiggleT > 0) {
        s.jiggleT = Math.max(0, s.jiggleT - dt * 1000);
        if (s.jiggleT <= 0) { s.liquidScaleY = 1; s.lastStretch = 0; }
      }
      var distort = null;
      if (glassLiquid && !draggingLive) {
        if (s.blendT > 0) distort = liquidDistort(s, 'blend');
        else if (!done && !nearRest) distort = liquidDistort(s, 'fly');
        else if (s.jiggleT > 0) distort = liquidDistort(s, 'jiggle');
        else if (!done) distort = liquidDistort(s, 'fly');
      }
      paint(strip, s.x, s.w, s.track, distort);
      if (!done || s.jiggleT > 0 || s.blendT > 0) s.raf = requestAnimationFrame(function () { step(strip); });
    }

    /* animate=false snaps (drag frames, resize, theme/motion change, boot).
       A SELECTION change always springs, whatever the caller asked for: picking a
       tab re-renders the strip, and that re-render's own snap-sync used to land
       first and leave the spring with nothing left to travel -- so the shape
       teleported between tabs instead of visibly moving. Layout-driven syncs
       (resize, fonts, theme, drag frames) still snap. */
    function sync(strip, animate) {
      if (!strip || !strip.isConnected) return;
      var t = target(strip);
      /* Unmeasurable (hidden page / mid-reparent / zero-size): apply NO chrome
         and write NO geometry -- a half-dressed strip (class on, vars dead) is
         exactly the failure the shipped rev exhibited. Retry ownership sits
         with edEnrolStrips' per-strip ResizeObserver and the body
         MutationObserver: the next measurable frame re-runs the owning
         fitter, whose tail re-syncs us. */
      if (!t) return;
      ensure(strip);
      var s = state(strip);
      if (s) s.geo = null; /* sync = boot/resize/theme/selection: re-read tokens
                              and the shape box here so per-frame paint() never
                              touches computed styles */
      var activeEl = strip.querySelector('.tab.active');
      var activeKey = activeEl ? (activeEl.getAttribute('data-file') || (activeEl.textContent || '').trim()) : null;
      var selectionChanged = (s.lastActive !== undefined && s.lastActive !== activeKey);
      if (selectionChanged) animate = true;
      s.lastActive = activeKey;
      /* drag is 1:1 by canon -- NO independent easing while a reorder gesture
         is live. Without this, grabbing a non-active tab flipped lastActive
         and SPRUNG the plate across (~12 frames); the carried tab paints
         nothing, so the tab underneath showed through the whole flight, and
         sub-0.5px moves fed the spring-preservation guard below, holding the
         hole open for slow drags. Snap instead: the plate must sit under the
         grabbed tab in the same frame the gesture activates. */
      var draggingLive = Boolean(strip.querySelector('.tab.dragging'));
      if (draggingLive) animate = false;
      /* retro is DISCRETE by design: the surface jumps between tabs like a
         character-cell cursor (the bake-off flourishes supply the motion);
         a smooth spring slide reads as the wrong decade there */
      if (animate && /^retro/.test(document.documentElement.getAttribute('data-theme') || '')) animate = false;
      var track = { left: t.trackLeft, right: t.trackRight, prevEdge: t.prevEdge, nextEdge: t.nextEdge };
      if (!s) { paint(strip, t.x, t.w, track); return; }
      var springInFlight = Boolean(s.raf);
      var previousTx = s.tx, previousTw = s.tw;
      s.tx = t.x; s.tw = t.w; s.track = track;
      if (!animate || reduced() || s.x === null) {
        /* A layout-driven snap must NOT kill an in-flight selection spring
           whose target box is unchanged: selecting a tab re-renders the strip
           and the fitter's second scheduled pass lands a snap-sync AFTER
           lastActive was consumed, which used to cancel the spring one frame
           in -- the shape teleported between tabs (the rev-13 lesson,
           regressed via the double-pass; caught by the frame-step harness). */
        if (springInFlight && !reduced() && s.x !== null && !draggingLive &&
            Math.abs(previousTx - t.x) < 0.5 && Math.abs(previousTw - t.w) < 0.5) {
          return;
        }
        if (s.raf) { cancelAnimationFrame(s.raf); s.raf = 0; }
        s.x = t.x; s.w = t.w; s.vx = 0; s.vw = 0;
        s.jiggleT = 0; s.blendT = 0; s._wantJiggle = false; s.liquidScaleY = 1;
        s.hopArmed = false; s.travelAccum = 0; s.lastStretch = 0;
        paint(strip, s.x, s.w, s.track, null);
        return;
      }
      /* New selection spring: mark travel origin so short hops skip settle. */
      if (selectionChanged || s._travelOriginX == null) {
        s._travelOriginX = s.x;
        s.travelAccum = 0;
        s.hopArmed = false;
        s.blendT = 0;
        s.jiggleT = 0;
      }
      if (!s.raf) s.raf = requestAnimationFrame(function () { step(strip); });
    }

    function syncAll(animate) {
      document.querySelectorAll('.editor-tabs, .dashboard-tabs').forEach(function (strip) { sync(strip, animate); });
    }

    /* pointer AND keyboard selection produce the same transition */
    document.addEventListener('click', function (e) {
      var tab = e.target && e.target.closest ? e.target.closest('.editor-tabs .tab, .dashboard-tabs .tab') : null;
      if (!tab) return;
      var strip = tab.closest('.editor-tabs, .dashboard-tabs');
      setTimeout(function () { sync(strip, true); }, 0);
    }, true);
    document.addEventListener('keyup', function (e) {
      if (e.key !== 'Enter' && e.key !== ' ' && e.key.indexOf('Arrow') !== 0) return;
      var tab = e.target && e.target.closest ? e.target.closest('.editor-tabs .tab, .dashboard-tabs .tab') : null;
      if (!tab) return;
      sync(tab.closest('.editor-tabs, .dashboard-tabs'), true);
    }, true);
    /* (the old dragover snap hook is gone: tab reorder is pointer-capture
       driven and part 25 calls sync(strip, false) itself on every move) */
    window.addEventListener('resize', function () { syncAll(false); });
    document.addEventListener('pm6:theme-changed', function () { syncAll(false); });
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(function () { syncAll(false); }).catch(function () {});
    }

    return { sync: sync, syncAll: syncAll };
  })();
  window.PM6_EDTAB_SHAPE = EDSHAPE;

  /* ---------- retro tab motion (RETROMOTION) -----------------------------
     The three concepts (phosphor cursor / CRT redraw / DOS inversion) all
     shipped: every selection click rolls a different one from a shuffle
     bag (fair rotation, no immediate repeats). Reorder gestures ALWAYS
     use the DOS dashed cut-out wireframe -- selection rotation does not
     affect drag. Live ONLY when the active theme starts with "retro". All
     visuals live in pm-retro-* classes (10x-pm6-css-global); this IIFE
     only adds/removes them. It rides the SAME capture click wiring EDSHAPE
     uses, never stops propagation, and never touches .ed-tab-shape or the
     --ed-* variables: the silhouette snaps untouched beneath. Part 25 asks
     beginDrag() which always returns 'dos'; the dos gesture quantizes
     the glide to 8px character cells there. */
  var RETROMOTION = (function () {
    var PHOS_DITHER_MS = 240;  /* step 1 (dither) -> step 2 (solid hold) */
    var PHOS_HOLD_MS = 700;    /* 650ms solid-block fade + removal slack */
    var PHOS_GLOW_MS = 720;    /* 650ms afterglow fade + removal slack */
    var CRT_IN_MS = 340;       /* 300ms 6-step wipe + slack */
    var CRT_HOLD_MS = 540;     /* 500ms scanline-block fade + slack */
    var CRT_ROLL_MS = 200;     /* 170ms drop roll + slack */
    var DOS_BLINK_MS = 620;    /* 600ms double inversion blink + slack */
    var DOS_DROP_MS = 320;     /* 280ms single drop blink + slack */
    var MODES = ['phosphor', 'crt', 'dos'];

    function reduced() {       /* same gate EDSHAPE uses */
      if (document.documentElement.getAttribute('data-motion') === 'reduced') return true;
      return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    }
    function retroOn() {
      return (document.documentElement.getAttribute('data-theme') || '').indexOf('retro') === 0;
    }
    /* User decision: all three concepts stay, rotating randomly per click.
       A shuffle bag guarantees fair rotation; the no-immediate-repeat guard
       keeps back-to-back clicks from ever feeling stuck. */
    var bag = [], lastMode = null;
    function roll() {
      if (!bag.length) {
        bag = MODES.slice();
        for (var i = bag.length - 1; i > 0; i--) {
          var j = Math.floor(Math.random() * (i + 1));
          var t = bag[i]; bag[i] = bag[j]; bag[j] = t;
        }
        if (bag[0] === lastMode && bag.length > 1) { bag.push(bag.shift()); }
      }
      lastMode = bag.shift();
      return lastMode;
    }
    function pulse(el, cls, ms) {
      if (!el) return;
      el.classList.remove(cls);
      void el.offsetWidth;     /* restart the animation on rapid re-triggers */
      el.classList.add(cls);
      setTimeout(function () { el.classList.remove(cls); }, ms);
    }
    function findByKey(strip, key) {
      if (!key) return null;
      var tabs = strip.querySelectorAll('.tab');
      for (var i = 0; i < tabs.length; i++) {
        if (tabs[i].getAttribute('data-file') === key) return tabs[i];
      }
      return null;
    }

    /* SELECTION CHANGE -- at capture time .active still marks the OUTGOING
       tab, so both ends are keyed BEFORE the app's own handlers (and any
       model re-render) run; the timeout then re-resolves live nodes. */
    document.addEventListener('click', function (e) {
      var tab = e.target && e.target.closest ? e.target.closest('.editor-tabs .tab, .dashboard-tabs .tab') : null;
      if (!tab || !retroOn() || reduced()) return;
      var strip = tab.closest('.editor-tabs, .dashboard-tabs');
      var out = strip ? strip.querySelector('.tab.active') : null;
      if (!out || out === tab) return;       /* not a selection change */
      var outKey = out.getAttribute('data-file');
      var stripSel = strip;
      setTimeout(function () {               /* after the app re-rendered */
        var s = stripSel.isConnected ? stripSel : null;
        if (!s) return;
        var act = s.querySelector('.tab.active');
        var prev = findByKey(s, outKey);
        if (!act || act === prev) return;    /* selection did not move */
        var m = roll();
        if (m === 'phosphor') {
          pulse(act, 'pm-retro-phos-in', PHOS_DITHER_MS);
          setTimeout(function () {
            if (act.isConnected && act.classList.contains('active')) pulse(act, 'pm-retro-phos-hold', PHOS_HOLD_MS);
          }, PHOS_DITHER_MS);
          if (prev) pulse(prev, 'pm-retro-phos-glow', PHOS_GLOW_MS);
        } else if (m === 'crt') {
          pulse(act, 'pm-retro-crt-in', CRT_IN_MS);
          setTimeout(function () {
            if (act.isConnected && act.classList.contains('active')) pulse(act, 'pm-retro-crt-hold', CRT_HOLD_MS);
          }, CRT_IN_MS);
        } else {
          pulse(act, 'pm-retro-dos-blink', DOS_BLINK_MS);
        }
      }, 0);
    }, true);

    /* REORDER -- part 25 asks for a gesture mode at its drag threshold.
       Drag ALWAYS uses the DOS dashed cut-out (pm-retro-drag-dos) and
       8px character-cell quantization; only selection clicks rotate. */
    var gestureMode = null, gestureTab = null;
    function beginDrag(tab) {
      if (!retroOn() || reduced()) { gestureMode = null; gestureTab = null; return null; }
      gestureMode = 'dos';
      gestureTab = tab;
      if (tab) tab.classList.add('pm-retro-drag-dos');
      return gestureMode;
    }
    /* This boot-time window listener registers BEFORE part 25's per-gesture
       pointerup listener, so at call time .dragging is still on the tab and
       the settle has not started. Drop cues use composed properties
       (translate / background) that never fight the inline settle glide. */
    window.addEventListener('pointerup', function () {
      if (!gestureTab) return;
      var drag = gestureTab.classList.contains('dragging') ? gestureTab : null;
      var m = gestureMode, t = gestureTab;
      gestureMode = null; gestureTab = null;
      if (drag && retroOn() && !reduced()) {
        if (m === 'crt') pulse(drag, 'pm-retro-crt-roll', CRT_ROLL_MS);
        else if (m === 'dos') pulse(drag, 'pm-retro-dos-drop', DOS_DROP_MS);
      }
      /* clear the carried-tab look after the settle finishes */
      setTimeout(function () {
        t.classList.remove('pm-retro-drag-phos', 'pm-retro-drag-crt', 'pm-retro-drag-dos');
      }, 600);
    }, true);

    return { beginDrag: beginDrag };
  })();
  window.PM6_RETRO_MOTION = RETROMOTION;

  /* ---------- shared tab-strip metrics -----------------------------------
     `.editor-tabs` reserves room on its right for the absolutely-pinned
     `.pane-tabbar-actions` cluster. That reserve was a hard-coded 28px, which
     stopped being true once anything else joined the cluster, so measure it. */
  /* True content-extent overflow test. scrollWidth CANNOT express "content
     reached into the reserved right padding": for non-overflowing content
     scrollWidth === clientWidth by definition, so subtracting the reserve
     from clientWidth made the comparison ALWAYS true and collapsed every
     tab. Measure the right edge of the last in-flow child instead and
     compare it against the content-box limit (strip width minus the
     reserved actions/kebab lane). */
  function edStripContentOverflows(strip) {
    var reserve = parseFloat(getComputedStyle(strip).paddingRight) || 0;
    var rect = strip.getBoundingClientRect();
    var limit = rect.left + strip.clientWidth - reserve;
    var kids = strip.children;
    var right = -Infinity;
    for (var i = 0; i < kids.length; i++) {
      var kid = kids[i];
      if (!kid.classList || kid.classList.contains('pane-tabbar-actions') ||
          kid.classList.contains('ed-tab-shape')) continue;
      if (kid.style.display === 'none') continue;
      var edge = kid.getBoundingClientRect().right;
      if (edge > right) right = edge;
    }
    return right > limit + 1;
  }

  function edMeasureActions(strip) {
    if (!strip) return;
    var actions = strip.querySelector('.pane-tabbar-actions');
    if (!actions) return;
    /* Reserve = distance from the cluster's LEFT edge to the strip's RIGHT
       edge (+8 gap), not the cluster's width alone: the cluster is pinned
       with a right offset, so the reserve now covers that offset too and the
       chip can never underlap right-edge chrome. */
    var sr = strip.getBoundingClientRect(), ar = actions.getBoundingClientRect();
    var w = ar.width ? Math.max(44, Math.ceil(sr.right - ar.left) + 8) : 44; /* floor 44: the kebab column (right:2, 16px wide) + grip live OUTSIDE the actions span now, so an empty span must still reserve their lane */
    strip.style.setProperty('--pm6-ed-actions-w', w + 'px');
  }

  /* ---------- generic per-strip overflow fitter ---------------------------
     Panes 1 and 2 keep their own model-aware fitters (they promote a hidden
     tab into the bar by swapping model entries). Every OTHER strip -- Home
     panels 3 and 4, and any strip added later -- is served by this one, which
     treats the DOM as the model. */
  function edGenericIsManaged(strip) {
    return !!(strip.closest('#editorPane1') || strip.closest('#editorPane2'));
  }

  function edGenericCloseMenu() {
    var menu = document.getElementById('pm-ed-generic-overflow-menu');
    if (menu) { menu.removeAttribute('id'); edSproutClose(menu); }
    document.querySelectorAll('.editor-tabs .pm-ed-overflow.active').forEach(function (c) { c.classList.remove('active'); });
  }

  function edGenericOpenMenu(strip, chip) {
    if (document.getElementById('pm-ed-generic-overflow-menu')) { edGenericCloseMenu(); return; }
    var hidden = strip._pmEdHidden || [];
    if (!hidden.length) return;
    var menu = document.createElement('div');
    menu.id = 'pm-ed-generic-overflow-menu';
    menu.className = 'pm-ed-overflow-menu pm-sprout';
    hidden.forEach(function (tab) {
      var row = document.createElement('button');
      row.type = 'button';
      var label = document.createElement('span');
      label.className = 'pm-ed-overflow-label';
      label.textContent = (tab.getAttribute('data-file') || tab.textContent || '').split('/').pop();
      label.title = tab.getAttribute('data-file') || '';
      row.appendChild(label);
      row.onclick = function (ev) {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        edGenericCloseMenu();
        /* promote: move the hidden tab in front of the last visible one, then
           activate it and refit */
        var visible = Array.prototype.filter.call(strip.querySelectorAll('.tab'), function (t) { return t.style.display !== 'none'; });
        var anchor = visible[visible.length - 1] || strip.querySelector('.pane-tabbar-actions');
        if (anchor) strip.insertBefore(tab, anchor);
        strip.querySelectorAll('.tab').forEach(function (t) { t.classList.remove('active'); });
        tab.style.display = '';
        tab.classList.add('active');
        var pane = strip.closest('.editor-pane');
        var prefix = pane && pane.getAttribute('data-pm-home-editor-prefix');
        var file = tab.getAttribute('data-file');
        if (prefix && file && typeof window.PM6_RENDER_FILE === 'function') {
          try { window.PM6_RENDER_FILE(file, prefix); } catch (e) {}
        }
        edFitStrip(strip);
      };
      menu.appendChild(row);
    });
    document.body.appendChild(menu);
    var r = chip.getBoundingClientRect();
    menu.style.left = Math.max(8, Math.min(r.left, window.innerWidth - menu.offsetWidth - 8)) + 'px';
    menu.style.top = (r.bottom + 4) + 'px';
    chip.classList.add('active');
    window.PM6_SPROUT.open(menu, null, chip, { display: false });
    setTimeout(function () {
      document.addEventListener('click', function once(ev) {
        if (menu.contains(ev.target) || (ev.target.closest && ev.target.closest('.pm-ed-overflow'))) return;
        document.removeEventListener('click', once, true);
        edGenericCloseMenu();
      }, true);
    }, 0);
  }

  /* Editor tabs were pointer-only: rendered as bare <span> with no tabIndex, so
     they could not be reached, let alone activated, from the keyboard. Give every
     tab the roving-tab semantics its role implies. */
  function edMakeTabsFocusable(strip) {
    strip.querySelectorAll('.tab').forEach(function (tab) {
      if (!tab.hasAttribute('role')) tab.setAttribute('role', 'tab');
      if (!tab.hasAttribute('tabindex')) tab.setAttribute('tabindex', '0');
      tab.setAttribute('aria-selected', tab.classList.contains('active') ? 'true' : 'false');
    });
  }

  function edFitStrip(strip) {
    if (!strip) return;
    edMeasureActions(strip);
    edMakeTabsFocusable(strip);
    if (edGenericIsManaged(strip)) {
      /* keep the model-aware fitters authoritative for panes 1 and 2 */
      if (strip.closest('#editorPane1')) edScheduleFit();
      else ed2ScheduleFit();
      return;
    }
    edReassertOrder(strip); /* DOM-owned strips re-apply persisted drag order */
    /* chip reuse via display toggles: see edFitOverflow for why */
    var chip = strip.querySelector('.pm-ed-overflow');
    /* keep the chip immediately left of the actions cluster: a drag-reorder
       insert can land a tab to the chip's right. Positional guard = zero
       mutations in steady state, so no observer ping-pong. */
    var actionsEl = strip.querySelector('.pane-tabbar-actions');
    if (chip && actionsEl && chip.nextElementSibling !== actionsEl) strip.insertBefore(chip, actionsEl);
    if (chip) chip.style.display = 'none';
    strip._pmEdHidden = [];
    var all = Array.prototype.slice.call(strip.querySelectorAll('.tab'));
    all.forEach(function (t) { t.style.display = ''; });
    if (!strip.clientWidth) return; /* not laid out yet — refit fires on resize */
    var guard = all.length + 1;
    while (edStripContentOverflows(strip) && guard-- > 0) {
      var visible = all.filter(function (t) { return t.style.display !== 'none'; });
      if (visible.length <= 1) break;
      var pick = null;
      for (var i = visible.length - 1; i >= 0; i--) {
        if (visible[i].classList.contains('active')) continue; /* active always stays */
        pick = visible[i];
        break;
      }
      if (!pick) break;
      pick.style.display = 'none';
      strip._pmEdHidden.unshift(pick);
      if (!chip) {
        chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'pm-ed-overflow';
        chip.title = 'Collapsed editor tabs';
        chip.onclick = function (ev) { if (ev) ev.stopPropagation(); edGenericOpenMenu(strip, chip); };
        strip.insertBefore(chip, strip.querySelector('.pane-tabbar-actions'));
      }
      chip.style.display = '';
      var labelG = '+' + strip._pmEdHidden.length + ' more';
      if (chip.textContent !== labelG) chip.textContent = labelG;
    }
    if (chip && !strip._pmEdHidden.length) chip.style.display = 'none';
    if (window.PM6_EDTAB_SHAPE) window.PM6_EDTAB_SHAPE.sync(strip, false);
  }
  window.PM6_FIT_EDITOR_TABS = edFitStrip;

  /* Identity key for a tab in a strip whose order lives in the DOM: the file
     path when there is one, else the trimmed label text. Must be computed the
     same way at persist time and at reassert time. */
  function edTabKey(tab) {
    return tab.getAttribute('data-file') || (tab.textContent || '').replace(/\s+/g, ' ').trim();
  }

  /* Re-apply a strip's persisted drag order (strip._pmEdOrder) to its DOM.
     Unknown tabs (opened after the last drag) keep their DOM position at the
     end of the known run. Touches the DOM only when the order differs, so
     steady-state fits stay mutation-free. */
  function edReassertOrder(strip) {
    var order = strip._pmEdOrder;
    if (!order || order.length < 2) return;
    var tabs = Array.prototype.slice.call(strip.querySelectorAll('.tab'));
    if (tabs.length < 2) return;
    var known = [], unknown = [];
    tabs.forEach(function (t) {
      (order.indexOf(edTabKey(t)) === -1 ? unknown : known).push(t);
    });
    known.sort(function (a, b) { return order.indexOf(edTabKey(a)) - order.indexOf(edTabKey(b)); });
    var seq = known.concat(unknown);
    var differs = false;
    for (var i = 0; i < tabs.length; i++) { if (seq[i] !== tabs[i]) { differs = true; break; } }
    if (!differs) return;
    /* anchor on the chip when present: after a drag lands a tab past the chip,
       the last tab's nextSibling is the actions cluster, and re-inserting the
       run there would leave the chip stranded mid-run */
    var ref = strip.querySelector('.pm-ed-overflow') || tabs[tabs.length - 1].nextSibling;
    seq.forEach(function (t) { strip.insertBefore(t, ref); });
  }

  /* Write a strip's DOM order back into the model that owns it, so a later
     re-render does not undo a drag-reorder. Pane 1's order lives in
     S.files.openTabs; every other strip owns its order in the DOM, so persist
     it on the strip and let the fitters reassert it after any re-render. The
     pm6:ed-tab-order event lets the Home overlay mirror the order into its
     own per-panel model (buffer_ids) for panes 3/4. */
  function edPersistTabOrder(strip) {
    if (!strip) return;
    if (strip.closest('#editorPane1')) {
      var st = edState();
      var order = Array.prototype.map.call(strip.querySelectorAll('.tab[data-file]'), function (t) {
        return t.getAttribute('data-file');
      }).filter(function (p) { return st.openTabs.indexOf(p) !== -1; });
      st.openTabs.forEach(function (p) { if (order.indexOf(p) === -1) order.push(p); });
      st.openTabs.length = 0;
      order.forEach(function (p) { st.openTabs.push(p); });
      var active = strip.querySelector('.tab.active[data-file]');
      if (active) st.activeTab = active.getAttribute('data-file');
    } else {
      strip._pmEdOrder = Array.prototype.map.call(strip.querySelectorAll('.tab'), edTabKey);
      var pane = strip.closest('.editor-pane');
      if (pane && pane.id) {
        try {
          document.dispatchEvent(new CustomEvent('pm6:ed-tab-order', {
            detail: { pane_id: pane.id, order: strip._pmEdOrder.slice() }
          }));
        } catch (e) {}
      }
    }
    edFitStrip(strip);
  }
  window.PM6_PERSIST_TAB_ORDER = edPersistTabOrder;

  /* Enrol every strip that exists now, and any that appears later. */
  var edStripObserved = typeof WeakSet === 'function' ? new WeakSet() : null;
  function edEnrolStrips() {
    document.querySelectorAll('.editor-tabs').forEach(function (strip) {
      if (edStripObserved && edStripObserved.has(strip)) return;
      if (edStripObserved) edStripObserved.add(strip);
      if (typeof ResizeObserver !== 'undefined') {
        try { new ResizeObserver(function () { edFitStrip(strip); }).observe(strip); } catch (e) {}
      }
      /* childList companion to the RO: adding or closing a TAB does not
         change the strip's own box, so the RO never fires and the overflow
         chip goes stale until the next resize. Watch the strip's children for
         tab adds/removes and refit. Chip (.pm-ed-overflow) reseats are
         ignored -- they are fitter OUTPUT, and reacting to them would
         ping-pong; ditto anything mid-drag (the drag's own inserts). */
      if (typeof MutationObserver === 'function') {
        try {
          new MutationObserver(function (records) {
            if (strip.querySelector('.tab.dragging')) return;
            var hit = false;
            for (var ri = 0; ri < records.length && !hit; ri++) {
              var lists = [records[ri].addedNodes, records[ri].removedNodes];
              for (var li = 0; li < 2 && !hit; li++) {
                for (var ni = 0; ni < lists[li].length; ni++) {
                  var n = lists[li][ni];
                  if (n && n.nodeType === 1 && n.classList && n.classList.contains('tab')) { hit = true; break; }
                }
              }
            }
            if (!hit) return;
            /* mirror edFitStrip's managed dispatch; the pane 1/2 schedulers
               already rAF-coalesce, generic strips get a per-strip flag */
            if (strip.closest('#editorPane1')) { edScheduleFit(); return; }
            if (strip.closest('#editorPane2')) { ed2ScheduleFit(); return; }
            if (strip._pmEdMoQueued) return;
            strip._pmEdMoQueued = true;
            var runMo = function () { strip._pmEdMoQueued = false; edFitStrip(strip); };
            if (document.hidden) { setTimeout(runMo, 50); return; }
            requestAnimationFrame(runMo);
          }).observe(strip, { childList: true });
        } catch (e) {}
      }
      edFitStrip(strip);
    });
    edEnrolDashStrips();
  }

  /* Dashboard strips adopt the same silhouette but NOT the editor's
     overflow fitter: three fixed tabs never overflow, and edFitStrip's
     model bookkeeping (hidden-tab promotion, +N chip) has nothing to do
     here. Enrolment = ARIA tab semantics + a resize re-sync + first sync.
     Called from edEnrolStrips' tail, so the body MutationObserver and the
     boot timeouts that already re-run enrolment cover these strips too. */
  var edDashStripObserved = typeof WeakSet === 'function' ? new WeakSet() : null;
  function edEnrolDashStrips() {
    document.querySelectorAll('.dashboard-tabs').forEach(function (strip) {
      if (edDashStripObserved && edDashStripObserved.has(strip)) return;
      if (edDashStripObserved) edDashStripObserved.add(strip);
      strip.querySelectorAll('.tab').forEach(function (t) {
        t.setAttribute('role', 'tab');
        t.setAttribute('tabindex', '0');
        t.setAttribute('aria-selected', t.classList.contains('active') ? 'true' : 'false');
      });
      if (typeof ResizeObserver !== 'undefined') {
        try { new ResizeObserver(function () { EDSHAPE.sync(strip, false); }).observe(strip); } catch (e) {}
      }
      EDSHAPE.sync(strip, false);
    });
  }
  window.PM6_ENROL_EDITOR_TABS = edEnrolStrips;

  document.addEventListener('keydown', function (e) {
    var tab = e.target && e.target.closest ? e.target.closest('.editor-tabs .tab') : null;
    if (!tab) return;
    if (e.key === 'Enter' || e.key === ' ' || e.key === 'Spacebar') {
      e.preventDefault();
      tab.click();
      return;
    }
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight' && e.key !== 'Home' && e.key !== 'End') return;
    var strip = tab.closest('.editor-tabs');
    var vis = Array.prototype.filter.call(strip.querySelectorAll('.tab'), function (t) { return t.style.display !== 'none'; });
    var i = vis.indexOf(tab);
    if (i === -1) return;
    e.preventDefault();
    var next = e.key === 'Home' ? 0
      : e.key === 'End' ? vis.length - 1
      : e.key === 'ArrowLeft' ? Math.max(0, i - 1)
      : Math.min(vis.length - 1, i + 1);
    if (vis[next]) { vis[next].focus(); vis[next].click(); }
  }, true);

  function initEditorTabs() {
    edEnsureSeed();
    renderEditorTabs();
    document.addEventListener('click', edDelegatedClose, true);
    var strip = edStrip();
    if (strip && typeof ResizeObserver !== 'undefined') {
      try {
        new ResizeObserver(function () { edMeasureActions(strip); edScheduleFit(); }).observe(strip);
      } catch (e) {}
    }
    window.addEventListener('resize', edScheduleFit);
    /* pane 2 overflow: observe its strip (parity with pane 1 — same target,
       same fit-on-resize contract). */
    var strip2 = ed2Strip();
    if (strip2 && typeof ResizeObserver !== 'undefined') {
      try {
        new ResizeObserver(function () { edMeasureActions(strip2); ed2ScheduleFit(); }).observe(strip2);
      } catch (e) {}
    }
    window.addEventListener('resize', ed2ScheduleFit);
    window.addEventListener('resize', edEnrolStrips);
    /* strips created later (Home panels 3/4, browser tabs) enrol themselves */
    if (typeof MutationObserver === 'function') {
      try {
        new MutationObserver(function (records) {
          var needsEnrollment = records.some(function (record) {
            return Array.prototype.some.call(record.addedNodes || [], function (node) {
              return node && node.nodeType === 1 && ((node.matches && node.matches('.editor-tabs,.dashboard-tabs')) || (node.querySelector && node.querySelector('.editor-tabs,.dashboard-tabs')));
            });
          });
          if (needsEnrollment) edEnrolStrips();
        }).observe(document.body, { childList: true, subtree: true });
      } catch (e) {}
    }
    /* initial fit once layout settles */
    setTimeout(function () { try { ed2FitOverflow(); } catch (e) {} edEnrolStrips(); }, 0);
    setTimeout(edEnrolStrips, 600);
  }

  /* ==========================================================
     Widget catalog renderers (8 entries)
     ========================================================== */
  function lane(nameTxt, cls, width, val) {
    return '<div class="pm6-dash-lane"><span class="pm6-dash-lane-name">' + nameTxt +
      '</span><span class="pm6-dash-bar"><span class="pm6-dash-bar-fill ' + cls + '" style="width:' + width + '%;"></span></span>' +
      '<span class="pm6-dash-lane-val">' + val + '</span></div>';
  }
  function row(mainTxt, chipCls, chipTxt, t) {
    return '<div class="pm6-dash-row"><span class="pm6-dash-row-main">' + mainTxt +
      '</span><span class="pm6-dash-chip ' + chipCls + '">' + chipTxt + '</span><span class="pm6-dash-row-t">' + t + '</span></div>';
  }
  function spark(pointsArr, tall) {
    var H = tall ? 44 : 34, W = 120, n = pointsArr.length;
    var pts = pointsArr.map(function (v, i) {
      return Math.round(i * (W / (n - 1))) + ',' + Math.round(H - 4 - v * (H - 8));
    }).join(' ');
    return '<svg class="pm6-dash-spark' + (tall ? ' pm6-dash-spark--tall' : '') + '" viewBox="0 0 120 ' + H +
      '" preserveAspectRatio="none" aria-hidden="true"><polyline class="pm6-dash-spark-fill" points="' + pts + ' 120,' + H + ' 0,' + H +
      '"></polyline><polyline class="pm6-dash-spark-line" points="' + pts + '"></polyline></svg>';
  }
  function donut(pct, big, small) {
    var Cc = 119.4, off = Math.round(Cc * (1 - pct / 100) * 10) / 10;
    return '<div class="pm6-dash-donut-row"><svg viewBox="0 0 48 48" class="pm6-dash-donut" aria-hidden="true">' +
      '<circle class="pm6-dash-ring-track" cx="24" cy="24" r="19"></circle>' +
      '<circle class="pm6-dash-ring-val" cx="24" cy="24" r="19" stroke-dasharray="' + Cc + '" stroke-dashoffset="' + off + '"></circle></svg>' +
      '<div class="pm6-dash-donut-meta"><b>' + big + '</b><small>' + small + '</small></div></div>';
  }
  function rnd(n, lo, hi) {
    var out = [];
    for (var i = 0; i < n; i++) out.push(lo + Math.random() * (hi - lo));
    return out;
  }

  var CATALOG = {
    quota_summary: { title: 'Quota summary', icon: 'scales', w: 2, h: 1, body: function () {
      return lane('Claude &middot; Pro &middot; 5h', 'is-warn', D.usagePct, D.usagePct + '%') +
             lane('Claude &middot; 7d', '', 41, '41%') +
             lane('Codex &middot; plan &middot; 5h', '', 64, '64%') +
             lane('Cursor &middot; inferred', '', 52, 'est.');
    } },
    analytics_chart: { title: 'Usage analytics', icon: 'wave', w: 2, h: 2, body: function () {
      return spark(rnd(12, 0.15, 0.95), true) +
        '<div class="pm6-dash-metric-sub">tokens/hour &middot; peak 92k &middot; cache-read 31% (measured)</div>' +
        lane('input', '', 58, '58%') + lane('output', 'is-run', 22, '22%') + lane('cache write', 'is-done', 9, '9%');
    } },
    budget_donuts: { title: 'Budget donuts', icon: 'swirl', w: 2, h: 2, body: function () {
      return donut(62, '$8.12', 'Claude &middot; of $13 cycle') +
             donut(36, '$2.90', 'Codex API &middot; of $8 cycle') +
        '<div class="pm6-dash-metric-sub">cost attributed to effective_account_id &middot; jared@main</div>';
    } },
    tool_usage: { title: 'Tool usage', icon: 'toolbox', w: 2, h: 2, body: function () {
      return row('run_shell_command &middot; 412 calls', 'pm6-dash-chip--pass', 'p50 0.4s', '0.2% err') +
             row('apply_patch &middot; 168 calls', 'pm6-dash-chip--pass', 'p50 0.7s', '0.6% err') +
             row('web_search &middot; 54 calls', 'pm6-dash-chip--run', 'p95 2.8s', '1.1% err') +
             row('index_lookup &middot; 913 calls', 'pm6-dash-chip--pass', 'index_used 88%', '0% err');
    } },
    multi_account: { title: 'Accounts &amp; pressure', icon: 'masks', w: 2, h: 2, body: function () {
      return row('jared@main &middot; active + effective', 'pm6-dash-chip--pass', 'healthy', 'now') +
             row('jared@backup &middot; cooldown', 'pm6-dash-chip--warn', 'pressure: high', '00:41') +
             row('team-bot &middot; last seen 2d', 'pm6-dash-chip--warn', 'Stale', '2d') +
        '<div class="pm6-dash-metric-sub">1 switch this run &mdash; reason: rate_limit_pressure</div>';
    } },
    lane_health: { title: 'Lane health', icon: 'layers', w: 2, h: 1, body: function () {
      return row('lane-b worktree &middot; wt/lane-b-api', 'pm6-dash-chip--pass', 'clean', 'now') +
             row('lane-c worktree &middot; wt/lane-c-web', 'pm6-dash-chip--run', 'building', 'now') +
             row('n-19 recovery &middot; safe-point retry', 'pm6-dash-chip--warn', 'degraded', 't+85');
    } },
    approval_queue: { title: 'Approval queue', icon: 'clipboard', w: 2, h: 1, body: function () {
      if (D.gateOpen) {
        return row('Run #47 &middot; publish package: image-processing', 'pm6-dash-chip--gate', 'gate', 'n-13') +
          '<div class="pm6-dash-orch-foot"><button class="pm6-dash-btn pm6-dash-btn--primary" data-demo-action="dash.gate.approve">Approve</button>' +
          '<button class="pm6-dash-btn" data-demo-action="dash.gate.details">View details</button></div>';
      }
      return '<div class="pm6-dash-empty">No data yet &mdash; approvals appear when a run hits a gate.</div>';
    } },
    worktree_state: { title: 'Worktree state', icon: 'branch', w: 2, h: 1, body: function () {
      return row('wt/lane-b-api &middot; Orch: lane-b', 'pm6-dash-chip--pass', 'clean', '38m') +
             row('wt/import-url &middot; Thread: Import from URL', 'pm6-dash-chip--run', 'dirty', '2h') +
             row('wt/hotfix-nav &middot; Manual', 'pm6-dash-chip--warn', 'Stale', '9d');
    } }
  };

  function widgetShell(kind, def) {
    return '<header class="pm6-dash-card-head">' +
      '<span class="pm6-dash-drag" data-pm6-dash="drag" title="Drag to reorder" aria-label="Drag to reorder widget"></span>' +
      '<span class="pm6-ico pm6-dash-card-ico pm-hover-icon" data-pm6-icon="' + def.icon + '"></span>' +
      '<h3 class="pm6-dash-card-title">' + def.title + '</h3>' +
      '<button class="pm6-dash-iconbtn" data-pm6-dash="gear" title="Widget settings: time window, filter"><span class="pm6-ico" data-pm6-icon="gear"></span></button>' +
      '<button class="pm6-dash-iconbtn" data-pm6-dash="remove" title="Remove widget">&#10005;</button>' +
      '</header>' +
      '<div class="pm6-dash-card-body" data-widget-body>' + def.body() + '</div>' +
      '<span class="pm6-dash-resize" data-pm6-dash="resize" title="Drag to resize (snaps to grid)"></span>';
  }

  /* engine catalog kind <-> local catalog kind (engine adds arrive via dash.widget) */
  var ENGINE_KINDS = {
    'widget-quota-summary': 'quota_summary',
    'widget-approval-queue': 'approval_queue',
    'widget-account-pressure': 'multi_account',
    'widget-worktree-state': 'worktree_state'
  };

  function addWidget(kind, quiet) {
    var def = CATALOG[kind];
    if (!def) { say('That widget is not in the catalog yet (demo_scope).'); return; }
    if (D.added[kind]) { if (!quiet) say('Already on the grid (already_done) — remove it first to re-add.'); return; }
    var host = document.getElementById('dashGridMain');
    if (!host) return;
    var card = document.createElement('article');
    card.className = 'pm6-dash-card pm-sheen';
    card.setAttribute('data-widget-kind', kind);
    card.setAttribute('data-widget-id', 'pm6-dash-' + kind.replace(/[._]/g, '-'));
    card.style.setProperty('--dw', def.w);
    card.style.setProperty('--dh', def.h);
    card.style.setProperty('--i', 0);
    card.innerHTML = widgetShell(kind, def);
    host.appendChild(card);
    injectIcons(card);
    D.added[kind] = true;
    var item = $('.pm6-dash-catalog-item[data-demo-action="dash.add.' + kind + '"]');
    if (item) item.classList.add('pm6-is-added');
    closeCatalog();
    goSubtab('Main');
    card.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    if (!quiet) say('"' + def.title.replace(/&amp;/g, '&') + '" added to the Main grid.');
  }

  function refreshKind(kind) {
    $$('.pm6-dash-card[data-widget-kind="' + kind + '"]').forEach(function (card) {
      var def = CATALOG[kind];
      var body = card.querySelector('[data-widget-body]');
      if (def && body) { body.innerHTML = def.body(); injectIcons(card); }
    });
  }

  /* ==========================================================
     Catalog overlay
     ========================================================== */
  function openCatalog() {
    var c = document.getElementById('pm6DashCatalog');
    if (!c) return;
    c.hidden = false;
    injectIcons(c);
    var first = c.querySelector('.pm6-dash-catalog-item');
    if (first) try { first.focus(); } catch (e) {}
  }
  function closeCatalog() {
    var c = document.getElementById('pm6DashCatalog');
    if (c) c.hidden = true;
  }

  /* ==========================================================
     Subtabs (Main / Metrics / Monitoring) — part 25 owns the
     click behavior; we just provide programmatic routing.
     ========================================================== */
  function goSubtab(label) {
    var want = String(label || 'Main').toLowerCase();
    var map = { main: 'Main', metrics: 'Metrics', monitoring: 'Monitoring' };
    var target = map[want] || 'Main';
    $$('.dashboard-tabs .tab').forEach(function (t) {
      if (t.textContent.trim() === target && !t.classList.contains('active')) t.click();
    });
  }
  try {
    if (window.PM_PAGES && window.PM_PAGES.registerSubtab) {
      window.PM_PAGES.registerSubtab('dashboard', goSubtab);
    }
  } catch (e) {}

  /* ==========================================================
     Live widget updates (run.* / usage.*)
     ========================================================== */
  function setRing(pct) {
    D.pct = Math.max(0, Math.min(100, Math.round(pct)));
    var ringVal = $('.pm6-dash-card[data-widget-kind="orchestrator-progress"] .pm6-dash-ring-val');
    if (ringVal) ringVal.setAttribute('stroke-dashoffset', (188.5 * (1 - D.pct / 100)).toFixed(1));
    var lbl = $('[data-orch-pct]');
    if (lbl) lbl.textContent = D.pct + '%';
  }
  function setChip(txt, cls) {
    $$('[data-live-chip]').forEach(function (chip) {
      chip.textContent = txt;
      chip.className = 'pm6-dash-chip ' + (cls || 'pm6-dash-chip--live');
    });
  }
  function setOrchLine(txt) {
    var el = $('[data-orch-line]');
    if (el && txt) el.textContent = txt;
  }
  function pushResult(mainTxt, verdict) {
    var host = $('[data-results-rows]');
    if (!host) return;
    var empty = $('[data-results-empty]');
    if (empty) empty.hidden = true;
    var div = document.createElement('div');
    div.className = 'pm6-dash-row pm6-row-new';
    var cls = verdict === 'failed' ? 'pm6-dash-chip--fail' : verdict === 'degraded' ? 'pm6-dash-chip--warn' : 'pm6-dash-chip--pass';
    div.innerHTML = '<span class="pm6-dash-row-main">' + esc(mainTxt) + '</span>' +
      '<span class="pm6-dash-chip ' + cls + '">' + esc(verdict || 'passed') + '</span><span class="pm6-dash-row-t">now</span>';
    host.insertBefore(div, host.firstChild);
    while (host.children.length > 6) host.removeChild(host.lastChild);
  }
  var METRICS = [
    { label: 'PlanUnits built', val: function () { return D.nodesDone; }, sub: '+4 this run &middot; query: planunits_built &middot; refresh 30s' },
    { label: 'Nodes complete', val: function () { return Math.round(D.pct * 0.4); }, sub: 'run #47 &middot; query: nodes_complete &middot; refresh 30s' },
    { label: null }
  ];
  function cycleMetric() {
    D.metricIdx = (D.metricIdx + 1) % METRICS.length;
    var m = METRICS[D.metricIdx];
    var card = $('.pm6-dash-card[data-widget-kind="custom-metrics"]');
    if (!card) return;
    var metric = card.querySelector('.pm6-dash-metric');
    var sub = card.querySelector('[data-metric-sub]');
    var empty = card.querySelector('[data-metric-empty]');
    if (!m.label) {
      if (metric) metric.style.display = 'none';
      if (sub) sub.style.display = 'none';
      if (empty) empty.hidden = false;
      say('Metric cleared — widget shows its Not configured state.');
      return;
    }
    if (metric) metric.style.display = '';
    if (sub) { sub.style.display = ''; sub.innerHTML = m.sub; }
    if (empty) empty.hidden = true;
    var v = card.querySelector('[data-metric-val]');
    var u = card.querySelector('[data-metric-unit]');
    if (v) v.textContent = String(m.val());
    if (u) u.textContent = m.label;
    say('Custom metric → ' + m.label);
  }

  /* ---------- CTA cards ---------- */
  var GATE_DEFAULT_BTNS =
    '<button class="pm6-dash-btn pm6-dash-btn--primary" data-demo-action="dash.gate.approve">Approve</button>' +
    '<button class="pm6-dash-btn" data-demo-action="dash.gate.decline">Decline</button>' +
    '<button class="pm6-dash-btn pm6-dash-btn--ghost" data-demo-action="dash.gate.details">View details</button>';
  function showGateCta(payload) {
    D.gateOpen = true;
    D.gateId = (payload && (payload.id || payload.gateId)) || 'gate-n13';
    var cta = document.getElementById('pm6DashCtaHitl');
    if (cta) {
      cta.hidden = false;
      cta.classList.remove('pm6-dash-cta--blocked');
      /* restore default content (a prior decline replaces title/sub/buttons) */
      var title = cta.querySelector('.pm6-dash-cta-title');
      var sub = cta.querySelector('.pm6-dash-cta-sub');
      var btns = cta.querySelector('.pm6-dash-cta-btns');
      if (title) title.textContent = 'Approval needed — ' + ((payload && payload.label) || 'publish package: image-processing');
      if (sub) sub.textContent = (payload && payload.question) ||
        'Run #47 is holding at node n-13. A chat thread "Approval: Package Gate" was opened — resolve here or there.';
      if (btns) btns.innerHTML = GATE_DEFAULT_BTNS;
      cta.classList.add('pm6-cta-pulse');
      injectIcons(cta);
      setTimeout(function () { cta.classList.remove('pm6-cta-pulse'); }, 3000);
    }
    setChip('Needs Attention', 'pm6-dash-chip--warn');
    setOrchLine('Holding at n-13 — HITL gate: publish package image-processing');
    refreshKind('approval_queue');
  }
  function resolveGate(approved, silent) {
    /* silent = mirroring a resolution that happened in chat/orchestrator —
       render only, never toast (the resolving surface already toasted) */
    if (!D.gateOpen) { if (!silent) say('No pending approval right now (already_done).'); return; }
    D.gateOpen = false;
    var cta = document.getElementById('pm6DashCtaHitl');
    var engineToasted = false;
    try {
      var run = window.PM_DEMO && window.PM_DEMO.run;
      /* engine facades are idempotent (already_done) — safe when the engine initiated this */
      if (run && approved && run.approveGate) { var r0 = run.approveGate(D.gateId); engineToasted = !!(r0 && r0.ok); }
      else if (run && !approved && run.declineGate) { var r1 = run.declineGate(D.gateId); engineToasted = !!(r1 && r1.ok); }
    } catch (e) {}
    if (approved) {
      if (cta) cta.hidden = true;
      setChip('Running', 'pm6-dash-chip--live');
      setOrchLine('Resumed — lane-b: publishing package image-processing');
      if (!silent && !engineToasted) say('Approved — run #47 resuming past node n-13.');
    } else {
      if (cta) {
        cta.classList.add('pm6-dash-cta--blocked');
        var title = cta.querySelector('.pm6-dash-cta-title');
        var sub = cta.querySelector('.pm6-dash-cta-sub');
        var btns = cta.querySelector('.pm6-dash-cta-btns');
        if (title) title.textContent = 'Declined — node n-13 is blocked';
        if (sub) sub.textContent = 'Blocked-owner: User. n-13 is parked at safe point sp-47a9 — retry re-raises the approval.';
        if (btns) btns.innerHTML =
          '<button class="pm6-dash-btn pm6-dash-btn--primary" data-demo-action="run.safe_point_retry" data-command="cmd.orchestrator.safe_point_retry">Retry from safe point</button>' +
          '<button class="pm6-dash-btn" data-demo-action="dash.gate.details">Open Orchestrator</button>' +
          '<button class="pm6-dash-btn pm6-dash-btn--ghost" data-pm6-dash="cta-dismiss">Dismiss</button>';
      }
      setChip('Blocked', 'pm6-dash-chip--fail');
      setOrchLine('Blocked at n-13 — declined by user; safe-point retry available');
      if (!silent && !engineToasted) say('Declined — node n-13 marked blocked (safe-point retry available).');
    }
    refreshKind('approval_queue');
  }

  function fmtCooldown(s) {
    var h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60;
    function p(n) { return (n < 10 ? '0' : '') + n; }
    return p(h) + ':' + p(m) + ':' + p(x);
  }

  /* ==========================================================
     Drag-to-reorder (HTML5 DnD, handle-initiated)
     ========================================================== */
  var dragCard = null;
  function clearDropMarks() {
    $$('.pm6-dash-card').forEach(function (c) { c.classList.remove('pm6-drop-before', 'pm6-drop-after'); });
  }
  /* ==========================================================
     Widget reorder — u11-prism vocabulary (_shared/usage-widgets.js).

     Replaces the old HTML5 drag-and-drop, which only drew a
     before/after marker on the hovered card and moved anything at
     drop time: nothing reflowed while you dragged, so the board
     gave no feedback about where the widget would land.

     Now: the grabbed card is lifted as a fixed clone tracking the
     pointer 1:1, its vacated cell becomes a real in-flow
     placeholder with the same grid span, and every other card FLIPs
     to its new position on each slot change. Nothing re-renders, so
     chart DOM inside widget bodies survives the drag untouched.
     ========================================================== */
  var dashDrag = null;

  function dashReduced() {
    if (document.documentElement.getAttribute('data-motion') === 'reduced') return true;
    if (document.documentElement.getAttribute('data-reduced-motion') === '1') return true;
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }

  function dashCapture(grid) {
    var map = [];
    grid.querySelectorAll('.pm6-dash-card').forEach(function (el) {
      if (el.classList.contains('pm6-dash-placeholder')) return;
      map.push({ el: el, rect: el.getBoundingClientRect() });
    });
    return map;
  }

  function dashFlip(prev) {
    if (dashReduced()) return;
    prev.forEach(function (entry) {
      var el = entry.el;
      if (!el.isConnected) return;
      var now = el.getBoundingClientRect();
      var dx = entry.rect.left - now.left, dy = entry.rect.top - now.top;
      if (!dx && !dy) return;
      window.PM7_MOTION_FINISH.cancel(el, 'transition', 'transform');
      el.style.transition = 'none';
      el.style.transform = 'translate(' + dx + 'px,' + dy + 'px)';
      var settle = function () {
        el.style.removeProperty('transition');
        el.style.removeProperty('transform');
      };
      requestAnimationFrame(function () {
        el.style.transition = 'transform var(--mo-widget-reflow-dur, 240ms) var(--mo-widget-reflow-ease, cubic-bezier(.45,0,.4,1))';
        el.style.removeProperty('transform');
        window.PM7_MOTION_FINISH(el, 'transition', 'transform', settle);
      });
    });
  }

  /* reading-order slot: above the vertical middle -> before; below it ->
     after, except inside the 50-75% band where the horizontal middle
     decides. Works across a multi-column grid, not just a vertical list. */
  function dashCardAtPoint(x, y) {
    var stack = document.elementsFromPoint ? document.elementsFromPoint(x, y) : [];
    for (var i = 0; i < stack.length; i++) {
      var el = stack[i];
      var card = el && el.closest ? el.closest('.pm6-dash-card') : null;
      if (card && !card.classList.contains('pm6-dash-placeholder') && !card.hasAttribute('data-pm6-lifted')) return card;
    }
    return null;
  }

  function dashSlotFrom(x, y) {
    var ds = dashDrag;
    if (!ds) return;
    var target = dashCardAtPoint(x, y);
    if (!target || target.parentElement !== ds.placeholder.parentElement) return;
    var r = target.getBoundingClientRect();
    var relY = (y - r.top) / r.height, relX = (x - r.left) / r.width;
    var after = relY >= 0.5 && !(relY <= 0.75 && relX < 0.5);
    if (after ? target.nextSibling === ds.placeholder : ds.placeholder.nextSibling === target) return;
    var prev = dashCapture(ds.grid);
    target.parentElement.insertBefore(ds.placeholder, after ? target.nextSibling : target);
    dashFlip(prev);
  }

  function dashMoveClone() {
    var ds = dashDrag;
    if (!ds) return;
    ds.clone.style.left = (ds.px - ds.ox) + 'px';
    ds.clone.style.top = (ds.py - ds.oy) + 'px';
  }

  function dashEdgeTick() {
    var ds = dashDrag;
    if (!ds) return;
    var h = window.innerHeight, zone = 56, dy = 0;
    if (ds.py < zone) dy = -Math.ceil((zone - ds.py) / 6);
    else if (ds.py > h - zone) dy = Math.ceil((ds.py - (h - zone)) / 6);
    if (dy && ds.scroller) { ds.scroller.scrollBy(0, dy); dashSlotFrom(ds.px, ds.py); }
    ds.raf = requestAnimationFrame(dashEdgeTick);
  }

  function dashFindScroller(grid) {
    var n = grid.parentElement;
    while (n && n !== document.documentElement) {
      var cs = getComputedStyle(n);
      if (/(auto|scroll|overlay)/.test(cs.overflowY) && n.scrollHeight > n.clientHeight) return n;
      n = n.parentElement;
    }
    return window;
  }

  function dashStartDrag(card, e) {
    if (dashDrag) return;
    var grid = card.closest('.pm6-dash-grid');
    if (!grid) return;
    e.preventDefault();
    var rect = card.getBoundingClientRect();
    var clone = card.cloneNode(true);
    clone.removeAttribute('id');
    clone.querySelectorAll('[id]').forEach(function (n) { n.removeAttribute('id'); });
    clone.setAttribute('data-pm6-lifted', '');
    clone.setAttribute('aria-hidden', 'true');
    clone.classList.add('pm6-dash-lifted');
    clone.style.left = rect.left + 'px';
    clone.style.top = rect.top + 'px';
    clone.style.width = rect.width + 'px';
    clone.style.height = rect.height + 'px';
    document.body.appendChild(clone);
    var ph = document.createElement('div');
    ph.className = 'pm6-dash-card pm6-dash-placeholder';
    ph.setAttribute('aria-hidden', 'true');
    ph.style.setProperty('--dw', card.style.getPropertyValue('--dw') || 1);
    ph.style.setProperty('--dh', card.style.getPropertyValue('--dh') || 1);
    card.parentNode.insertBefore(ph, card);
    card.style.display = 'none';
    dashDrag = {
      grid: grid, card: card, clone: clone, placeholder: ph,
      ox: e.clientX - rect.left, oy: e.clientY - rect.top,
      px: e.clientX, py: e.clientY,
      order: Array.prototype.map.call(grid.querySelectorAll('.pm6-dash-card'), function (c) { return c; }),
      scroller: dashFindScroller(grid), raf: 0
    };
    document.documentElement.classList.add('pm6-dash-dragging');
    void clone.offsetWidth;
    clone.classList.add('is-lifted');
    window.addEventListener('pointermove', dashOnMove, true);
    window.addEventListener('pointerup', dashOnUp, true);
    window.addEventListener('pointercancel', dashOnCancel, true);
    window.addEventListener('blur', dashOnCancel);
    dashDrag.raf = requestAnimationFrame(dashEdgeTick);
  }

  function dashOnMove(e) {
    var ds = dashDrag;
    if (!ds) return;
    ds.px = e.clientX; ds.py = e.clientY;
    dashMoveClone();
    dashSlotFrom(e.clientX, e.clientY);
  }

  function dashUnlisten() {
    window.removeEventListener('pointermove', dashOnMove, true);
    window.removeEventListener('pointerup', dashOnUp, true);
    window.removeEventListener('pointercancel', dashOnCancel, true);
    window.removeEventListener('blur', dashOnCancel);
    if (dashDrag && dashDrag.raf) cancelAnimationFrame(dashDrag.raf);
    document.documentElement.classList.remove('pm6-dash-dragging');
  }

  function dashFinish(commit) {
    var ds = dashDrag;
    if (!ds) return;
    dashUnlisten();
    dashDrag = null;
    var landing = ds.placeholder.getBoundingClientRect();
    if (commit) {
      ds.placeholder.parentNode.insertBefore(ds.card, ds.placeholder);
    } else {
      /* revert to the captured order without re-rendering any body */
      var prev = dashCapture(ds.grid);
      ds.order.forEach(function (c) { if (c.parentNode === ds.grid || c.parentNode) c.parentNode.appendChild(c); });
      ds.placeholder.parentNode.insertBefore(ds.card, ds.placeholder);
      dashFlip(prev);
    }
    if (ds.placeholder.parentNode) ds.placeholder.parentNode.removeChild(ds.placeholder);
    ds.card.style.removeProperty('display');
    var done = false;
    var drop = function () {
      if (done) return;
      done = true;
      if (ds.clone.parentNode) ds.clone.parentNode.removeChild(ds.clone);
    };
    if (dashReduced()) { drop(); return; }
    var cl = ds.clone;
    cl.style.transition = 'left var(--mo-widget-drop-dur, 220ms) var(--mo-widget-drop-ease, cubic-bezier(.2,0,0,1)),' +
      'top var(--mo-widget-drop-dur, 220ms) var(--mo-widget-drop-ease, cubic-bezier(.2,0,0,1)),' +
      'width var(--mo-widget-drop-dur, 220ms) var(--mo-widget-drop-ease, cubic-bezier(.2,0,0,1)),' +
      'height var(--mo-widget-drop-dur, 220ms) var(--mo-widget-drop-ease, cubic-bezier(.2,0,0,1)),' +
      'opacity var(--mo-widget-drop-dur, 220ms) var(--mo-widget-drop-ease, cubic-bezier(.2,0,0,1))';
    void cl.offsetWidth;
    cl.style.left = landing.left + 'px';
    cl.style.top = landing.top + 'px';
    cl.style.width = landing.width + 'px';
    cl.style.height = landing.height + 'px';
    cl.style.opacity = '0';
    cl.classList.remove('is-lifted');
    cl.addEventListener('transitionend', drop);
    setTimeout(drop, 420);
  }

  function dashOnUp() { dashFinish(true); }
  function dashOnCancel() { dashFinish(false); }

  function initDnd() {
    var grid = document.getElementById('pm6DashGrid');
    if (!grid) return;
    grid.addEventListener('pointerdown', function (e) {
      if (e.button !== undefined && e.button !== 0) return;
      var h = e.target.closest ? e.target.closest('[data-pm6-dash="drag"]') : null;
      if (!h) return;
      var card = h.closest('.pm6-dash-card');
      if (card) dashStartDrag(card, e);
    });
    /* the old HTML5 path is retired; make sure nothing re-arms it */
    grid.addEventListener('dragstart', function (e) {
      if (e.target.closest && e.target.closest('.pm6-dash-card')) e.preventDefault();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && dashDrag) { e.preventDefault(); dashFinish(false); }
    });
  }

  /* ==========================================================
     Edge-resize with grid snap (pointer events)
     ========================================================== */
  function initResize() {
    var grid = document.getElementById('pm6DashGrid');
    if (!grid) return;
    var rs = null; // {card, cols, cellW, cellH, gap, startW, startH}
    grid.addEventListener('pointerdown', function (e) {
      var grip = e.target.closest ? e.target.closest('[data-pm6-dash="resize"]') : null;
      if (!grip) return;
      var card = grip.closest('.pm6-dash-card');
      if (!card) return;
      e.preventDefault();
      var cs = getComputedStyle(grid);
      var cols = (cs.gridTemplateColumns || '').split(' ').filter(Boolean).length || 2;
      var gap = parseFloat(cs.columnGap) || 8;
      rs = {
        card: card,
        cols: cols,
        gap: gap,
        cellW: (grid.clientWidth - gap * (cols - 1)) / cols,
        cellH: parseFloat(cs.gridAutoRows) || 128,
        w: parseInt(card.style.getPropertyValue('--dw'), 10) || 1,
        h: parseInt(card.style.getPropertyValue('--dh'), 10) || 1
      };
      card.classList.add('pm6-is-resizing');
      try { grip.setPointerCapture(e.pointerId); } catch (x) {}
    });
    grid.addEventListener('pointermove', function (e) {
      if (!rs) return;
      var r = rs.card.getBoundingClientRect();
      var w = Math.round((e.clientX - r.left + rs.gap / 2) / (rs.cellW + rs.gap));
      var h = Math.round((e.clientY - r.top + rs.gap / 2) / (rs.cellH + rs.gap));
      w = Math.max(1, Math.min(w, rs.cols));
      h = Math.max(1, Math.min(h, 3));
      rs.card.style.setProperty('--dw', w);
      rs.card.style.setProperty('--dh', h);
    });
    function endResize() {
      if (!rs) return;
      var w = parseInt(rs.card.style.getPropertyValue('--dw'), 10) || 1;
      var h = parseInt(rs.card.style.getPropertyValue('--dh'), 10) || 1;
      rs.card.classList.remove('pm6-is-resizing');
      if (w !== rs.w || h !== rs.h) say('Widget snapped to ' + w + '×' + h + '.');
      rs = null;
    }
    grid.addEventListener('pointerup', endResize);
    grid.addEventListener('pointercancel', endResize);
  }

  /* ==========================================================
     Delegated clicks for widget chrome (gear/remove/close)
     ========================================================== */
  function initChromeClicks() {
    var r = root();
    if (!r) return;
    r.addEventListener('click', function (e) {
      var el = e.target.closest ? e.target.closest('[data-pm6-dash]') : null;
      if (!el) return;
      var op = el.getAttribute('data-pm6-dash');
      if (op === 'catalog-close') { closeCatalog(); return; }
      if (op === 'cta-dismiss') {
        var cta = el.closest('.pm6-dash-cta');
        if (cta) cta.hidden = true;
        return;
      }
      if (op === 'remove') {
        var card = el.closest('.pm6-dash-card');
        if (!card) return;
        var kind = card.getAttribute('data-widget-kind') || '';
        card.style.transition = 'opacity 160ms ease, transform 160ms ease';
        card.style.opacity = '0';
        card.style.transform = 'scale(.96)';
        setTimeout(function () {
          card.remove();
          if (D.added[kind]) {
            delete D.added[kind];
            var item = $('.pm6-dash-catalog-item[data-demo-action="dash.add.' + kind + '"]');
            if (item) item.classList.remove('pm6-is-added');
          }
        }, 170);
        say('Widget removed — Add widget restores it any time.');
        return;
      }
      if (op === 'gear') {
        var gcard = el.closest('.pm6-dash-card');
        var gkind = gcard && gcard.getAttribute('data-widget-kind');
        if (gkind === 'custom-metrics') { cycleMetric(); return; }
        var opts = ['5h', '24h', '7d'];
        var idx = parseInt((gcard && gcard.getAttribute('data-cfg-idx')) || '0', 10);
        if (isNaN(idx)) idx = 0;
        idx = (idx + 1) % opts.length;
        if (gcard) gcard.setAttribute('data-cfg-idx', String(idx));
        say('Widget window → ' + opts[idx] + ' (per-widget setting, this widget only).');
        return;
      }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        var c = document.getElementById('pm6DashCatalog');
        if (c && !c.hidden) closeCatalog();
      }
    });
  }

  /* ==========================================================
     Actions (PM_DEMO router: [data-demo-action] -> here)
     ========================================================== */
  reg('dash.catalog.open', openCatalog);
  Object.keys(CATALOG).forEach(function (kind) {
    reg('dash.add.' + kind, function () { addWidget(kind); });
  });
  reg('dash.gate.approve', function () { resolveGate(true); });
  reg('dash.gate.decline', function () { resolveGate(false); });
  reg('dash.gate.details', function () {
    try { if (window.PM_PAGES) window.PM_PAGES.go('orchestrator', 'progress'); } catch (e) {}
    say('Opening Orchestrator > Progress with run #47 focused.');
  });
  reg('dash.open_plan_compile', function () {
    try { if (window.PM_PAGES) window.PM_PAGES.go('orchestrator', 'plan_compile'); } catch (e) {}
  });
  reg('dash.run.pause', function () {
    D.paused = !D.paused;
    try {
      var run = window.PM_DEMO && window.PM_DEMO.run;
      if (run) { if (D.paused && run.pause) run.pause(); if (!D.paused && run.resume) run.resume(); }
    } catch (e) {}
    var btn = $('[data-orch-pause]');
    if (btn) btn.textContent = D.paused ? 'Resume' : 'Pause';
    if (D.paused) {
      setChip('Paused', 'pm6-dash-chip--warn');
      say('Run #47 paused — lanes hold at their current nodes.');
    } else {
      setChip(D.gateOpen ? 'Needs Attention' : 'Running', D.gateOpen ? 'pm6-dash-chip--warn' : 'pm6-dash-chip--live');
      say('Run #47 resumed.');
    }
  });
  reg('dash.usage.ack', function () {
    var cta = document.getElementById('pm6DashCtaUsage');
    if (cta) cta.hidden = true;
    D.usageAcked = true;
    say('Warning acknowledged — it will return if usage crosses 90%.');
  });
  reg('dash.usage.open', function () {
    try { if (window.PM_PAGES) window.PM_PAGES.go('usage'); } catch (e) {}
  });
  reg('dash.browser.nav', function () {
    say('Preview history is demo scope (demo_scope) — this session has a single page.');
  });
  reg('dash.browser.reload', function () {
    var vp = document.getElementById('browserViewport');
    if (vp) {
      vp.style.transition = 'opacity 140ms ease';
      vp.style.opacity = '0.3';
      setTimeout(function () { vp.style.opacity = '1'; }, 160);
    }
    say('Preview reloaded — localhost:5173 (workspace_preview).');
  });
  reg('dash.browser.detach', function () {
    say('Detach is demo scope (demo_scope) — the preview stays docked in this concept.');
  });
  reg('dash.browser.share', function () {
    say('Preview shared with the agent — session added to thread context.');
  });

  /* ==========================================================
     PM_DEMO subscriptions
     ========================================================== */
  /* live active-lanes widget from run.state lane snapshots */
  function laneCls(state) {
    if (state === 'complete') return 'is-done';
    if (state === 'running' || state === 'executing') return 'is-run';
    if (state === 'blocked' || state === 'attention_required' || state === 'recovering') return 'is-warn';
    return 'is-queue';
  }
  function renderLanes(lanes) {
    if (!lanes || !lanes.length) return;
    var body = $('.pm6-dash-card[data-widget-kind="active-lanes"] [data-widget-body]');
    if (!body) return;
    var html = '';
    lanes.forEach(function (l) {
      var total = l.total || 1;
      var done = typeof l.done === 'number' ? l.done : 0;
      var w = l.state === 'complete' ? 100 : Math.max(Math.round((done / total) * 100), l.state === 'idle' ? 0 : 4);
      var val = l.state === 'complete' ? done + '/' + total + ' &#10003;'
        : l.state === 'idle' ? 'queued' : done + '/' + total;
      html += lane(esc(l.id) + ' &middot; ' + esc(l.label || ''), laneCls(l.state), w, val);
    });
    body.innerHTML = html;
  }
  function runPctFromLanes(lanes) {
    var done = 0, total = 0;
    (lanes || []).forEach(function (l) { done += l.done || 0; total += l.total || 0; });
    return total ? Math.round((done / total) * 100) : null;
  }

  on('run.gate', function (p) {
    if (!p) return;
    var st = p.state || 'attention_required';
    if (st === 'approved' || st === 'resolved') { if (D.gateOpen) resolveGate(true, true); return; }
    if (st === 'declined') { if (D.gateOpen) resolveGate(false, true); return; }
    showGateCta(p); /* attention_required (incl. re-raise after safe-point retry) */
  });
  on('run.state', function (p) {
    if (!p) return;
    var stage = p.stage || null;
    var pct = runPctFromLanes(p.lanes);
    if (pct != null && stage && stage !== 'idle' && stage !== 'pending-launch') setRing(pct);
    renderLanes(p.lanes);
    if (typeof p.planUnits === 'number' && p.planUnits > 0 && D.metricIdx === 0) {
      D.nodesDone = p.planUnits;
      var v = $('[data-metric-val]');
      if (v) v.textContent = String(D.nodesDone);
    }
    if (stage === 'complete') {
      D.complete = true;
      setRing(100);
      setChip('Complete', 'pm6-dash-chip--pass');
      setOrchLine('Run #47 complete — 3 seams sealed, PR chapter unlocked');
    } else if (stage === 'blocked') {
      setChip('Blocked', 'pm6-dash-chip--fail');
    } else if (stage === 'compiling') {
      if (!D.paused) { setChip('Running', 'pm6-dash-chip--live'); }
      setOrchLine('Compiling plan — ' + (p.planUnits || 0) + ' PlanUnits so far · freshness: ' + (p.freshness || 'current'));
    } else if (stage === 'executing' && !D.gateOpen && !D.paused) {
      setChip('Running', 'pm6-dash-chip--live');
      setOrchLine('Building — lanes advancing · freshness: ' + (p.freshness || 'current'));
    }
  });
  on('run.node', function (p) {
    if (!p) return;
    if (p.promotion) {
      pushResult('promotion · ' + p.promotion + (p.ref ? ' · ' + p.ref : ''), 'passed');
      return;
    }
    var n = p.node || p;
    var state = n.state || 'complete';
    var label = (n.id ? n.id + ' · ' : '') + (n.label || n.title || 'node');
    if (state === 'complete') {
      pushResult(label, n.degraded ? 'degraded' : 'passed');
    } else if (p.failed || state === 'blocked') {
      pushResult(label, 'failed');
    } else if (state === 'recovering' || state === 'attention_required') {
      pushResult(label, 'degraded');
    }
    refreshKind('lane_health');
  });
  /* PM7 T10: snapshot-idempotent + hot (census: 16 emissions/30s idle) -> page-gated */
  on('usage.tick', window.pm7PageGate('dashboard', function (p) {
    if (!p) return;
    if (typeof p.cooldownSec === 'number') {
      D.cooldown = p.cooldownSec;
      var cd = document.getElementById('pm6DashCooldown');
      if (cd) { var text = fmtCooldown(D.cooldown); if (cd.textContent !== text) cd.textContent = text; }
    }
    var qs = p.quotas;
    if (qs && qs.length) {
      var q = null;
      for (var i = 0; i < qs.length; i++) { if (qs[i].id === 'q-claude-5h') { q = qs[i]; break; } }
      q = q || qs[0];
      if (q && typeof q.pct === 'number' && Math.round(q.pct) !== D.usagePct) {
        D.usagePct = Math.round(q.pct);
        var pctEl = document.getElementById('pm6DashUsagePct');
        if (pctEl && pctEl.textContent !== D.usagePct + '%') pctEl.textContent = D.usagePct + '%';
        refreshKind('quota_summary');
      }
    }
  }));
  on('usage.alert', function (p) {
    var cta = document.getElementById('pm6DashCtaUsage');
    if (!cta) return;
    var sub = cta.querySelector('.pm6-dash-cta-sub');
    if (p && p.kind === 'account_switch') {
      if (sub) sub.textContent = 'Effective account switched (reason: rate_limit_pressure) — requested account unchanged. Cost now attributed to the effective account.';
      refreshKind('multi_account');
    } else {
      if (p && typeof p.pct === 'number') {
        D.usagePct = Math.round(p.pct);
        var pctEl = document.getElementById('pm6DashUsagePct');
        if (pctEl && pctEl.textContent !== D.usagePct + '%') pctEl.textContent = D.usagePct + '%';
      }
      if (sub && p && p.suggestion) sub.textContent = String(p.suggestion);
    }
    cta.hidden = false;
    cta.classList.add('pm6-cta-pulse');
    injectIcons(cta);
    setTimeout(function () { cta.classList.remove('pm6-cta-pulse'); }, 3000);
  });
  /* engine-side widget adds (palette / dev panel) land on the grid too */
  on('dash.widget', function (p) {
    if (!p || p.action !== 'add') return;
    var mine = ENGINE_KINDS[p.kind];
    if (mine && !D.added[mine]) addWidget(mine, true);
  });
  /* engine CTA store sync (approve/decline can originate in chat or orchestrator) */
  on('dash.cta', function (p) {
    if (!p) return;
    if (p.action === 'remove' && p.id === 'cta-gate' && D.gateOpen) resolveGate(true);
    if (p.action === 'remove' && p.id === 'cta-usage') {
      var u = document.getElementById('pm6DashCtaUsage');
      if (u) u.hidden = true;
    }
  });

  /* ==========================================================
     Boot
     ========================================================== */
  function boot() {
    injectIcons();
    wrapEditorFns();
    initEditorTabs();
    initDnd();
    initResize();
    initChromeClicks();
    setRing(D.pct);
    // Tastebook editor bodies land after part-26's initial render (100ms).
    setTimeout(function () {
      pm6RenderFile('src/main.rs', 'pane1');
      pm6RenderFile('src/models/recipe.rs', 'pane2');
    }, 350);
    // cooldown countdown on the ambient usage warning card
    // PM7 T08: the decrement keeps its exact schedule; only the DOM write is
    // gated to the active dashboard page and flushed on page.changed.
    // pm7-perf lane I: nor while the onboarding window is open (html[data-o55-open]): the app under it is inert and
    // its loops rest (onboarding README, Performance rules, 6). Each write there woke six document-wide
    // MutationObservers and restyled #dashboardView and main.primary-content through their :has() rules, 0.1-0.4 ms a
    // second for a clock nobody can see (Windows, Basic and Glass Dark). The window's close writes the current value.
    var pm7DashCdDirty = false;
    var pm7Html = document.documentElement;
    function pm7DashCdFlush(shown) {
      if (!pm7DashCdDirty || pm7Html.hasAttribute('data-o55-open') || !(shown || root().classList.contains('active'))) return;
      pm7DashCdDirty = false;
      var el = document.getElementById('pm6DashCooldown');
      if (el) { var text = fmtCooldown(D.cooldown); if (el.textContent !== text) el.textContent = text; }
    }
    setInterval(function () {
      if (document.hidden) return;
      var el = document.getElementById('pm6DashCooldown');
      if (!el) return;
      D.cooldown = Math.max(0, D.cooldown - 1);
      if (root().classList.contains('active') && !pm7Html.hasAttribute('data-o55-open')) { var text = fmtCooldown(D.cooldown); if (el.textContent !== text) el.textContent = text; pm7DashCdDirty = false; }
      else { pm7DashCdDirty = true; }
    }, 1000);
    on('page.changed', function (p) {
      if (p && p.page === 'dashboard') pm7DashCdFlush(true);
    });
    if (typeof MutationObserver === 'function') {
      new MutationObserver(function () { pm7DashCdFlush(false); }).observe(pm7Html, { attributes: true, attributeFilter: ['data-o55-open'] });
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
