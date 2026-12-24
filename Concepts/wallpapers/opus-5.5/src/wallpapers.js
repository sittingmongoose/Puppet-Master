/* Wallpapers for every look: the choice, its paint and the Settings gallery (pm7-wallpapers, Opus 5.5, 2026-10-13).
 *
 * Jared, 2026-10-11: "The user should be able to choose any wallpaper for their background ... Ribbon is default for
 * the glass theme." One choice serves every look: 'look' (each look's own: Glass shows its default, Ribbons; Basic,
 * Friendly, Retro and NieR Mode keep their own ground) or a wallpaper id, shown in every look in the print (dark or
 * light) that follows the look's mode.
 *
 * The shared contract (CONTRACT.md), which Glass's glass.js already follows, so the two never disagree:
 *   - the choice is the active Project's general.visual.wallpaper ('look' or an id), through PM7_SETTINGS_TOME;
 *     the old localStorage['pm-lg-wallpaper'] can seed an absent Project choice once; ?lgwall= is a one-visit override;
 *   - <html data-lg-wall="<id>"> names the wallpaper on show; data-lg-wall-any is present when a look other than Glass
 *     shows one; both are computed exactly as glass.js's applyWall computes them;
 *   - the images are CSS variables --lg-wall-<id>-<dark|light> (and thumbnails --wpk-t-<id>-<dark|light>), and the
 *     catalog comes from catalog.d, merged by tools/build_walls.py into window.PM_WALLPAPERS_CATALOG.
 * A stale saved id draws Look's own and is disclosed; repair uses the same Project write/readback transaction.
 * SP-333 migration preserves explicit Project choices and clears old Mesh/Depth/Minimal input only after readback.
 * No-Project rendering uses an ephemeral look default, and never writes a Project or app-global preference.
 *
 * The gallery is one row in Settings > App & Input > Theme & colors, right after Light or dark, with the id
 * setting-general.visual.wallpaper. If an older picker (glass.js's mountPicker) put a row there, it is replaced, and
 * because the id is then taken it is never mounted again. It is one radiogroup: "Look's own" first, then every
 * wallpaper by family. Arrow keys move and choose (the paint follows after a short pause, so browsing with the keys
 * never repaints the app on every step), Home and End go to the ends, and the chosen tile is the one tab stop.
 * Test hook: window.PM_WALLPAPERS.
 */
