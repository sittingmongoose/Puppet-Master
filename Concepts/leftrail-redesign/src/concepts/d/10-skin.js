/* Apply the skin to the three panels. Every pass is idempotent (a second pass changes nothing), so a MutationObserver
   can re-run it whenever the shell redraws part of a panel, and only a real change (a status word the shell rewrote)
   produces a mutation, which is also when the status animates. */

const STATUS_SEL = '.pm-chip, .sh-pill, .pm7-post-state';
const DOT_SEL = '.sh-dot, .dot';
const LABEL_SEL = '.sh-hlabel, .sh-title, .pm-sumcard-h';
const ROW_SEL = '.sh-chg-h, .sh-ctr-h, .sh-wt-h, .sh-commit-h, .sh-stage-h, .fm-changerow, .fm-openrow, .sh-shelf > .sh-head[data-collapse]';

function applyLabels(root) {
  /* a head's summary phrase starts with a capital ("Healthy · 0 in / 2 out · 12s") */
  root.querySelectorAll('.sh-hcount').forEach(el => {
    const host = el.querySelector(':scope > .hc-full') || el;
    const t = ownText(host);
    if (t && /^[a-z]/.test(t) && stateOfWord(t)) setOwnText(host, capFirst(t));
  });
  root.querySelectorAll('.sh-wt-h > .sh-branch').forEach(el => { const t = ownText(el); if (t && !/[a-z]/.test(t)) setOwnText(el, sentence(t)); });
  root.querySelectorAll(LABEL_SEL).forEach(el => {
    const t = ownText(el);
    if (!t) return;
    const s = WORDS[t] || sentence(t);
    if (s !== t) setOwnText(el, s);
  });
}

/* whole-text replacements anywhere in a panel (abbreviations, ASCII arrows, "+ " button prefixes) */
function applyWords(root) {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const hits = [];
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const t = n.nodeValue.trim();
    if (t && WORDS[t] && n.parentElement && !n.parentElement.closest('.pm6-tb-menu')) hits.push(n);
  }
  const walker2 = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  for (let n = walker2.nextNode(); n; n = walker2.nextNode()) {
    if (n.parentElement && n.parentElement.closest('code, kbd, pre, samp')) continue;
    let v = n.nodeValue;
    for (const [rx, rep] of PHRASES) { rx.lastIndex = 0; if (rx.test(v)) { rx.lastIndex = 0; v = v.replace(rx, rep); } }
    if (v !== n.nodeValue) { const orig = n.nodeValue; n.nodeValue = v; remember(() => { n.nodeValue = orig; }); }
  }
  hits.forEach(n => {
    const el = n.parentElement, t = n.nodeValue.trim(), lead = (n.nodeValue.match(/^\s*/) || [''])[0];
    const orig = n.nodeValue;
    n.nodeValue = lead + WORDS[t];
    remember(() => { if (n.isConnected || n.parentNode) n.nodeValue = orig; });
    if (/^\+ /.test(t) && el.matches('button, .pm-btn') && !el.querySelector(':scope > .d-plus')) {
      inject(el, PMR.icon('plus', 'd-plus'), el.firstChild);
    }
  });
}

function chipWord(el) {
  const full = el.querySelector(':scope > .chip-full');
  return { host: full || el, word: full ? full.textContent.trim() : ownText(el) };
}
function applyChips(root, animate) {
  root.querySelectorAll(STATUS_SEL).forEach(el => {
    if (el.closest('.sh-cmpid')) { setAttr(el, 'data-d-st', 'token'); return; }   // compose identity: words, not states
    const { host, word } = chipWord(el);
    if (!word) return;
    if (el._dSeen === word) return;                                                // nothing changed since the last pass
    const changed = el._dSeen != null;
    const st = stateOfChip(el, word);
    const shown = metaWords(capFirst(word));                                        // "In use · 3 containers", not "3 ctr"
    if (shown !== word) setOwnText(host, shown);
    el._dSeen = shown;
    if (el.getAttribute('data-d-st') !== st) setAttr(el, 'data-d-st', st);
    const isCount = st === 'info' && /^\d/.test(word);
    let gl = el.querySelector(':scope > .d-gl');
    if (isCount) { if (gl) gl.remove(); return; }
    if (!gl) gl = inject(el, glyph(st), el.firstChild);
    else if (gl.getAttribute('data-gl') !== st) { gl.setAttribute('data-gl', st); gl.innerHTML = svgFor(st); }
    if (changed && animate) statusPop(el, gl);
  });
}

