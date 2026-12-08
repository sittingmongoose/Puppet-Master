(function (G) {
  'use strict';
  const LOOK = { friendly: 'Friendly', glass: 'Glass', basic: 'Basic', phosphor: 'Retro Dark', teletype: 'Retro Light', nier: 'NieR' };
  const svg = (d, sz) => `<svg class="psm-ico" width="${sz || 16}" height="${sz || 16}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const IC = {
    check: svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>', 14),
    juke: svg('<path d="M4 7h3.5c5 0 5 10 10 10H20"/><path d="M4 17h3.5c1.6 0 2.7-1 3.6-2.4M14 9.4C14.9 8 16 7 17.5 7H20"/><path d="M17.5 4.5L20 7l-2.5 2.5M17.5 14.5L20 17l-2.5 2.5"/>'),
    next: svg('<path d="M6 5l9 7-9 7z"/><path d="M18 5v14"/>', 14),
    bars: '<span class="psm-bars" aria-hidden="true"><i class="psm-bar psm-bar-1"></i><i class="psm-bar psm-bar-2"></i><i class="psm-bar psm-bar-3"></i></span>'
  };
  let el = null, anchor = null, shown = false, inOnb = false, dlgObs = null;
  const P = () => G.PipSound;
  const pct = (v) => Math.round(Math.max(0, Math.min(1, v)) * 100);

  function focusables() {
    if (!el) return [];
    return Array.from(el.querySelectorAll('button, input, [tabindex]:not([tabindex="-1"])'))
      .filter((n) => !n.hidden && !n.disabled && !n.closest('[hidden]') && n.getClientRects().length);
  }

  function isForeignDialog(n) {
    if (!n || n.nodeType !== 1 || n === el) return false;
    if (inOnb && n.id === 'pm-o55-onboarding') return false;
    if (n.id === 'pipe-pop' || n.getAttribute('role') === 'dialog' || n.getAttribute('aria-modal') === 'true') return true;
    return !!(n.querySelector && n.querySelector('#pipe-pop, [role="dialog"], [aria-modal="true"]'));
  }

  function build() {
    el = document.createElement('div');
    el.className = 'psm-menu';
    el.id = 'psmMenu';
    el.hidden = true;
    el.setAttribute('role', 'group');
    el.setAttribute('aria-label', 'Sound');
    el.setAttribute('data-pm-hover-exempt', 'true');
    el.innerHTML = `<div class="psm-seg" role="radiogroup" aria-label="Sound">`
      + `<button type="button" class="psm-seg-btn" role="radio" data-psm-sound="on">Sound on</button>`
      + `<button type="button" class="psm-seg-btn" role="radio" data-psm-sound="off">Off</button>`
      + `</div>`
      + `<div class="psm-divider" aria-hidden="true"></div>`
      + [['music', 'Music'], ['sfx', 'Effects'], ['voice', 'Pip']].map(([k, t]) => `<label class="psm-slider"><span class="psm-slider-lbl">${t}</span><input class="psm-range" type="range" min="0" max="100" step="1" data-psm-vol="${k}" aria-label="${t} volume"></label>`).join('')
      + `<div class="psm-divider" aria-hidden="true"></div>`
      + `<div class="psm-head"><span>Song</span><span data-psm-look></span></div>`
      + `<div class="psm-songs" data-psm-songs role="radiogroup" aria-label="Song"></div>`
      + `<div class="psm-divider" aria-hidden="true"></div>`
      + `<button type="button" class="psm-item psm-juke" role="switch" data-psm-juke>${IC.juke}<span class="psm-name">Jukebox</span><span class="psm-meta" data-psm-juke-state></span></button>`
      + `<div class="psm-item psm-now" data-psm-now hidden><span class="psm-mark">${IC.bars}</span><span class="psm-name" data-psm-now-name></span><span class="psm-meta" data-psm-now-look></span></div>`
      + `<button type="button" class="psm-item psm-skip" data-psm-skip hidden>${IC.next}<span class="psm-name">Next song</span></button>`;
    document.body.appendChild(el);
    el.addEventListener('click', onClick);
    ['keydown', 'keyup', 'keypress'].forEach((ev) => {
      el.addEventListener(ev, (e) => {
        if (shown && inOnb) e.stopPropagation();
      });
    });
    el.addEventListener('keydown', (e) => {
      if (!shown) return;
      if (e.key === 'ArrowRight' || e.key === 'ArrowDown' || e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
        const radio = e.target && e.target.closest && e.target.closest('[role="radio"]');
        const group = radio && radio.closest('[role="radiogroup"]');
        if (radio && group && el.contains(group)) {
          const items = Array.from(group.querySelectorAll('[role="radio"]'))
            .filter((n) => !n.hidden && !n.disabled && n.getClientRects().length);
          const idx = items.indexOf(radio);
          if (idx >= 0 && items.length > 1) {
            e.preventDefault();
            const dir = (e.key === 'ArrowRight' || e.key === 'ArrowDown') ? 1 : -1;
            activate(items[(idx + dir + items.length) % items.length], true);
          }
          return;
        }
      }
      if (e.key !== 'Tab') return;
      const f = focusables();
      if (!f.length) return;
      const first = f[0], last = f[f.length - 1], cur = document.activeElement;
      if (inOnb) {
        if (e.shiftKey && (cur === first || !el.contains(cur))) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && (cur === last || !el.contains(cur))) { e.preventDefault(); first.focus(); }
        return;
      }
      if (e.shiftKey && cur === first) { e.preventDefault(); hide(true); }
      else if (!e.shiftKey && cur === last) {
        e.preventDefault();
        hide(false);
        const nxt = document.getElementById('themeSelect');
        if (nxt && nxt.getClientRects().length) { try { nxt.focus(); } catch (_) {} }
        else if (anchor) { try { anchor.focus(); } catch (_) {} }
      }
    });
    el.addEventListener('input', (e) => {
      const k = e.target.dataset && e.target.dataset.psmVol;
      if (k && P()) {
        P().volume(k, +e.target.value / 100);
        e.target.style.setProperty('--psm-fill', e.target.value + '%');
      }
    });
    el.addEventListener('change', (e) => {
      const k = e.target.dataset && e.target.dataset.psmVol;
      const S = P();
      if (!S) return;
      if (k === 'sfx' && S.volume('sfx') > 0.001) S.play('select');
      else if (k === 'voice' && S.volume('voice') > 0.001) S.say('Like this?', { mood: 'wonder' });
    });
    document.addEventListener('pointerdown', (e) => {
      if (shown && !el.contains(e.target) && !(anchor && anchor.contains(e.target))) hide();
    }, true);
    document.addEventListener('focusin', (e) => {
      if (shown && !el.contains(e.target) && !(anchor && anchor.contains(e.target))) hide();
    }, true);
    document.addEventListener('keydown', (e) => {
      if (shown && e.key === 'Escape') { e.stopPropagation(); e.preventDefault(); hide(true); }
    }, true);
    if (typeof MutationObserver === 'function') {
      dlgObs = new MutationObserver((ms) => {
        if (!shown) return;
        for (let i = 0; i < ms.length; i++) {
          const added = ms[i].addedNodes;
          for (let j = 0; j < added.length; j++) {
            if (isForeignDialog(added[j])) { hide(); return; }
          }
        }
      });
    }
    G.addEventListener('resize', () => { if (shown) place(); });
    if (P()) ['mute', 'song', 'jukebox', 'look', 'music', 'volume', 'unlock'].forEach((t) => P().on(t, () => { if (shown) sync(); }));
  }

  function activate(b, focusAfter) {
    const S = P();
    if (!b || !S) return;
    let refocusSong = null;
    if (b.dataset.psmSound) {
      const wantOff = b.dataset.psmSound === 'off';
      const wasMuted = S.muted;
      S.unlock();
      const ok = S.setMuted(wantOff);
      if (ok !== false && wasMuted && !S.muted) S.play('toggleOn');
    }
    else if (b.dataset.psmSong) { refocusSong = b.dataset.psmSong; S.unlock(); S.setSong(refocusSong); }
    else if (b.dataset.psmJuke != null) { S.unlock(); S.setJukebox(!S.jukebox); S.play(S.jukebox ? 'toggleOn' : 'toggleOff'); }
    else if (b.dataset.psmSkip != null) { S.skip(); }
    sync();
    if (focusAfter) {
      const target = refocusSong ? el.querySelector(`[data-psm-song="${refocusSong}"]`) : b;
      if (target) try { target.focus({ preventScroll: true }); } catch (_) {}
    }
  }

  function onClick(e) {
    e.stopPropagation();
    activate(e.target.closest('button'), false);
  }

  function sync() {
    if (!el || !P()) return;
    const S = P(), on = !S.muted;
    const activeSong = el.contains(document.activeElement) && document.activeElement.dataset && document.activeElement.dataset.psmSong;
    el.querySelectorAll('[data-psm-sound]').forEach((b) => b.setAttribute('aria-checked', String((b.dataset.psmSound === 'on') === on)));
    el.querySelectorAll('[data-psm-vol]').forEach((r) => {
      const v = pct(S.volume(r.dataset.psmVol));
      if (+r.value !== v && document.activeElement !== r) r.value = v;
      r.style.setProperty('--psm-fill', v + '%');
    });
    el.querySelector('[data-psm-look]').textContent = LOOK[S.kit] || '';
    const list = S.songs();
    el.querySelector('[data-psm-songs]').innerHTML = list.map((s) => `<button type="button" class="psm-item psm-song" role="radio" aria-checked="${s.chosen}" data-psm-song="${s.id}"${s.playing && on ? ' data-playing' : ''}><span class="psm-mark">${s.playing && on ? IC.bars : s.chosen ? IC.check : ''}</span><span class="psm-name">${s.title}</span>${s.isDefault ? '<span class="psm-meta">Default</span>' : ''}</button>`).join('');
    if (activeSong) {
      const keep = el.querySelector(`[data-psm-song="${activeSong}"]`);
      if (keep) try { keep.focus({ preventScroll: true }); } catch (_) {}
    }
    const j = el.querySelector('[data-psm-juke]');
    j.setAttribute('aria-checked', String(S.jukebox));
    el.querySelector('[data-psm-juke-state]').textContent = S.jukebox ? 'On' : '';
    el.querySelector('[data-psm-skip]').hidden = !S.jukebox;
    const cur = S.song(), nowEl = el.querySelector('[data-psm-now]'), tr = S.transport();
    nowEl.hidden = !(S.jukebox && on && tr.playing);
    el.querySelector('[data-psm-now-name]').textContent = cur.title;
    el.querySelector('[data-psm-now-look]').textContent = LOOK[cur.kit] || '';
    el.toggleAttribute('data-off', !on);
    if (shown) place();
  }

  function place() {
    if (!anchor || !el) return;
    const prevScroll = el.scrollTop;
    const host = el.parentNode;
    const inHost = !!(host && host !== document.body && host.nodeType === 1);
    const pad = inHost ? 6 : 8, gap = 6;
    let bw, bh, aLeft, aTop, aRight, aBottom;
    if (inHost) {
      bw = host.clientWidth;
      bh = host.clientHeight;
      let ax = 0, ay = 0, cur = anchor;
      while (cur && cur !== host) {
        ax += cur.offsetLeft;
        ay += cur.offsetTop;
        const op = cur.offsetParent;
        if (op && op !== host) {
          ax += op.clientLeft - op.scrollLeft;
          ay += op.clientTop - op.scrollTop;
        }
        cur = op;
      }
      if (cur === host) {
        aLeft = ax;
        aTop = ay;
        aRight = ax + anchor.offsetWidth;
        aBottom = ay + anchor.offsetHeight;
      } else {
        const r = anchor.getBoundingClientRect();
        const hr = host.getBoundingClientRect();
        const sx = host.offsetWidth ? hr.width / host.offsetWidth : 1;
        const sy = host.offsetHeight ? hr.height / host.offsetHeight : 1;
        aLeft = (r.left - hr.left) / sx - host.clientLeft;
        aTop = (r.top - hr.top) / sy - host.clientTop;
        aRight = (r.right - hr.left) / sx - host.clientLeft;
        aBottom = (r.bottom - hr.top) / sy - host.clientTop;
      }
    } else {
      const r = anchor.getBoundingClientRect();
      bw = document.documentElement.clientWidth;
      bh = document.documentElement.clientHeight;
      aLeft = r.left;
      aTop = r.top;
      aRight = r.right;
      aBottom = r.bottom;
    }
    el.style.maxHeight = 'none';
    const w = el.offsetWidth || 272;
    const fullH = Math.ceil(Math.max(el.offsetHeight || 0, (el.scrollHeight || 0) + 2));
    const left = Math.max(pad, Math.min(bw - w - pad, aRight - w));
    const below = bh - aBottom - gap - pad;
    const above = aTop - gap - pad;
    let top, maxH;
    if (below >= fullH) {
      top = aBottom + gap;
      maxH = below;
    } else if (above >= fullH) {
      top = aTop - fullH - gap;
      maxH = above;
    } else {
      const avail = Math.max(120, bh - pad * 2);
      const wantH = Math.min(fullH, avail);
      top = Math.max(pad, Math.min(aBottom + gap, bh - wantH - pad));
      maxH = Math.max(120, bh - top - pad);
    }
    el.style.maxHeight = Math.round(maxH) + 'px';
    el.style.left = Math.round(left) + 'px';
    el.style.top = Math.round(top) + 'px';
    el.style.setProperty('--psm-ox', Math.round((((aLeft + aRight) / 2 - left) / w) * 100) + '%');
    if (prevScroll) el.scrollTop = prevScroll;
  }

  function show(a) {
    if (!a || !P()) return;
    if (!el) build();
    const win = a.closest && a.closest('#pm-o55-onboarding .o55-win');
    const nextInOnb = !!win;
    if (!nextInOnb && typeof G.PM_TB_CLOSE_MENUS === 'function') G.PM_TB_CLOSE_MENUS('pipsound');
    if (anchor && anchor !== a) anchor.setAttribute('aria-expanded', 'false');
    const host = win || document.body;
    if (el.parentNode !== host) host.appendChild(el);
    anchor = a;
    inOnb = nextInOnb;
    shown = true;
    el.hidden = false;
    el.scrollTop = 0;
    if (dlgObs) dlgObs.observe(document.body, { childList: true });
    sync();
    a.setAttribute('aria-expanded', 'true');
    a.setAttribute('aria-controls', 'psmMenu');
    const S = P();
    S.unlock();
    S.play('tap');
    const f = focusables();
    const first = el.querySelector('[data-psm-sound="on"]') || f[0];
    if (first) try { first.focus({ preventScroll: true }); } catch (_) {}
  }

  function hide(focus) {
    if (!el || !shown) return;
    const wasInOnb = inOnb;
    shown = false;
    inOnb = false;
    if (dlgObs) dlgObs.disconnect();
    el.hidden = true;
    if (el.parentNode !== document.body) document.body.appendChild(el);
    const ret = anchor && anchor.isConnected ? anchor : (wasInOnb ? document.querySelector('#pm-o55-onboarding .o55-sound') : null);
    if (ret) {
      ret.setAttribute('aria-expanded', 'false');
      if (focus) try { ret.focus(); } catch (_) {}
    }
  }

  G.PipSoundMenu = {
    toggle(a) { if (shown && anchor === a) hide(); else show(a); },
    open: show,
    close: hide,
    sync,
    place,
    focusables,
    get isOpen() { return shown; },
    get anchor() { return anchor; }
  };
})(window);