(function () {
  'use strict';
  if (window.PM_WALLPAPERS) return;
  var CAT = window.PM_WALLPAPERS_CATALOG;
  if (!CAT || !CAT.families) return;
  var root = document.documentElement, q = new URLSearchParams(location.search);
  var KEY = 'pm-lg-wallpaper', ROW_ID = 'setting-general.visual.wallpaper';
  var LOOK_NAMES = { basic: 'Basic', glass: 'Glass', friendly: 'Friendly', retro: 'Retro' };
  var byId = Object.create(null), order = [];
  CAT.families.forEach(function (f) { f.wallpapers.forEach(function (w) { w.family = f.family; w.familyLabel = f.label; byId[w.id] = w; order.push(w.id); }); });

  function look() { return (root.getAttribute('data-theme') || 'basic-dark').split('-')[0]; }
  function inNier() { return root.getAttribute('data-o55-nier') === 'on'; }
  function lookDefault(fam) { for (var i = 0; i < order.length; i++) if (byId[order[i]].default_for === fam) return order[i]; return ''; }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  /* ---- the choice ------------------------------------------------------------------------------------------------ */
  var stale = null, migrationKey = '';
  function saved() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function context() {
    var tome = window.PM7_SETTINGS_TOME;
    return tome && tome.wallpaperSnapshot ? tome.wallpaperSnapshot() : { project_id: null, snapshot: null };
  }
  function valid(c) { return c === 'look' || (typeof c === 'string' && !!byId[c]); }
  function fingerprint(c) {
    var s = c.snapshot && c.snapshot.settings || {};
    return JSON.stringify([c.project_id, s['general.visual.wallpaper'], s['general.visual.glass-background-mode'], saved()]);
  }
  function choice() {
    var current = context(), key = fingerprint(current), tome = window.PM7_SETTINGS_TOME;
    if (!current.project_id) { stale = null; migrationKey = key; return 'look'; }
    if (!current.snapshot || !current.snapshot.settings) { migrationKey = ''; return 'look'; }
    if (key !== migrationKey) {
      var before = current.snapshot.settings, prior = before['general.visual.wallpaper'];
      stale = prior != null && !valid(prior) ? { value: prior, at: new Date().toISOString() } : null;
      var result = tome && tome.migrateGlassWallpaper && tome.migrateGlassWallpaper(saved());
      current = context();
      migrationKey = result && result.ok && !result.retryable && current.snapshot && current.snapshot.settings ? fingerprint(current) : '';
    }
    var c = current.snapshot && current.snapshot.settings && current.snapshot.settings['general.visual.wallpaper'];
    return valid(c) ? c : 'look';
  }
  /* the wallpaper on show: ?lgwall= first, as glass.js reads it, then the saved choice */
  function shown() { var override = q.get('lgwall'), c = valid(override) ? override : choice(); return c === 'look' ? lookDefault(look()) : c; }
  function attr(a, v) { if (v === null) { if (root.hasAttribute(a)) root.removeAttribute(a); } else if (root.getAttribute(a) !== v) root.setAttribute(a, v); }
  /* A selected radio paints before decoding or restyling. Two permanent background layers carry the print fade;
     the cached frost joins when the fade starts. No snapshots or nodes are added to the live sheets on a choice. */
  var paintedChoice = choice(), paintKey = '', paintedUrl = '', paintSerial = 0, commitT = 0, commitFrame = 0;
  var printLayers = [], printAnimations = [], printFinish = null, printTop = '', imageUrls = new Map();
  function mountPrints() {
    if (printLayers.length || !document.body) return;
    for (var i = 0; i < 2; i++) {
      var e = document.createElement('div'); e.className = 'wpk-print'; e.setAttribute('aria-hidden', 'true');
      document.body.appendChild(e); printLayers.push(e);
    }
    /* Pre-seed immutable look-default wallpaper URLs once at boot while root style is clean so the first
       switch into Glass never flushes root style via getComputedStyle(root) inside the theme-transition job. */
    try {
      var st = getComputedStyle(root);
      ['glass', 'basic', 'friendly', 'retro'].forEach(function (fam) {
        var defId = lookDefault(fam);
        if (!defId) return;
        ['dark', 'light'].forEach(function (mode) {
          var k = defId + '-' + mode;
          if (imageUrls.has(k)) return;
          var v = st.getPropertyValue('--lg-wall-' + k).trim();
          var m = v.match(/url\(["']?(.*?)["']?\)\s*$/);
          imageUrls.set(k, m ? m[1] : '');
        });
      });
    } catch (_) {}
  }
  function imageUrl(id, style) {
    if (!id) return '';
    var mode = /-light$/.test(root.getAttribute('data-theme') || '') ? 'light' : 'dark';
    var key = id + '-' + mode; if (imageUrls.has(key)) return imageUrls.get(key);
    var v = (style || getComputedStyle(root)).getPropertyValue('--lg-wall-' + key).trim();
    var m = v.match(/url\(["']?(.*?)["']?\)\s*$/), url = m ? m[1] : '';
    imageUrls.set(key, url); return url;
  }
  function still() {
    return root.getAttribute('data-lg-tier') === 'cpu' || root.getAttribute('data-motion') === 'reduced' ||
      root.getAttribute('data-reduced-motion') === '1' || matchMedia('(prefers-reduced-motion: reduce)').matches;
  }
  function prepare(url, options) {
    if (!url) return Promise.resolve(true);
    if (window.PM_LG && PM_LG.prepareWallpaper) return PM_LG.prepareWallpaper(url, options);
    var im = new Image(); im.src = url;
    return im.decode ? im.decode().then(function () { return true; }, function () { return false; }) : Promise.resolve(true);
  }
  /* Prepare only choices in and immediately around the gallery's viewport. Glass owns the byte budget and both
     caches; this queue stores no images. Hover/focus intent can advance one job outside idle, sharing the same flight. */
  var warmObserver = null, warmRow = null, warmTargets = new Map(), warmDone = new Map(), warmEpoch = 0;
  var warmTimer = 0, warmIdle = 0, warmRunning = false, warmInput = 0, warmPointer = null, warmHover = null, warmRefusals = 0;
  /* B3 (F5, pm7-liquid-glass for Settings): a hover or focus intent starts once the pointer has been still for
     INTENT_QUIET ms (a sweep never settles, so it starts none), and an intent has its own flight, so it never waits for
     a background job on another print (F4 P1000: Forest was pressed while the gallery baked another print for 228 ms).
     Glass bakes a print once however many prepares ask for it. */
  var warmIntent = null, intentTimer = 0, warmScroll = 0, intentRunning = false, INTENT_QUIET = 50;
  var retainTimer = 0, retainQueued = false, retainedUrls = new Set(), retainedViewport = '', retainedBy = null, retainedPanel = null;
  function retainActive() {
    var panel = document.getElementById('panel-settings');
    return !document.hidden && look() === 'glass' && root.getAttribute('data-lg') === 'on' && !inNier() &&
      panel && panel.classList.contains('active') && mine(row());
  }
  function publishRetain(urls) {
    var api = window.PM_LG; if (!api || typeof api.retainVisible !== 'function') return;
    var next = new Set(urls), viewport = innerWidth + 'x' + innerHeight;
    if (retainedBy === api.retainVisible && retainedViewport === viewport && next.size === retainedUrls.size &&
        Array.from(next).every(function (url) { return retainedUrls.has(url); })) return;
    api.retainVisible(Array.from(next));
    retainedUrls = next; retainedViewport = viewport; retainedBy = api.retainVisible;
  }
  function readRetain() {
    retainQueued = false;
    if (!retainActive()) { publishRetain([]); return; }
    var ids = new Set(), urls = [], style = null, mode = /-light$/.test(root.getAttribute('data-theme') || '') ? 'light' : 'dark';
    warmTargets.forEach(function (entry, tile) {
      if (!tile.isConnected) return;
      var id = tile.getAttribute('data-wpk-pick'); if (id === 'look') id = lookDefault(look());
      if (id) ids.add(id);
    });
    ids.forEach(function (id) {
      /* Catalog values are immutable; fill missing URLs in this shared after-layout read phase, never in a scroll
         or choice handler. One computed-style object supplies the whole currently visible set. */
      if (!imageUrls.has(id + '-' + mode) && !style) style = getComputedStyle(root);
      var url = imageUrl(id, style); if (url) urls.push(url);
    });
    publishRetain(urls);
  }
  function queueRetain(now) {
    clearTimeout(retainTimer); retainTimer = 0;
    if (!window.PM_LG || typeof PM_LG.retainVisible !== 'function') return;
    if (!retainActive()) { publishRetain([]); return; }
    retainTimer = setTimeout(function () {
      retainTimer = 0; if (retainQueued) return; retainQueued = true;
      if (typeof window.PM_AFTER_LAYOUT === 'function') window.PM_AFTER_LAYOUT(readRetain);
      else requestAnimationFrame(function () {
        if (typeof ResizeObserver !== 'function') { readRetain(); return; }
        var ready = new ResizeObserver(function () { ready.disconnect(); readRetain(); }); ready.observe(document.body);
      });
    }, now ? 0 : 120);
  }
  function watchRetainPanel() {
    var panel = document.getElementById('panel-settings'); if (!panel || panel === retainedPanel) return;
    retainedPanel = panel;
    new MutationObserver(function () { if (!panel.classList.contains('active')) clearIntent(); queueRetain(true); }).observe(panel, { attributes: true, attributeFilter: ['class'] });
  }
  function warmBusy() {
    if (document.hidden) return true;
    if (window.PM51 && PM51.place && PM51.place.mode === 'nav') return true;
    if (document.querySelector('#panel-settings .o55-leaving,#panel-settings [data-o55-nav-pending]')) return true;
    if (typeof window.PM_BUSY === 'function' && window.PM_BUSY()) return true;
    if (root.hasAttribute('data-pm-page-transition') || root.hasAttribute('data-pmu-moment') || root.hasAttribute('data-o55-open')) return true;
    if (document.querySelector('#o55np-reboot,#o55np-calm,.o55nw-boot,.o55t-bootcover')) return true;
    var n = window.PM_NIER;
    return !!(n && n.wanted && n.on && n.wanted() !== n.on());
  }
  function warmAllowed(epoch, pressed, quiet) {
    var panel = document.getElementById('panel-settings');
    return epoch === warmEpoch && panel && panel.classList.contains('active') && !warmBusy() &&
      performance.now() - warmScroll >= 120 && (pressed || performance.now() - warmInput >= (quiet == null ? 120 : quiet)) &&
      !(navigator.scheduling && navigator.scheduling.isInputPending && navigator.scheduling.isInputPending());
  }
  function clearIntent() { clearTimeout(intentTimer); intentTimer = 0; warmIntent = null; }
  function intentAllowed(intent) {
    return intent === warmIntent && intent.tile.isConnected && warmRow && warmRow.contains(intent.tile) &&
      warmTargets.has(intent.tile) && warmAllowed(intent.epoch, intent.kind === 'press', INTENT_QUIET);
  }
  function queueIntent(delay) {
    if (!warmIntent || intentTimer || warmIntent.reading) return;
    intentTimer = setTimeout(function () {
      intentTimer = 0;
      var intent = warmIntent; if (!intent) return;
      if (!intent.tile.isConnected || intent.epoch !== warmEpoch) { clearIntent(); return; }
      /* still settling, or another intent running: look again shortly (the quiet period is measured from the last input) */
      if (intentRunning || !intentAllowed(intent)) { queueIntent(intentRunning ? INTENT_QUIET : 20); return; }
      runWarm(intent.epoch, intent);
    }, delay == null ? INTENT_QUIET : delay);
  }
  function requestIntent(tile, kind) {
    if (!window.PM_LG || !PM_LG.prepareWallpaper) return;
    clearIntent(); warmIntent = { tile: tile, kind: kind, epoch: warmEpoch, reading: false };
    queueIntent(kind === 'press' ? 0 : INTENT_QUIET + 5);
  }
  /* A newly exposed tile may not have its immutable URL cached yet. Fill it after layout, not by forcing style in
     pointerdown or the following choice task. The current request and all guards are checked again before baking. */
  function readIntentUrl(intent, id) {
    intent.reading = true;
    var read = function () {
      intent.reading = false;
      if (intent !== warmIntent) return;
      if (intentAllowed(intent)) imageUrl(id);
      queueIntent(0);
    };
    if (typeof window.PM_AFTER_LAYOUT === 'function') window.PM_AFTER_LAYOUT(read);
    else requestAnimationFrame(function () {
      if (typeof ResizeObserver !== 'function') { read(); return; }
      var ready = new ResizeObserver(function () { ready.disconnect(); read(); }); ready.observe(document.body);
    });
  }
  function runWarm(epoch, intent) {
  var allowed = function () { return intent ? intentAllowed(intent) : !warmIntent && warmAllowed(epoch); };
  if ((intent ? intentRunning : warmRunning || intentRunning) || !allowed()) { if (intent) queueIntent(); else queueWarm(); return; }
  /* IntersectionObserver supplies geometry without a new layout read. Glass bounds frost by encoded bytes,
     so every visible choice can be prepared; opaque looks retain only two decoded images. */
  var glass = look() === 'glass' && root.getAttribute('data-lg') === 'on' && !inNier(), limit = glass ? order.length : 2, viewport = innerWidth + 'x' + innerHeight;
  var candidates = Array.from(warmTargets.entries()).filter(function (item) { return item[0].isConnected; });
  function pointerDistance(entry) {
    if (!warmPointer) return 0;
    var r = entry.boundingClientRect, dx = Math.max(r.left - warmPointer.x, 0, warmPointer.x - r.right);
    var dy = Math.max(r.top - warmPointer.y, 0, warmPointer.y - r.bottom);
    return dx * dx + dy * dy;
  }
  candidates.sort(function (a, b) {
    return Number(b[0] === warmHover) - Number(a[0] === warmHover) || pointerDistance(a[1]) - pointerDistance(b[1]) || b[1].intersectionRatio - a[1].intersectionRatio ||
      a[1].boundingClientRect.top - b[1].boundingClientRect.top || a[1].boundingClientRect.left - b[1].boundingClientRect.left;
  });
  var ids = [];
  candidates.some(function (item) {
    var id = item[0].getAttribute('data-wpk-pick'); if (id === 'look') id = lookDefault(look());
    if (id && ids.indexOf(id) < 0) ids.push(id);
    return ids.length >= limit;
  });
  var mode = /-light$/.test(root.getAttribute('data-theme') || '') ? 'light' : 'dark';
  var id = intent ? intent.tile.getAttribute('data-wpk-pick') : ids.find(function (value) { return !warmDone.has(value + '-' + mode + '|' + viewport); });
  if (id === 'look') id = lookDefault(look());
  if (!id) { if (intent) { clearIntent(); queueWarm(); } return; }
  var key = id + '-' + mode + '|' + viewport;
  /* Glass is authoritative about readiness: an earlier idle success may since have left its byte-bounded cache.
     A kept pair resolves immediately; an evicted one is prepared again only for this deliberate intent. */
  if (intent && !imageUrls.has(id + '-' + mode)) { readIntentUrl(intent, id); return; }
  if (intent) intentRunning = true; else warmRunning = true;
  /* idle: a background preparation, whose frost Glass makes in the page's warm queue (PM_WARM, F6); an intent's is made at once */
  prepare(imageUrl(id), { canRun: allowed, idle: !intent }).catch(function () { return false; }).then(function (ok) {
    /* Retry a cover/input cancellation when idle again. A failed image gets one attempt per viewport/epoch;
       the explicit choice path can still retry it without a background error spinning an idle loop. */
    if (epoch === warmEpoch && (ok || allowed())) {
      warmDone.delete(key); warmDone.set(key, !!ok);
      while (warmDone.size > (glass ? order.length : 2)) warmDone.delete(warmDone.keys().next().value);
    }
    if (intent === warmIntent && (ok || allowed())) clearIntent();
  }).then(function () {
    if (intent) intentRunning = false; else warmRunning = false;
    if (warmIntent) { clearTimeout(intentTimer); intentTimer = 0; queueIntent(0); } else queueWarm();
  });
  }
  function queueWarm() {
    if (warmIntent) { queueIntent(); return; }
    if (warmTimer || warmIdle || warmRunning || intentRunning || !warmTargets.size || !window.requestIdleCallback ||
        !window.PM_LG || !PM_LG.prepareWallpaper) return;
    warmIdle = requestIdleCallback(function (deadline) {
      warmIdle = 0;
      var epoch = warmEpoch, allowed = warmAllowed(epoch);
      if (allowed && deadline.timeRemaining() >= 2) { warmRefusals = 0; runWarm(epoch); return; }
      /* Dense Glass frames can leave only 3 ms idle, so an 8 ms admission floor never prepared a print. Three
         otherwise-eligible refusals get one ordinary task; every input/navigation/cover guard is checked again
         there and after decoding. This cannot bypass a busy scene or start a second background bake. */
      if (allowed && ++warmRefusals >= 3) {
        warmRefusals = 0;
        warmTimer = setTimeout(function () { warmTimer = 0; runWarm(epoch); }, 0);
      } else {
        if (!allowed) warmRefusals = 0;
        warmTimer = setTimeout(function () { warmTimer = 0; queueWarm(); }, 200);
      }
    });
  }
  function resetWarm() { ++warmEpoch; clearIntent(); warmRefusals = 0; warmDone.clear(); queueRetain(true); queueWarm(); }
  function watchWarm(r) {
    if (!window.IntersectionObserver) return;
    if (warmObserver) warmObserver.disconnect();
    warmRow = r;
    warmTargets.clear(); warmHover = null; resetWarm();
    warmObserver = new IntersectionObserver(function (entries) {
      if (warmRow !== r) return;
      entries.forEach(function (entry) {
        if (entry.isIntersecting) warmTargets.set(entry.target, entry); else warmTargets.delete(entry.target);
      });
      queueRetain();
      queueWarm();
    }, { root: r.closest('#settings-document'), rootMargin: '160px 0px', threshold: [0, 0.5, 1] });
    r.querySelectorAll('.wpk-tile').forEach(function (tile) { warmObserver.observe(tile); });
  }
  ['pointerdown', 'keydown', 'wheel', 'touchstart'].forEach(function (type) {
    document.addEventListener(type, function (e) {
      warmInput = performance.now(); warmRefusals = 0;
      if (type === 'wheel' || type === 'touchstart') { warmScroll = warmInput; clearIntent(); }
      else if (!(e.target.closest && e.target.closest('.wpk-row .wpk-tile'))) clearIntent();
    }, { capture: true, passive: true });
  });
  document.addEventListener('pointermove', function (e) {
    warmInput = performance.now();
    warmRefusals = 0;
    warmPointer = { x: e.clientX, y: e.clientY };
    queueWarm();
  }, { passive: true });
  window.addEventListener('pm-idle', queueWarm);
  window.addEventListener('resize', resetWarm, { passive: true });
  document.addEventListener('scroll', function (e) {
    if (e.target && e.target.id === 'settings-document') { warmScroll = performance.now(); queueRetain(); }
  }, { capture: true, passive: true });
  document.addEventListener('visibilitychange', function () { if (document.hidden) clearIntent(); queueRetain(true); });
  function apply(animate) {
    var id = shown(), selected = choice(), theme = root.getAttribute('data-theme'), key = theme + '|' + id;
    if (key === paintKey) { paintedChoice = selected; return; }
    var serial = ++paintSerial, url = imageUrl(id), early = null;
    /* a look change ends at once a fade whose print was never committed (fade-first, below) when it is not the print this
       look shows (the old mode's); one that is (Liquid Glass switched, say) keeps fading until this apply commits it */
    if (!animate && printFinish && printTop !== paintedUrl && printTop !== url) printFinish();
    function live() { return serial === paintSerial && theme === root.getAttribute('data-theme'); }
    var commit = function (viewport, fade) {
      if (serial !== paintSerial) return;
      paintedChoice = selected; paintKey = key; paintedUrl = url;
      attr('data-lg-wall', id || null); attr('data-lg-wall-any', id && look() !== 'glass' ? '' : null);
      if (url && window.PM_LG && PM_LG.commitWallpaper) PM_LG.commitWallpaper(id, url, viewport, fade);
    };
    /* The two planes start fading the print over the one on show (the planes' own top print while an earlier fade still
       shows it, else the committed one). Returns the fade, or null when the choice swaps at once. */
    function fadePrint() {
      var base = printFinish && printTop ? printTop : paintedUrl;
      if (printFinish) printFinish();
      mountPrints();
      if (!animate || still() || printLayers.length !== 2) return null;
      printLayers.forEach(function (e, i) {
        /* Both planes are direct body children: inherit the exact computed ground without flushing the newly
           selected gallery's style. A look change also updates this ground without a stale color-cache window. */
        e.style.backgroundColor = 'inherit';
        e.style.backgroundImage = (i ? url : base) ? 'url(' + JSON.stringify(i ? url : base) + ')' : 'none';
      });
      printLayers[0].style.opacity = '1'; printLayers[1].style.opacity = '0';
      var done = false;
      function finish() {
        if (done) return; done = true;
        printLayers.forEach(function (e) {
          e.style.opacity = '0'; e.style.backgroundImage = 'none'; e.style.backgroundColor = '';
        });
        printAnimations.forEach(function (a) { a.cancel(); }); printAnimations = [];
        if (printFinish === finish) { printFinish = null; printTop = ''; }
      }
      printFinish = finish; printTop = url;
      var fade = printLayers[1].animate([{ opacity: 0 }, { opacity: 1 }], { duration: 240, easing: 'linear', fill: 'forwards' });
      printAnimations = [fade];
      return fade;
    }
    /* B3 fade-first (F6, Jared 2026-10-16: "fade is fine"). A print whose frost is not ready starts fading as soon as Glass
       has decoded it (PM_LG.prepareWallpaper's printed), instead of waiting for the frost's bake; the sheets keep their
       frost until the new one is ready (about 200 ms later on a P1000), then crossfade to it over the print fade's 240 ms
       through the same commit. A prepared print still fades and commits in one task, the sheets in step with the print. */
    var options = animate && !still() ? { printed: function () { if (live() && !early) early = fadePrint(); } } : undefined;
    /* A viewport/Glass epoch change or failed bake can invalidate preparation without invalidating the choice.
       Keep the current choice authoritative and let the normal image/frost fallback commit it. Superseded choices
       and modes still never commit. The same print fade remains available when the prepared frost was unavailable. */
    prepare(url, options).catch(function () { return false; }).then(function () {
      if (!live()) return;
      var viewport = { width: innerWidth, height: innerHeight };
      if (early) {
        if (printFinish && printTop === url) {
          /* the frost's crossfade is timed by a clock of its own (an Animation with no target): the print may still be
             fading, and an opacity animation on its plane would take that plane over. The planes clear once both end;
             by then the body has carried the new print for 240 ms. */
          var clock = new Animation(new KeyframeEffect(null, null, { duration: 240, easing: 'linear', fill: 'forwards' }), document.timeline);
          clock.play(); printAnimations.push(clock); commit(viewport, clock);
          var end = printFinish;
          Promise.all([early.finished, clock.finished]).then(end, end);
        } else commit(viewport);
        return;
      }
      var fade = fadePrint(), finish = printFinish;
      if (!fade) { commit(viewport); return; }
      /* Start the prepared frost with the body fade. Waiting for the midpoint left the sheets showing the old
         print for another 120 ms, followed by their raster cost, even when preparation was a cache hit. */
      commit(viewport, fade);
      fade.finished.then(finish, finish);
    });
  }

  function choose(c, later) {
    if (c !== 'look' && !byId[c]) return false;
    var current = context(), tome = window.PM7_SETTINGS_TOME;
    if (!current.project_id || !tome || !tome.writeWallpaper) return false;
    var result = tome.writeWallpaper({ project_id: current.project_id, value: c, retire_legacy: true });
    if (!result || !result.ok) return false;
    migrationKey = fingerprint(context()); stale = null;
    clearTimeout(commitT); cancelAnimationFrame(commitFrame); ++paintSerial;
    sync();
    /* The timeout begins after a presented frame, rather than inside that frame's rAF callback. */
    commitFrame = requestAnimationFrame(function () { commitFrame = 0; commitT = setTimeout(function () { apply(true); }, later ? 160 : 0); });
    return true;
  }

  /* ---- the gallery ----------------------------------------------------------------------------------------------- */
  function tile(id, name, label, detail) {
    return '<button type="button" class="wpk-tile" role="radio" aria-checked="false" tabindex="-1" data-wpk-pick="' + esc(id) + '" aria-label="' + esc(label) + '"' +
      ' data-pm-hover-label="' + esc(name) + '" data-pm-hover-detail="' + esc(detail) + '">' +
      '<span class="wpk-thumb"' + (id === 'look' ? ' data-wpk-own=""' : ' data-wpk-id="' + esc(id) + '"') + '><i class="wpk-check" aria-hidden="true"></i></span>' +
      '<span class="wpk-name">' + esc(name) + '</span></button>';
  }
  function rowHtml() {
    var h = '<div class="setting-copy"><div class="setting-label" id="wpk-label">Wallpaper<span class="o55-changed" title="Changed from the default" hidden>' +
      '<span class="pm-status-mark" data-status="change-modified" data-tone="changed" aria-hidden="true"></span><span>Changed</span></span></div>' +
      '<div class="setting-description" id="wpk-desc">Shows behind the panels in every look. Its light or dark print follows the look.</div></div>' +
      '<div class="wpk-gallery" role="radiogroup" aria-labelledby="wpk-label" aria-describedby="wpk-desc">' +
      '<div class="wpk-grid wpk-own">' + tile('look', "Look's own", "Look's own", 'Each look keeps its own background.') + '<p class="wpk-note"></p></div>';   /* not live: each radio already announces itself */
    CAT.families.forEach(function (f) {
      h += '<div class="wpk-fam" aria-hidden="true">' + esc(f.label) + '</div><div class="wpk-grid">';
      f.wallpapers.forEach(function (w) { h += tile(w.id, w.name, w.name + ', ' + f.label, w.description); });
      h += '</div>';
    });
    return h + '</div>';
  }
  function row() { return document.getElementById(ROW_ID); }
  function mine(r) { return r && r.classList.contains('wpk-row') && !!r.querySelector('.wpk-gallery'); }
  function buildRow() {
    var el = document.createElement('div');
    el.className = 'setting-row o55-row wpk-row'; el.id = ROW_ID; el.setAttribute('data-o55-kind', 'gallery'); el.innerHTML = rowHtml();
    syncRow(el);
    return el;
  }
  function mount() {
    if (window.PM51 && window.PM51.rowOwners) window.PM51.rowOwners[ROW_ID] = buildRow;
    var themeRow = document.getElementById('setting-general.visual.theme'); if (!themeRow) return;
    var r = row(); if (mine(r)) { if (warmRow !== r) watchWarm(r); return; }
    var el = buildRow();
    if (r) r.parentNode.replaceChild(el, r);   /* an older picker in the same place */
    else { var after = document.getElementById('setting-general.visual.theme-mode') || themeRow; after.parentNode.insertBefore(el, after.nextSibling); }
    watchWarm(el);
  }
  /* bring the gallery's state up to the choice: the chosen tile, the one tab stop, the Changed mark, the note */
  function sync() { var r = row(); if (mine(r)) syncRow(r); }
  function syncRow(r) {
    var c = choice(), fam = look(), def = lookDefault(fam), w = byId[c];
    r.querySelectorAll('.wpk-tile').forEach(function (t) {
      var on = t.getAttribute('data-wpk-pick') === c;
      if (t.getAttribute('aria-checked') !== String(on)) t.setAttribute('aria-checked', String(on));
      /* The tabIndex property can ask whether a button is focusable, flushing the pending wallpaper restyle.
         Its reflected attribute carries the same keyboard state without a synchronous style read. */
      var tabIndex = on ? '0' : '-1';
      if (t.getAttribute('tabindex') !== tabIndex) t.setAttribute('tabindex', tabIndex);
    });
    r.classList.toggle('is-changed', c !== 'look'); r.querySelector('.o55-changed').hidden = c === 'look';
    var own = r.querySelector('[data-wpk-own]');
    if (def) own.setAttribute('data-wpk-id', def); else own.removeAttribute('data-wpk-id');
    own.setAttribute('data-wpk-own', inNier() && !def ? 'nier' : fam);
    var lookName = inNier() && !def ? 'NieR' : (LOOK_NAMES[fam] || 'This look');
    /* in the opaque looks Settings itself covers most of the wallpaper: say where it shows */
    var note = w ? w.name + ' shows in every look, in its light or dark print.' + (fam === 'glass' ? '' : ' Home and Usage show the most of it.')
      : def ? lookName + ' shows ' + byId[def].name + ' until you choose another.' : lookName + ' keeps its own background until you choose one.';
    var n = r.querySelector('.wpk-note'); if (n.textContent !== note) n.textContent = note;
  }

  document.addEventListener('pointerover', function (e) {
    var t = e.target.closest && e.target.closest('.wpk-row .wpk-tile');
    if (!t || t.contains(e.relatedTarget)) return;
    /* One quiet hover advances its tile outside idle. A sweep replaces that intent; a late decode still checks
       that it is the newest request, with the same cover, scrolling, navigation and epoch guards. */
    warmHover = t; warmInput = performance.now(); warmRefusals = 0; requestIntent(t, 'hover'); queueWarm();
  }, { passive: true });
  document.addEventListener('pointerout', function (e) {
    if (warmHover && warmHover.contains(e.target) && !warmHover.contains(e.relatedTarget)) warmHover = null;
    if (warmIntent && warmIntent.kind === 'hover' && warmIntent.tile.contains(e.target) && !warmIntent.tile.contains(e.relatedTarget)) clearIntent();
  }, { passive: true });
  document.addEventListener('focusin', function (e) {
    var t = e.target.closest && e.target.closest('.wpk-row .wpk-tile');
    if (t && !(warmIntent && warmIntent.tile === t && warmIntent.kind === 'press')) requestIntent(t, 'focus');
  });
  document.addEventListener('focusout', function (e) {
    if (warmIntent && warmIntent.kind === 'focus' && warmIntent.tile.contains(e.target) && !warmIntent.tile.contains(e.relatedTarget)) clearIntent();
  });
  document.addEventListener('pointerdown', function (e) {
    var t = e.target.closest && e.target.closest('.wpk-row .wpk-tile');
    if (t && e.button === 0) requestIntent(t, 'press');
  }, { passive: true });

  /* clicks and keys: one radiogroup across the families */
  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('.wpk-row .wpk-tile'); if (!t) return;
    choose(t.getAttribute('data-wpk-pick'), false);
  });
  document.addEventListener('keydown', function (e) {
    var t = e.target.closest && e.target.closest('.wpk-row .wpk-tile'); if (!t) return;
    var tiles = Array.prototype.slice.call(row().querySelectorAll('.wpk-tile')), i = tiles.indexOf(t), next = -1;
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') next = (i + (e.key === 'ArrowRight' ? 1 : tiles.length - 1)) % tiles.length;
    else if (e.key === 'Home') next = 0; else if (e.key === 'End') next = tiles.length - 1;
    else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {   /* the nearest tile in the next row, by where it is drawn */
      var a = t.getBoundingClientRect(), down = e.key === 'ArrowDown', best = Infinity;
      tiles.forEach(function (o, k) {
        var b = o.getBoundingClientRect(); if (down ? b.top < a.bottom - 2 : b.bottom > a.top + 2) return;
        var d = Math.abs(down ? b.top - a.bottom : a.top - b.bottom) * 4 + Math.abs((b.left + b.right) / 2 - (a.left + a.right) / 2);
        if (d < best) { best = d; next = k; }
      });
      if (next < 0) return;
    } else if (e.key === ' ' || e.key === 'Enter') { requestIntent(t, 'press'); choose(t.getAttribute('data-wpk-pick'), false); e.preventDefault(); return; }
    else return;
    e.preventDefault();
    tiles[next].focus(); choose(tiles[next].getAttribute('data-wpk-pick'), true);
  });

  /* ---- keeping up ---------------------------------------------------------------------------------------------- */
  /* the look changes (theme, NieR Mode): repaint the choice; another writer (glass.js's concept control) changes the
     wallpaper: only the gallery follows, nothing is written back, so no two writers can answer each other */
  /* FO-188: while a look is revealed over the onboarding window (PM_LOOK_HOLD, the onboarding's 11-motion-start.js) the
     repaint waits for the reveal's end */
  function relookHeld() { choice(); apply(); resetWarm(); sync(); }
  new MutationObserver(function (recs) {
    if (window.PM_LOOK_HOLD && window.PM_LOOK_HOLD.after && window.PM_LOOK_HOLD.after(relookHeld)) return;
    var relook = false, was = stale; recs.forEach(function (r) { if (r.attributeName !== 'data-lg-wall') relook = true; });
    choice();
    /* the other writer showed a saved id this build lacks (choice() has just set it back to 'look'): paint the default
       now, not at the other writer's next pass, so no frame shows a missing image */
    if (relook || stale !== was) { apply(); resetWarm(); }
    sync();
  }).observe(root, { attributes: true, attributeFilter: ['data-theme', 'data-o55-nier', 'data-lg-wall', 'data-lg'] });
  /* Settings renders its rows again on many changes: mount the gallery whenever the Theme row is there without it */
  var mountQ = 0;
  function queueMount() { if (!mountQ) mountQ = requestAnimationFrame(function () { mountQ = 0; mount(); }); }
  function watch() {
    new MutationObserver(function () {
      var r = row();
      if (!mine(r)) {
        if (warmRow) { warmRow = null; warmTargets.clear(); if (warmObserver) warmObserver.disconnect(); resetWarm(); }
        if (document.getElementById('setting-general.visual.theme')) queueMount();
      } else if (warmRow !== r) watchWarm(r);
      watchRetainPanel();
    }).observe(document.body, { childList: true, subtree: true });
    watchRetainPanel(); mount();
  }
  /* Only the active Project follows another window's choice. The global key is consumed after a verified seed. */
  window.addEventListener('storage', function (e) {
    var current = context(), projectKey = current.project_id && 'pm7:settings:tome-tabs:v1:' + encodeURIComponent(current.project_id);
    if (e.key === projectKey || e.key === KEY || e.key === null) refresh();
  });
  function refresh() {
    choice();
    if (window.PM12_KIMI && window.PM12_KIMI.syncWallpaperProjection) window.PM12_KIMI.syncWallpaperProjection();
    apply(); sync();
  }

  /* Jared #18 (2026-10-14): the most recent wallpaper decision wins, from either control. NieR Mode's customizer writes
     only its own background (general.visual.nier-background); when that committed value changes, this package hands the
     wallpaper back to the look ('look'), so NieR's choice shows. A pick in this gallery then wins again. This package
     stays the only writer of the wallpaper choice. A NieR preview (the onboarding window's) is not a change: only the
     committed setting counts. */
  function nierBackground() { try { return window.PM51 && typeof PM51.value === 'function' ? String(PM51.value('general.visual.nier-background') || '') : ''; } catch (e) { return ''; } }
  var nierBg = null;
  function hookNier() {
    var N = window.PM_NIER; if (!N || typeof N.onChange !== 'function') return false;
    nierBg = nierBackground();
    N.onChange(function (ev) {
      if (!ev || !(ev.reason === 'background' || (ev.changed && ev.changed.indexOf('background') >= 0))) return;
      var now = nierBackground(); if (now === nierBg) return;
      nierBg = now;
      if (choice() !== 'look') choose('look', false);
    });
    return true;
  }
  if (!hookNier()) { var nierTries = 0; (function retry() { if (hookNier() || ++nierTries > 60) return; setTimeout(retry, 250); })(); }

  mountPrints(); apply();
  if (document.body) watch(); else document.addEventListener('DOMContentLoaded', watch);

  window.PM_WALLPAPERS = {
    version: 'wpk-2026-10-14', key: KEY,
    catalog: function () { return CAT.families.map(function (f) { return { family: f.family, label: f.label, ids: f.wallpapers.map(function (w) { return w.id; }) }; }); },
    /* Consumers of the committed print must not force root style from an attribute observer. Preparation fills this
       immutable catalog cache before publishing data-lg-wall. Unknown is undefined; a print with no image is null. */
    sourceUrl: function (id, mode) {
      if (!id) return null;
      var source = imageUrls.get(id + '-' + (mode || (/-light$/.test(root.getAttribute('data-theme') || '') ? 'light' : 'dark')));
      return source === '' ? null : source;
    },
    choice: choice, shown: shown, paintChoice: function () { return paintedChoice; }, choose: function (c) { return choose(c, false); }, refresh: refresh, stale: function () { return stale; }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', refresh); else refresh();
})();