function applyDots(root) {
  root.querySelectorAll(DOT_SEL).forEach(el => {
    if (el.closest('.sh-graph, .sh-gn') || el.classList.contains('fm-dirty')) return;
    let st = stateOfDot(el);
    if (el.closest('[data-pane="branches"]')) st = st === 'live' ? 'current' : st === 'warn' ? 'stash' : st;
    const foot = el.closest('.fm-footstat, .fm-indexchip');
    if (foot) st = foot.classList.contains('warn') ? 'warn' : 'live';
    if (el.getAttribute('data-gl') === st && el.classList.contains('d-dot')) return;
    if (!el.classList.contains('d-dot')) {
      const html = el.innerHTML;
      addClass(el, 'd-dot'); addClass(el, 'd-gl');
      remember(() => { el.innerHTML = html; });
    }
    setAttr(el, 'data-d-st', st);
    setAttr(el, 'data-gl', st);
    el.innerHTML = svgFor(st);
  });
}

function applyBadges(root) {
  root.querySelectorAll('.fm-gitbadge').forEach(el => { if (!/^[MADCQ?]$/.test(el.textContent.trim())) addClass(el, 'd-word'); });
}

/* the banner's status line: one full phrase, no capsule */
function applyBanner(panel) {
  const st = panel.querySelector('.sh-banner > .sh-bstatus');
  if (!st) return;
  const full = st.querySelector('.sh-bfull'), short = st.querySelector('.sh-bshort');
  const pick = panel.id === 'panel-source' ? (short || full) : (full || short);
  if (pick) addClass(pick, 'd-show');
}

/* the Docker context field: name on the first line, the endpoint under it */
function applyContext(panel) {
  panel.querySelectorAll('.sh-ctx .pm6-tb-menu-label').forEach(lab => {
    if (lab.querySelector('.d-ctxname')) return;
    const text = lab.textContent.trim();
    const m = /^(.*?)\s+[—–-]\s+(.*)$/.exec(text);
    if (!m) return;
    const orig = Array.from(lab.childNodes);
    const name = PMR.h('span.d-ctxname', { text: m[1] }), path = PMR.h('span.d-ctxpath', { text: m[2] });
    lab.textContent = '';
    lab.append(name, path);
    remember(() => { if (lab.contains(name)) { lab.textContent = ''; orig.forEach(n => lab.appendChild(n)); } });
  });
}

/* the Owner filter (F3-622, W-075): one chat-style dropdown of All and the owner classes. Several classes can be chosen
   at once and a row shows when its class is any of them (W-075: within a dimension the choices are OR'd; owner,
   2026-10-10). Picking a class checks or clears it and the menu stays open; All clears them all and closes; every class
   chosen is All again. The trigger names the class chosen, or the classes while they fit on it, else how many.
   classes = [[value, label]]; onChange(chosen) filters, an empty set meaning All. */
