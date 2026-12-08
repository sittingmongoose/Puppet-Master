(function () {
  'use strict';
  const G = window, O55 = G.O55, PS = G.PS5, P = G.PipSound;
  if (!O55 || !O55.sound || !P || !PS) return;
  const S = O55.sound;
  const KITS = P.KITS;
  const CH_ORD = { welcome: 0, computer: 1, project: 2, ai: 3, ready: 4 };
  const QUIET_UNLESS_NIER = new Set(['hover', 'ghost', 'tryOn']);
  const WINDOW_OWNS = new Set(['chapter', 'open', 'close', 'next', 'back', 'tap', 'select', 'toggleOn', 'toggleOff', 'warn']);
  const VOCALS = new Set(['wake', 'sleep', 'think', 'happy', 'wink', 'alert', 'cheer', 'crew']);
  const KEEP_CORE = new Set(['nierOn', 'nierOff', 'reboot', 'quest', 'pod', 'glitch', 'callout', 'pointer', 'arrive', 'checkpoint', 'missing', 'interrupt', 'showPointer', 'showInterrupt', 'spot', 'step', 'pickup', 'drop']);
  const WIN_MAP = {
    tap: 'tap', hover: 'hover', select: 'select', toggleOn: 'toggleOn', toggleOff: 'toggleOff',
    next: 'next', back: 'back', open: 'open', close: 'close', warn: 'warn', error: 'warn',
    type: 'key', chapter: 'chapter', reveal: 'open', sheet: 'open', unsheet: 'close',
    phase: 'tick', found: 'sparkle', success: 'sparkle', copy: 'tap', move: 'tap',
    commit: 'power', save: 'sparkle', finish: 'cheer', cheer: 'cheer', celebrate: 'confetti',
    wake: 'wake', string: 'lower', land: 'land', bow: 'cheer', decode: 'decode'
  };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const part = (id) => {
    if (O55.pipStage && O55.pipStage.h && typeof O55.pipStage.h.part === 'function') return O55.pipStage.h.part(id);
    try { if (G.PM_PIP_PARTS && typeof G.PM_PIP_PARTS.get === 'function') return !!G.PM_PIP_PARTS.get(id); } catch (_) {}
    return true;
  };
  const isNier = () => document.documentElement.getAttribute('data-o55-nier') === 'on';
  const currentLookSlug = () => {
    const html = document.documentElement;
    if (html.getAttribute('data-o55-nier') === 'on') return 'nier-' + (html.getAttribute('data-o55-nier-mode') === 'light' ? 'light' : 'dark');
    return html.getAttribute('data-theme') || 'basic-dark';
  };
  const tourRunning = () => !!(O55.tour && O55.tour.st && O55.tour.st.running);
  const onbActive = () => !tourRunning() && !!(O55.S && (O55.S.open || (O55.S.root && O55.S.root.classList.contains('o55-closing'))));
  const logSound = (event, played) => {
    S.log.push({ t: Math.round(performance.now()), event, kit: P.kit, muted: P.muted, played: !!played, source: 'pipsound' });
    if (S.log.length > 400) S.log.shift();
  };

  let wantBed = 0, switching = false, pendingCh = null, claimSting = false;

  function syncChatMute() {
    const cs = G.PM56_SOUND;
    if (!cs) return;
    if (typeof cs.setMuted === 'function' && !!cs.muted !== !!S.muted) cs.setMuted(!!S.muted);
    if (typeof cs.setVolume === 'function') cs.setVolume(P.volume('sfx'));
  }

  const origSetMuted = P.setMuted.bind(P);
  P.setMuted = function setMuted(m) {
    const ok = S.setMuted(!!m, 'soundmenu');
    if (S.muted && typeof S.hushSfx === 'function') S.hushSfx();
    P._syncMuted(!!S.muted);
    syncChatMute();
    syncMusic();
    paintBarButton();
    return ok !== false && S.muted === !!m;
  };

  function syncMuteFromCore() {
    if (S.muted && typeof S.hushSfx === 'function') S.hushSfx();
    P._syncMuted(!!S.muted);
    syncChatMute();
    syncMusic();
    paintBarButton();
  }

  function registerBridgeMusic() {
    if (!S.pip || typeof S.pip.registerMusic !== 'function') return;
    KITS.forEach((kn) => {
      S.pip.registerMusic('pip-' + kn, {
        start() {
          P.unlock();
          P.loop('bed', 1);
          return {
            level(name, level) { if (name !== 'bed') P.loop(name, level); },
            stop() { if (!switching) P.loop('bed', 0); }
          };
        }
      });
    });
  }

  function syncMusic() {
    const enabled = wantBed > 0.001 && part('setup-music') && !S.muted;
    const pip = S.pip;
    if (!enabled) {
      if (pip && typeof pip.stopMusic === 'function') pip.stopMusic(0.3);
      P.loop('bed', 0);
      return;
    }
    const wantId = 'pip-' + P.kit;
    if (pip && typeof pip.music === 'function') {
      const cur = pip.playing && pip.playing().music;
      if (cur !== wantId) {
        switching = true;
        try { pip.music(wantId); } finally { switching = false; }
      }
      if (pip.playing && pip.playing().music === wantId) {
        P.unlock();
        P.loop('bed', 1);
      }
      return;
    }
    P.loop('bed', wantBed);
  }

  function syncLook(silent) {
    const slug = currentLookSlug();
    if (slug !== P.theme) P.setTheme(slug, { silent: silent == null ? !onbActive() : !!silent });
    syncMusic();
  }

  function syncReduced() {
    const red = !!(O55.motion && typeof O55.motion.reduced === 'function' && O55.motion.reduced());
    P.setReduced(red);
  }

  function voiceTiming(text, opts) {
    const o = opts || {};
    const kit = o.kit ? P.kitOf(o.kit) : P.kit;
    const V = PS.voice.VOX[kit] || PS.voice.VOX.friendly;
    return PS.voice.timing(V, text, o.mood, o.crew);
  }

  const origPlay = S.play;
  S.play = function play(event, opts) {
    if (onbActive() && !KEEP_CORE.has(event) && WIN_MAP[event]) {
      const mapped = WIN_MAP[event];
      const o = Object.assign({}, opts || {});
      if (mapped === 'next' && pendingCh != null && !claimSting) o.chapter = pendingCh;
      if (mapped === 'next' || mapped === 'back' || mapped === 'chapter') { pendingCh = null; claimSting = false; }
      if (QUIET_UNLESS_NIER.has(mapped) && !isNier()) { logSound(event, false); return false; }
      const ok = P.play(mapped, o);
      logSound(event, ok);
      return ok;
    }
    return origPlay.apply(S, arguments);
  };

  const origSetContext = S.setContext;
  S.setContext = function setContext(o) {
    origSetContext.apply(S, arguments);
    if (!o || !o.chapter || /^tour/.test(String(o.chapter))) return;
    const ch = CH_ORD[o.chapter];
    if (ch == null) return;
    pendingCh = ch;
    claimSting = o.sting === false;
    P.progress({ index: o.step != null ? o.step : undefined });
    if (claimSting) P.progress({ chapter: ch });
  };

  if (O55.pipVoice) {
    O55.pipVoice._bridged = true;
    O55.pipVoice.play = function play(name, opts) {
      const op = Object.assign({}, opts || {});
      if (op.chapter != null) P.progress({ chapter: op.chapter });
      if (WINDOW_OWNS.has(name)) return false;
      if (QUIET_UNLESS_NIER.has(name) && !isNier()) return false;
      if (VOCALS.has(name) && !part('setup-voice')) return false;
      const ok = P.play(name, op);
      if (ok) logSound('pip:' + name, true);
      return ok;
    };
    O55.pipVoice.say = function say(text, opts) {
      const op = opts || {};
      if (!part('setup-voice')) {
        P.hush();
        return voiceTiming(text, op);
      }
      return P.say(text, op);
    };
    O55.pipVoice.sayTiming = function sayTiming(text, opts) {
      return voiceTiming(text, opts);
    };
    O55.pipVoice.hush = function hush() {
      P.hush();
      if (S.pip && typeof S.pip.hush === 'function') S.pip.hush();
    };
    O55.pipVoice.loop = function loop(name, level) {
      level = clamp(+level || 0, 0, 1);
      if (name === 'bed') {
        wantBed = level;
        syncMusic();
        return;
      }
      P.loop(name, level);
    };
    O55.pipVoice.setTheme = function setTheme(theme) {
      P.setTheme(theme, { silent: !onbActive() });
      syncMusic();
    };
    O55.pipVoice.progress = function progress(s) {
      P.progress(s || {});
    };
  }

  const SPK_BASE = '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/>';
  const SPK_ON = '<path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M19 5a9.5 9.5 0 0 1 0 14"/>';
  const SPK_OFF = '<line x1="22" y1="9" x2="16" y2="15"/><line x1="16" y1="9" x2="22" y2="15"/>';
  function barGlyph(on) {
    return '<svg class="pm-sound-ico" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + SPK_BASE + (on ? SPK_ON : SPK_OFF) + '</svg>';
  }

  function paintBarButton() {
    const btn = document.getElementById('pmSoundBtn');
    if (!btn) return;
    const on = !S.muted;
    btn.classList.toggle('is-muted', !on);
    btn.setAttribute('data-sound', on ? 'on' : 'off');
    btn.setAttribute('aria-label', on ? 'Sound: on' : 'Sound: off');
    btn.title = on ? 'Sound (on)' : 'Sound (off)';
    const html = barGlyph(on);
    if (btn._pmSoundHtml !== html) { btn._pmSoundHtml = html; btn.innerHTML = html; }
  }

  function keepNextToTheme() {
    const wrap = document.getElementById('pmSoundWrap');
    const themeWrap = document.getElementById('themeMenuWrap');
    if (wrap && themeWrap && wrap.parentNode === themeWrap.parentNode && wrap.nextElementSibling !== themeWrap) {
      themeWrap.parentNode.insertBefore(wrap, themeWrap);
      if (G.PM_TB_DENSITY && typeof G.PM_TB_DENSITY.schedule === 'function') G.PM_TB_DENSITY.schedule();
    }
  }

  function wireBarButton() {
    const btn = document.getElementById('pmSoundBtn');
    keepNextToTheme();
    const bar = document.querySelector('.title-bar');
    if (bar && !bar._pmSoundOrderObs && typeof MutationObserver === 'function') {
      bar._pmSoundOrderObs = new MutationObserver(keepNextToTheme);
      bar._pmSoundOrderObs.observe(bar, { childList: true });
    }
    if (!btn || btn._pmSoundWired) return;
    btn._pmSoundWired = true;
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      if (G.PM_TB_SEARCH && G.PM_TB_SEARCH.close) G.PM_TB_SEARCH.close();
      if (G.PipSoundMenu) G.PipSoundMenu.toggle(btn);
    });
    paintBarButton();
  }

  registerBridgeMusic();
  P._syncMuted(!!S.muted);
  syncLook(true);
  syncReduced();

  P.on('volume', (d) => {
    if (!d) return;
    if (d.name === 'voice' && d.value <= 0.001 && S.pip && typeof S.pip.hush === 'function') S.pip.hush();
    if (d.name === 'sfx') {
      if (d.value <= 0.001 && typeof S.hushSfx === 'function') S.hushSfx();
      if (G.PM56_SOUND && typeof G.PM56_SOUND.setVolume === 'function') G.PM56_SOUND.setVolume(d.value);
    }
  });

  G.addEventListener('o55:sound', syncMuteFromCore);
  G.addEventListener('pm7.pip-parts.changed', () => {
    if (!part('setup-voice')) P.hush();
    syncMusic();
  });
  G.addEventListener('o55:onboarding', (e) => {
    if (G.PipSoundMenu) G.PipSoundMenu.close();
    const ty = e && e.detail && e.detail.type;
    if (ty === 'opened') syncLook(true);
    else if (ty === 'closed' || ty === 'finished' || ty === 'skipped') {
      wantBed = 0;
      syncMusic();
    }
  });
  G.addEventListener('pm-theme-change', () => syncLook());
  G.addEventListener('o55:nier', () => syncLook());
  ['pointerdown', 'keydown'].forEach((ev) => document.addEventListener(ev, () => {
    if (wantBed > 0.001) setTimeout(syncMusic, 0);
  }, { capture: true, passive: true }));

  if (typeof MutationObserver === 'function') {
    new MutationObserver(() => {
      syncLook();
      syncReduced();
    }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-o55-nier', 'data-o55-nier-mode', 'data-motion'] });
  }

  const onReady = () => {
    registerBridgeMusic();
    syncMuteFromCore();
    syncLook(true);
    syncReduced();
    wireBarButton();
    setTimeout(wireBarButton, 0);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', onReady, { once: true });
  else onReady();

  void origSetMuted;
})();