function ownerFilter(menuId, hover, classes, start, onChange) {
  const chosen = new Set(start);
  const value = PMR.h('span.d-select-v');
  const trig = PMR.h('button', { type: 'button', class: 'd-select', 'aria-haspopup': 'menu', 'aria-expanded': 'false' },
    PMR.icon('filter', 'd-select-ico'), PMR.h('span.d-select-k', { text: 'Owner' }), value, PMR.icon('chevD', 'd-select-chev'));
  PMR.hover(trig, hover[0], hover[1]);
  const show = () => {
    const names = classes.filter(c => chosen.has(c[0])).map(c => c[1]);
    const all = names.length ? names.join(', ') : 'All';
    value.textContent = all;
    trig.setAttribute('aria-label', 'Owner: ' + all);
    if (names.length > 1 && visible(trig) && trig.scrollWidth > trig.clientWidth + .5) value.textContent = names.length + ' owners';
  };
  show();
  trig.addEventListener('click', ev => {
    ev.preventDefault(); ev.stopPropagation();
    const items = [{ label: 'All', value: '', checked: !chosen.size, closes: true }]
      .concat(classes.map(c => ({ label: c[1], value: c[0], checked: chosen.has(c[0]) })));
    PMR.menu.toggle({ id: menuId, label: 'Owner', multi: true, groups: [{ items }] }, trig, {
      width: Math.max(220, Math.round(trig.getBoundingClientRect().width)),
      onPick: it => {
        if (!it.value) chosen.clear();
        else if (it.checked) chosen.add(it.value);
        else chosen.delete(it.value);
        if (chosen.size === classes.length) chosen.clear();
        items.forEach(x => { x.checked = x.value ? chosen.has(x.value) : !chosen.size; });
        show();
        onChange(chosen);
      },
    });
  });
  PMR.menu.keys(trig);
  return { trig, reset() { chosen.clear(); show(); onChange(chosen); } };
}

/* the worktrees' Owner filter: the shell's chip row (one class at a time) gives way to the Owner dropdown, which filters
   the worktree rows itself; it starts from the chip the shell had chosen, and the rows go back to that chip's filter */
function applyWorktreeFilter(panel) {
  const chips = panel.querySelector('.sh-wtchips');
  if (!chips || chips._dFilter) return;
  const btns = Array.from(chips.querySelectorAll('.pm-chipbtn[data-wtf]'));
  if (!btns.length) return;
  const labelOf = b => { const f = b.querySelector('.wt-full'); const t = (f ? f.textContent : b.textContent).trim(); return OWNER[t] || t; };
  const classes = btns.filter(b => b.getAttribute('data-wtf') !== 'all').map(b => [b.getAttribute('data-wtf'), labelOf(b)]);
  const shell = (btns.find(b => b.classList.contains('active')) || btns[0]).getAttribute('data-wtf');
  const was = new Map();
  const f = ownerFilter('d-wt-owner', ['Filter worktrees by owner', 'Threads, the orchestrator, agents or manual worktrees; choose several to see them together'],
    classes, shell && shell !== 'all' ? [shell] : [], chosen => {
      const shown = [];
      panel.querySelectorAll('.sh-wt[data-owner]').forEach(r => {
        if (!was.has(r)) was.set(r, r.classList.contains('pm-hidden'));
        const on = !chosen.size || chosen.has(r.getAttribute('data-owner'));
        if (on && r.classList.contains('pm-hidden')) shown.push(r);
        r.classList.toggle('pm-hidden', !on);
      });
      if (shown.length) { midFitAll(panel); cascade(shown.filter(visible), { max: 8 }); }
    });
  const row = PMR.h('div.d-wtfilter', f.trig);
  inject(chips.parentNode, row, chips);
  addClass(chips, 'd-hidden');
  chips._dFilter = true;
  remember(() => { was.forEach((hidden, r) => r.classList.toggle('pm-hidden', hidden)); delete chips._dFilter; });
}

/* NieR's cursor (ink bar + square cursor) follows the rail's hook class on rows */
function applyRows(root) { root.querySelectorAll(ROW_SEL).forEach(el => addClass(el, 'pmr-cur')); }

/* the shell's sprout dropdowns in these panels open as the chat-style PMR.menu; a pick clicks the shell's own item, so
   its handlers (selection, label, PM_DEMO action) run exactly as before */
function shellMenuDef(menu) {
  const items = Array.from(menu.querySelectorAll('.pm6-tb-menu-item')).map((it, i) => {
    const meta = it.querySelector('.pm6-tb-menu-meta');
    const own = Array.from(it.childNodes).filter(n => n.nodeType === 3).map(n => n.nodeValue).join('').trim() || (it.getAttribute('data-label') || '').trim();
    const label = own || it.textContent.trim();
    const def = { label: WORDS[label] || label, value: String(i), selected: it.classList.contains('is-selected'), meta: meta ? metaWords(meta.textContent.trim()) : '' };
    if (it.getAttribute('aria-disabled') === 'true') {
      def.disabled = it.getAttribute('data-demo-arg') || 'Not available';
      def.cmd = it.getAttribute('data-demo-action'); def.arg = it.getAttribute('data-demo-arg');
    } else def._src = it;
    if (it.classList.contains('pm6-tb-menu-diag')) { def.meta = ''; def.icon = 'alert'; }
    return def;
  });
  const sel = items.find(x => x.selected);
  return { id: 'd-' + (menu.id || 'menu'), label: menu.getAttribute('aria-label') || 'Choose', value: sel ? sel.value : undefined, search: items.length > 8, groups: [{ items }] };
}
function openShellMenu(trig, keyboard) {
  const wrap = trig.closest('.pm6-tb-menu-wrap');
  const menu = wrap && wrap.querySelector('.pm6-tb-menu');
  if (!menu) return false;
  const w = Math.max(240, Math.min(320, Math.round(trig.getBoundingClientRect().width)));
  widenMenu(PMR.menu.toggle(shellMenuDef(menu), trig, { width: w, keyboard, onPick: it => { if (it._src) it._src.click(); } }), w);
  return true;
}
/* a popout is not bound to the rail's width: the plate grows to its longest item (from the trigger's width up to
   360 px and the window), so no item loses its end ("… · Retry"); past that its words wrap (60-controls). It runs
   in the task that opened the menu, before the first frame of the sprout, whose origin is a percentage of the plate. */
function widenMenu(el, min) {
  if (!el || !el.isConnected) return;
  const max = Math.min(360, window.innerWidth - 16);
  el.style.width = 'max-content';
  const w = Math.max(min, Math.min(max, el.offsetWidth + 1));
  el.style.width = w + 'px';
  const left = parseFloat(el.style.left) || 0;
  if (left + w > window.innerWidth - 8) el.style.left = Math.max(8, Math.round(window.innerWidth - w - 8)) + 'px';
}
function onMenuClick(ev) {
  if (!D.on) return;
  const trig = ev.target && ev.target.closest && ev.target.closest('.pm6-tb-menu-trigger');
  if (!trig || !inPanels(trig)) return;
  if (openShellMenu(trig, false)) { ev.preventDefault(); ev.stopPropagation(); ev.stopImmediatePropagation(); }
}
function onMenuKey(ev) {
  if (!D.on || !['Enter', ' ', 'ArrowDown'].includes(ev.key)) return;
  const trig = ev.target && ev.target.closest && ev.target.closest('.pm6-tb-menu-trigger');
  if (!trig || !inPanels(trig)) return;
  if (openShellMenu(trig, true)) { ev.preventDefault(); ev.stopPropagation(); ev.stopImmediatePropagation(); }
}

/* chrome hairline once content has scrolled under the header */
function applyScrollEdge(panel) {
  const sc = panel.querySelector(':scope > .sh-scroll');
  if (!sc || sc._dScroll) return;
  const on = () => panel.classList.toggle('d-scrolled', sc.scrollTop > 2);
  sc.addEventListener('scroll', on, { passive: true });
  sc._dScroll = on;
  remember(() => { sc.removeEventListener('scroll', on); delete sc._dScroll; panel.classList.remove('d-scrolled'); });
  on();
}

/* Source change rows: the file name is the row's name, its folder leads the meta line ("web/src/lib · new file").
   The folder sits in a box of its own (.d-dir > .d-dir-t, sized to the whole folder by 20-fit even while its text is
   cut), so a long folder is cut in its middle and the change kind after it stays whole. */
function applyPaths(panel) {
  panel.querySelectorAll('[data-pane="changes"] .sh-chg-h .sh-nm-txt').forEach(el => {
    if (el._dPath || el.children.length) return;
    const orig = el.textContent, full = orig.trim(), i = full.lastIndexOf('/');
    if (i <= 0) return;
    const meta = el.closest('.sh-main') && el.closest('.sh-main').querySelector(':scope > .sh-meta');
    el._dPath = full;
    el.textContent = full.slice(i + 1);
    const folder = full.slice(0, i);
    const dir = meta ? PMR.h('span.d-dir', PMR.h('span.d-dir-t', { text: folder })) : null;
    if (dir) { meta.insertBefore(dir, meta.firstChild); addClass(meta, 'd-hasdir'); }
    remember(() => { el.textContent = orig; delete el._dPath; if (dir) dir.remove(); });
  });
}
/* the repository location and the image summary break between their parts, never inside one, and a separator dot
   stays at the end of its line ("2.33 GB ·" / "refreshed 30s ago", not "· refreshed") */
const NBSP = String.fromCharCode(0xA0);
function applyDetail(panel) {
  /* fact values ("Pull request #128 · 2 comments · checks running") keep every other break, so a long value still
     wraps where it should; only the dot stays with the part before it */
  panel.querySelectorAll('.sh-kv > .sh-v, .pm7-post-kv > dd, .sh-kvwrap > .sh-k').forEach(el => {
    el.childNodes.forEach(n => {
      if (n.nodeType !== 3 || n.nodeValue.indexOf(' · ') < 0) return;
      const orig = n.nodeValue;
      n.nodeValue = orig.split(' · ').join(NBSP + '· ');
      remember(() => { n.nodeValue = orig; });
    });
  });
  panel.querySelectorAll('.pm7-context-detail, .sh-imgsum-t').forEach(el => {
    const t = ownText(el);
    if (!t || t.indexOf(' · ') < 0 || t.indexOf('\u00A0') >= 0) return;
    setOwnText(el, t.split(' · ').map(s => s.replace(/ /g, '\u00A0')).join('\u00A0· '));
  });
}

/* long paths, image references and fact values that must wrap break after a "/" (the last of a run: "http://" stays
   whole), before an "@", after a name's ":" ("jared/tastebook:" + "v1.2"; a time such as 14:02 stays whole) or after
   a setting's "=" ("RUST_PROFILE=" + "release"), never inside a name ("web/src/routes/recipe/[id]/" + "+page.svelte",
   not "+pa" + "ge.svelte"); a date never breaks at its hyphen ("expires" / "2027-01", not "2027-" / "01"). The places
   are <wbr> elements and a nowrap span, not characters, so a path selected and copied by hand is the path. */
const BREAK_SEL = '.fm-cpath, .sh-kvwrap > .sh-k.sh-mono, .sh-kv > .sh-v, .pm7-post-kv > dd';
const DATE_RX = /\b\d{4}-\d{2}(?:-\d{2})?\b/g;
function breakPlaces(t) {
  const at = new Set(), keep = [];
  DATE_RX.lastIndex = 0;
  for (let m; (m = DATE_RX.exec(t));) keep.push([m.index, m.index + m[0].length]);
  /* only a long token gets break places: "linux/amd64, linux/arm64" still breaks at its space */
  const rx = /\S+/g;
  for (let m; (m = rx.exec(t));) {
    const tok = m[0], o = m.index;
    if (tok.length <= 14) continue;
    for (let i = 0; i < tok.length; i++) {
      const c = tok[i];
      if (c === '/' && tok[i + 1] !== '/') at.add(o + i + 1);
      else if (c === '@') at.add(o + i);
      else if (c === '=' && /\w/.test(tok[i - 1] || '') && /\w/.test(tok[i + 1] || '')) at.add(o + i + 1);
      else if (c === ':' && /[A-Za-z]/.test(tok[i - 1] || '') && /\w/.test(tok[i + 1] || '')) at.add(o + i + 1);
    }
    at.delete(o); at.delete(o + tok.length);
  }
  keep.forEach(([a, b]) => { for (let i = a + 1; i < b; i++) at.delete(i); });
  return { at: Array.from(at).sort((a, b) => a - b), keep };
}
function applyPathBreaks(panel) {
  panel.querySelectorAll(BREAK_SEL).forEach(el => {
    if (el.children.length) return;   // not plain text, or already split
    const t = el.textContent;
    if (!t.trim()) return;
    const { at, keep } = breakPlaces(t);
    if (!at.length && !keep.length) return;
    const cuts = new Set(at);
    keep.forEach(([a, b]) => { cuts.add(a); cuts.add(b); });
    const nodes = [];
    let last = 0;
    Array.from(cuts).sort((a, b) => a - b).concat([t.length]).forEach(p => {
      if (p > last) {
        const piece = t.slice(last, p);
        nodes.push(keep.some(([a, b]) => a === last && b === p) ? PMR.h('span.d-nowrap', { text: piece }) : document.createTextNode(piece));
        last = p;
      }
      if (at.indexOf(p) >= 0) nodes.push(PMR.h('wbr.d-br'));
    });
    const orig = Array.from(el.childNodes);
    el.replaceChildren(...nodes);
    remember(() => { if (nodes.every(n => n.parentNode === el)) el.replaceChildren(...orig); });
  });
}

/* the Files context menu lives in <body> (the shell portals it there); its labels get the same word fixes, and a key
   column that only says "n/a" is dropped (the dimmed item and its hover tag already say it is unavailable) */
function applyFileMenu(panel) {
  if (panel.id !== 'panel-files') return;
  const menu = document.getElementById('fileContextMenu');
  if (!menu) return;
  menu.querySelectorAll('.fm-ctx-label').forEach(l => { const t = ownText(l); if (t && WORDS[t] && WORDS[t] !== t) setOwnText(l, WORDS[t]); });
  menu.querySelectorAll('.fm-ctx-key').forEach(k => { if (ownText(k).toLowerCase() === 'n/a') addClass(k, 'd-na'); });
}

function applyToggles(panel) {
  panel.querySelectorAll('.pm-chipbtn').forEach(el => { const t = ownText(el); if (t && /^[a-z]/.test(t)) setOwnText(el, capFirst(t)); });
}

function applyPanel(panel, animate) {
  applyToggles(panel);
  applyPaths(panel);
  applyDetail(panel);
  applyPathBreaks(panel);
  applyFileMenu(panel);
  applyLabels(panel);
  applyWords(panel);
  applyChips(panel, animate);
  applyDots(panel);
  applyBadges(panel);
  applyBanner(panel);
  applyContext(panel);
  applyWorktreeFilter(panel);
  applyRows(panel);
  applyScrollEdge(panel);
  hooksFor(panel, 'apply').forEach(h => h.apply(panel, animate));
}

/* re-run on redraws, coalesced into one pass per frame pair. The pass runs after that frame's layout (the shell's
   PM_AFTER_LAYOUT): run in the animation frame callback, before the frame's style, fitAll's first width read was the
   first reader of a look change's whole-page restyle when the change also redrew a panel (614 and 1026 ms forced on a
   NieR switch, terminal lane's B5 profile). Its own writes are then all that a read waits for.
   Only a panel on screen is skinned: a hidden one is marked stale and skinned when it is shown (90-register.js show).
   The hidden Artifacts and Testing panels' live times redraw every second or so, and re-skinning them was about 5 ms
   of main thread a second at idle on Nas1, and the 5-15 ms of this pass inside an editor sheet's open (F6, B6). */
let pending = 0;
const dirty = new Set();
function schedule(panel) {
  dirty.add(panel);
  if (pending) return;
  const run = () => {
    pending = 0;
    const list = Array.from(dirty);
    dirty.clear();
    if (!D.on) return;
    list.forEach(p => {
      if (!p.isConnected) return;
      if (document.documentElement.hasAttribute('data-o55-solid') || !p.getClientRects().length) { p._dSkinStale = true; return; }
      p._dSkinStale = false;
      applyPanel(p, true); fitAll(p);
    });
  };
  pending = requestAnimationFrame(() => requestAnimationFrame(() => {
    if (typeof window.PM_AFTER_LAYOUT === 'function') window.PM_AFTER_LAYOUT(run); else run();
  }));
}
function observePanels() {
  panelEls().forEach(p => {
    const mo = new MutationObserver(muts => {
      if (!D.on) return;
      muts = muts.filter(m => !(m.target && (m.target._dFull != null || (m.target.parentNode && m.target.parentNode._dFull != null))));
      if (muts.some(m => m.type === 'characterData' || (m.type === 'childList' && Array.from(m.addedNodes).some(n => !(n.nodeType === 1 && n.classList && (n.classList.contains('d-gl') || n.classList.contains('d-plus') || n.classList.contains('d-thumb'))))))) schedule(p);
    });
    mo.observe(p, { subtree: true, childList: true, characterData: true });
    D.observers.push(mo);
  });
}
