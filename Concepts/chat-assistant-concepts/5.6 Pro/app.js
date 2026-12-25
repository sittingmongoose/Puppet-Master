(() => {
  'use strict';

  const D = window.PM56_DATA;
  const M = window.PM56_MOTION;
  if (!D) throw new Error('PM56_DATA was not loaded.');
  /* PMConcept7 hosts the chat when pm7-port/js/00-host.js defined window.PM56_HOST (the standalone never does): the
     assistant pane only, the page's look, Home panel tabs for the editor, PMConcept7's hover tags. Every hosted branch
     below reads HOSTED, so the standalone behaves exactly as before. */
  const HOST = window.PM56_HOST || null;
  const HOSTED = !!HOST;

  const clone = (v) => JSON.parse(JSON.stringify(v));
  const clamp = (n, min, max) => Math.max(min, Math.min(max, n));
  const esc = (v='') => String(v).replace(/[&<>'"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));
  /* Stylized hover label (not a native title tooltip). Unique key anchors the card. */
  function hoverAttrs(key, text){
    /* hosted: PMConcept7's tag is a label over a detail line; PM56_HOST.hoverCopy (pm7-port/js/05-hover-copy.js) gives
       both from this one line, so the controller never fills in its generic words */
    if(HOSTED){ const c=HOST.hoverCopy?HOST.hoverCopy(key,text):[text,'']; return ` data-hover-key="${esc(key)}" data-pm-hover-label="${esc(c[0])}"${c[1]?` data-pm-hover-detail="${esc(c[1])}"`:''} aria-label="${esc(text)}"`; }
    return ` data-hover-key="${esc(key)}" data-hover-tip="${esc(text)}" aria-label="${esc(text)}"`;
  }
  const CAP_HOVER = {goal:'Goal', crew:'Crew', bsd:'Back Seat Driver', context:'Context Lens', eli5:'ELI5'};
  const safeStorage = {
    get(k){ try { return localStorage.getItem(k); } catch { return null; } },
    set(k,v){ try { localStorage.setItem(k,v); } catch {} },
    del(k){ try { localStorage.removeItem(k); } catch {} }
  };
  const uid = (p='id') => `${p}-${Math.random().toString(36).slice(2,9)}-${Date.now().toString(36)}`;

  /* The glyph family lives in neon-icons.js (window.PM56_NEON, loaded first of all modules): one drawing per
     concept, the neon halo, the acts and the status set. icon() delegates to it. PATHS is only the fallback that
     keeps the lab readable if neon-icons.js ever fails to load; it is not the family and is not extended. It
     keeps more than twenty core names because tests/shell-selfcheck.cjs reads this table as the app table that
     module-shell's pmxGlyph falls back to when it runs with no PM56_NEON (A2-09). */
  const PATHS = {
    user:'<circle cx="12" cy="8" r="4"/><path d="M4 21v-2a6 6 0 0 1 6-6h4a6 6 0 0 1 6 6v2"/>',
    search:'<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    history:'<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l3 2"/>',
    close:'<path d="m6 6 12 12M18 6 6 18"/>',
    more:'<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
    chevron:'<path d="m9 18 6-6-6-6"/>', down:'<path d="m6 9 6 6 6-6"/>', up:'<path d="m18 15-6-6-6 6"/>', left:'<path d="m15 18-6-6 6-6"/>',
    check:'<path d="m5 12 4 4L19 6"/>', plus:'<path d="M12 5v14M5 12h14"/>', minus:'<path d="M5 12h14"/>',
    copy:'<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
    edit:'<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L8 18l-4 1 1-4Z"/>',
    info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>', play:'<path d="m8 5 11 7-11 7Z"/>', pause:'<path d="M9 5v14M15 5v14"/>',
    stop:'<rect x="7.5" y="7.5" width="9" height="9" rx="1.75"/>',
    send:'<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
    attach:'<path d="m21 11-8.5 8.5a6 6 0 0 1-8.5-8.5L13 2a4 4 0 0 1 5.7 5.7l-9 9a2 2 0 0 1-2.8-2.8L15 5.8"/>',
    sparkles:'<path d="m12 3 1.2 3.8L17 8l-3.8 1.2L12 13l-1.2-3.8L7 8l3.8-1.2Z"/><path d="m19 14 .8 2.2L22 17l-2.2.8L19 20l-.8-2.2L16 17l2.2-.8Z"/><path d="m5 14 .8 1.7L8 16.5l-2.2.8L5 19l-.8-1.7L2 16.5l2.2-.8Z"/>',
    eye:'<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
    document:'<path d="M5 3h10l4 4v14H5z"/><path d="M15 3v5h5M8 12h8M8 16h8"/>',
    warning:'<path d="M12 3 2 21h20Z"/><path d="M12 9v5M12 17h.01"/>',
    lock:'<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    refresh:'<path d="M20 11a8 8 0 1 0-2 5.3M20 4v7h-7"/>'
  };
  function icon(name, size=15, cls='') {
    const N = window.PM56_NEON;
    if (N && typeof N.icon === 'function') return N.icon(name, size, cls);
    const paths = PATHS[name] || PATHS.info;
    /* Stop is a filled media-player square (not a stroked Lucide rect). */
    if(name==='stop'){
      return `<svg class="${cls}" width="${size}" height="${size}" viewBox="0 0 24 24" fill="currentColor" stroke="none" aria-hidden="true">${PATHS.stop}</svg>`;
    }
    return `<svg class="${cls}" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths}</svg>`;
  }
  /* hasIcon(name): whether the family draws this name (module-shell's pmxGlyph asks before it falls back). */
  function hasIcon(name) {
    const N = window.PM56_NEON;
    return N && typeof N.has === 'function' ? N.has(name) : Object.prototype.hasOwnProperty.call(PATHS, name);
  }
  /* Filled provider marks (rail + model rows). Stroke `icon()` cannot draw
     brand silhouettes; these are SVG-only, currentColor, viewBox 24. */
  const PROVIDER_MARKS = {
    OpenAI:'<path d="M22.282 9.821a5.985 5.985 0 0 0-.516-4.91 6.046 6.046 0 0 0-6.51-2.9A6.065 6.065 0 0 0 4.981 4.182a5.985 5.985 0 0 0-3.998 2.9 6.046 6.046 0 0 0 .743 7.097 5.98 5.98 0 0 0 .51 4.911 6.051 6.051 0 0 0 6.515 2.9A5.985 5.985 0 0 0 13.26 24a6.056 6.056 0 0 0 5.772-4.206 5.99 5.99 0 0 0 3.997-2.9 6.056 6.056 0 0 0-.747-7.073zM13.26 22.43a4.476 4.476 0 0 1-2.876-1.04l.141-.081 4.778-2.758a.795.795 0 0 0 .393-.681v-6.737l2.02 1.168a.071.071 0 0 1 .038.052v5.583a4.504 4.504 0 0 1-4.494 4.494zM3.6 18.304a4.47 4.47 0 0 1-.535-3.014l.142.085 4.783 2.758a.771.771 0 0 0 .78 0l5.843-3.368v2.332a.08.08 0 0 1-.033.062L9.74 19.95a4.5 4.5 0 0 1-6.14-1.646zM2.34 7.896a4.485 4.485 0 0 1 2.366-1.972V11.6a.766.766 0 0 0 .388.676l5.814 3.354-2.02 1.168a.076.076 0 0 1-.071.01l-4.83-2.787A4.504 4.504 0 0 1 2.34 7.872zm16.597 3.855-5.833-3.387 2.015-1.164a.076.076 0 0 1 .071 0l4.83 2.791a4.494 4.494 0 0 1-.676 8.104v-5.677a.79.79 0 0 0-.407-.667zm2.01-3.023-.142-.085-4.773-2.782a.776.776 0 0 0-.785 0L9.409 9.23V6.897a.066.066 0 0 1 .028-.061l4.83-2.787a4.5 4.5 0 0 1 6.68 4.66zM8.306 12.863l-2.02-1.164a.08.08 0 0 1-.038-.052V6.075a4.5 4.5 0 0 1 7.376-3.453l-.142.08L8.704 5.459a.795.795 0 0 0-.393.681zm1.098-2.365 2.602-1.5 2.607 1.5v3l-2.597 1.5-2.607-1.5z"/>',
    Anthropic:'<path d="M12 3.2 13.15 8.4 18.8 7 15.2 12 18.8 17 13.15 15.6 12 20.8 10.85 15.6 5.2 17 8.8 12 5.2 7 10.85 8.4Z"/>',
    Alibaba:'<path d="M4.2 10.2c0-3.4 2.9-6.2 7.8-6.2 4.9 0 7.8 2.8 7.8 6.2 0 .6-.1 1.2-.2 1.7 1.6.7 2.6 1.9 2.6 3.4 0 2.3-2.4 4.1-7.2 4.1H8.2C4.6 19.4 2 17.4 2 14.8c0-1.6 1.1-2.9 2.8-3.6-.2-.6-.6-1.3-.6-1zM8 13.6v2.6h8v-2.6H8zm1.4-4.2h5.2v1.6H9.4V9.4z"/>',
    Moonshot:'<path d="M16.2 3.4A9 9 0 1 0 20.6 16.4 7.2 7.2 0 0 1 16.2 3.4z"/>',
    'z.ai':'<path d="M6 5h12l-8.8 11.2H18V18.6H6l8.8-11.2H6z"/>',
    Cursor:'<path d="M5 3.2 19.5 12.1l-7.6 1.6-2.2 6.6z"/>'
  };
  function providerMark(p, size=16){
    const d=PROVIDER_MARKS[p];
    if(!d) return icon('sparkles', size);
    return `<svg class="nx-brand" width="${size}" height="${size}" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">${d}</svg>`;
  }
  /* F0b (f): a module's kind mark (DESIGN-SPEC 4.2 B2) when module-shell provides one at
     call time, else the old stroke icon, so the concept still renders without it. */
  function kindMark(kind, size, fallback){
    const S=window.PM56_SHELL;
    if(S&&typeof S.pmxKindMark==='function'){ try{ const h=S.pmxKindMark(kind,size); if(h) return h; }catch(err){} }
    return icon(fallback,size);
  }
  /* F0b (c, f): the composer's capability dots. The classes (.capability-dot.goal|crew|bsd|
     context|eli5), CAP_HOVER and the order stay; keys are the dot's name (identity). Crew
     shows the Crew kind mark, ELI5 its speech bubble (never sparkles) with a plain hover, and
     Back Seat Driver's dot belongs to its owner: PM56_BSD.dot(ctx) returns '' or null (no
     dot), a full HTML string, or {glyph, hover, state}. Without it, the legacy flag shows the
     eye (the permanent warning triangle is gone). */
  function capDot(name, glyph, hover){
    return `<span class="capability-dot ${name}" data-k="cap:${name}"${hoverAttrs('cap-'+name,hover)}>${glyph}</span>`;
  }
  function bsdCapabilityDot(){
    const B=window.PM56_BSD;
    if(B&&typeof B.dot==='function'){
      let d=null;
      try{ d=B.dot(extCtx()); }catch(err){ console.error('PM56_BSD.dot threw', err); return ''; }
      if(!d) return '';
      if(typeof d==='string') return d;
      return `<span class="capability-dot bsd" data-k="cap:bsd"${d.state?` data-bsd-state="${esc(d.state)}"`:''}${hoverAttrs('cap-bsd',d.hover||CAP_HOVER.bsd+' active')}>${d.glyph||kindMark('bsd',16,'eye')}</span>`;
    }
    if(state.capabilities.bsd==='Off') return '';
    return capDot('bsd',kindMark(state.capabilities.bsd==='On'?'bsd-on':'bsd-auto',16,'eye'),CAP_HOVER.bsd+' active');
  }
  /* E-02: whether the assistant may call a Crew in this chat: Collaboration's answer (this chat's Crew Auto check over
     the project default) when it is loaded, else the legacy flag */
  function crewAutoHere(){
    const C=window.PM56_COLLAB;
    if(C&&typeof C.crewAutoAllowed==='function'){ try{ return !!C.crewAutoAllowed(state.selectedThread); }catch(err){} }
    return !!state.capabilities.crew;
  }
  function renderCapabilityDots(){
    const dots=[];
    if(state.capabilities.goal) dots.push(capDot('goal',icon('goal',16),CAP_HOVER.goal+' active'));
    if(crewAutoHere()) dots.push(capDot('crew',kindMark('crew',16,'users'),'Crew Auto on in this chat'));
    const bsd=bsdCapabilityDot(); if(bsd) dots.push(bsd);
    if(state.capabilities.context!=='Off') dots.push(capDot('context',icon('lens',16),CAP_HOVER.context+' active'));
    if(state.capabilities.eli5) dots.push(capDot('eli5',kindMark('eli5',16,'chat'),'Simple explanations in this chat'));
    return dots.slice(0,5).join('');
  }
  /* One glyph per mode (neon cleanup, plan §2): the composer chip (modeGlyph) and the Mode menu read the same map.
     Ask info, Plan and Deep Plan the folded map, Debug the bug (the warning triangle is a status mark now), Review
     the review kind mark (page + lens), Agent sparkles. */
  const MODE_GLYPH = {Ask:'info', Agent:'sparkles', Debug:'bug', Plan:'plan', 'Deep Plan':'plan', Review:'kind-review'};
  function modeIconName(mode){ return MODE_GLYPH[mode] || (String(mode).includes('Plan') ? 'plan' : 'sparkles'); }
  function modeGlyph(mode, size=13){ return icon(modeIconName(mode), size); }
  /* The status set (neon-icons.js PM56_NEON.STATUS): a status word or alias -> its canonical key, or null. */
  function neonStatusKey(s){
    const S=window.PM56_NEON&&window.PM56_NEON.STATUS; if(!S) return null;
    s=String(s==null?'':s); if(S[s]) return s;
    for(const k of Object.keys(S)) if((S[k].aliases||[]).includes(s)) return k;
    return null;
  }
  /* statusMark(s,size): the status mark lit in its tone, bare -- no rhythm wrapper and no loop -- for records that
     stay on screen (event cards). A live status uses PM56_NEON.status() instead. */
  function statusMark(s, size){
    const k=neonStatusKey(s);
    if(!k) return icon('info', size, 'nx-r-concept');
    const S=window.PM56_NEON.STATUS[k];
    return icon(S.glyph, size, 'nx-t-'+S.tone);
  }

  const DEFAULT = {
    /* variants[5]=16: the Turn Stage transcript (Chat WOW) is the default take. */
    theme:'basic-dark', recipe:-1, variants:[7,5,1,0,1,16,8], selectedThread:'query',
    threads:clone(D.threads), editorTabs:['plan-query'], activeEditor:'plan-query',
    historyMode:'pinned', historySearch:'', historyWidth:224, editorWidth:54, activityWidth:280,
    historySections:{pinned:true, recent:true, archived:false},
    activity:{open:false,pinned:false,domain:'goal',scope:'all',filterVisible:true,expanded:['goal','todo','subagents','crew','changes','artifacts']},
    context:{
      compact:false,details:false,compacted:false,drawerView:'curated',dispatchSeq:0,
      projections:clone(D.contextByThread||{})
    },
    menu:null, hover:null, dialog:null, toast:[],
    model:'sonnet46', modelProvider:'all', modelSearch:'', effort:'', fast:true,
    favorites:D.models.filter(m=>m.favorite).map(m=>m.id),
    persona:'Product Manager', mode:'Agent', thoroughness:'Thorough', permissions:'Auto', worktree:'feature/query-index',
    /* Assistant-redesign selectors. planStrategy/deepPlanStrategy are the six exact
       choices; grillMe is the persistent Deep Plan check; reviewStrategy chooses the
       Review submenu entry. `thoroughness` above is retained only so older fixtures and
       harnesses that read it keep working -- nothing new writes it. */
    planStrategy:'Standard', deepPlanStrategy:'Thorough', grillMe:false, reviewStrategy:'Multi-Pass Review',
    /* E-02 (owner, 2026-09-27): crew is this chat's Crew Auto answer ("may the assistant call a Crew?"), on by default;
       the project-wide Crew Auto setting decides the default (PM56_COLLAB.crewAutoAllowed reads both) */
    /* thoughtLines: Lines shown while thinking, the Auto window's height (thought-stream.js owns its choices, DL-234) */
    capabilities:{goal:true,crew:true,bsd:'Auto',context:'Auto',eli5:false,thought:'Auto',thoughtLines:8},
    activityCaps:{goal:{},crew:{}},
    messageExpanded:{}, messageDetails:{}, copyFlashId:null, workTerminal:{}, work:{step:0,running:false,expanded:false,started:false,completed:false,elapsed:0,openPhase:null}, works:{},
    decision:null, questionIndex:0, questions:clone(D.questions), questionQueue:2,
    composer:'', sendQueue:{}, drafts:{}, draftHistory:{}, planRevision:((D.artifacts||[]).find(x=>x.id==='plan-query')||{}).version||3 /* one quantity,
      one source: the durable plan artifact's version. A separate literal here drifted to 3
      while the artifact said 4, so the card and the artifact disagreed about the same plan. */, planStatus:'ready',
    artifactState:{quizAnswer:null,dataFilter:'all',mermaidSource:false,chartMetric:'p95',retrying:false},
    demoAutoStart:true, workGate:null
  };

  /* Two handlers write through to the shared fixture -- toggle-favorite used
     to flip D.models[].favorite and retry-artifact still sets art.status --
     so Reset has to be able to put the fixture back. Favourites now live in
     state (un-starring every model no longer leaves a permanently empty
     picker); this snapshot covers what is left. */
  const FIXTURE0 = {models:clone(D.models), artifacts:clone(D.artifacts)};
  /* hosted: History opens pinned when the chat column's history_pinned says so (history.js draws it as the pinned
     drawer from 'floating' plus its pin), else closed */
  if(HOSTED){ DEFAULT.editorTabs=[]; DEFAULT.activeEditor=null; DEFAULT.theme=HOST.theme(); DEFAULT.historyMode=HOST.historyPinned()?'floating':'closed'; }

  let state = clone(DEFAULT);
  let workTimer = null;
  let seqTimer = null;
  let hoverTimer = null;
  /* Text label tips (F3-523): the pointer must reside on the anchor 1600ms AND hold still within a 5px radius for
     the last 1100ms; continuous keyboard focus opens after 1000ms. No warm handoff. Activity previews dwell 650ms.
     A press suppresses that anchor's tip until the pointer leaves; closes take 160ms. */
  const TIP_RESIDE_MS=1600, TIP_STILL_MS=1100, TIP_STILL_PX=5, TIP_FOCUS_MS=1000, TIP_CLOSE_MS=160, ACT_PREVIEW_MS=650;
  let tipSuppressKey=null;
  /* Pending pointer dwell: motion restarts the still clock, never residence. */
  let tipPending=null;
  let copyFlashTimer = null;
  let submenuTimer = null;
  let dragState = null;
  let lastDemoGeom = null;
  const DEMO_MIN_W = 360, DEMO_MIN_H = 280;

  function defaultDemoGeom(){
    const width=Math.min(820,window.innerWidth-20);
    const height=Math.min(Math.round(window.innerHeight*0.72),window.innerHeight-20);
    return {left:Math.round((window.innerWidth-width)/2),top:Math.round((window.innerHeight-height)/2),width,height};
  }
  function clampDemoGeom(g){
    const width=clamp(g.width,DEMO_MIN_W,window.innerWidth-8);
    const height=clamp(g.height,DEMO_MIN_H,window.innerHeight-8);
    const left=clamp(g.left,4,Math.max(4,window.innerWidth-width-4));
    const top=clamp(g.top,4,Math.max(4,window.innerHeight-height-4));
    return {left,top,width,height};
  }
  function openDemoDialog(){
    const geom=clampDemoGeom((state.dialog?.type==='demo'&&state.dialog.geom)||lastDemoGeom||defaultDemoGeom());
    state.dialog={type:'demo',geom};state.menu=null;renderOverlays();
  }
  function applyDemoGeomStyles(el,g){
    if(!el||!g)return;
    el.style.left=`${g.left}px`;el.style.top=`${g.top}px`;el.style.width=`${g.width}px`;el.style.height=`${g.height}px`;el.style.transform='none';
  }
  function demoResizeHandles(){
    return ['n','e','s','w','ne','nw','se','sw'].map(d=>`<div class="demo-resize" data-dialog-resize="${d}"></div>`).join('');
  }


  /* =====================================================================
     window.PM56_EXT -- the feature-module extension registry.
     ---------------------------------------------------------------------
     app.js is closed after Wave 1. Every later feature lives in its own
     source file (activity-panel.js, goals.js, orbit.js, ...) which build.py
     concatenates AFTER data.js/motion.js/variants-*.js and BEFORE app.js.
     Those modules reach the app through this registry instead of editing it,
     exactly the way window.PM56_WORKING already lets a working-animation take
     live outside this IIFE.

     Two things can be registered.

     1. RENDER SLOTS -- named points in the markup.
          window.PM56_EXT.slot('activityPanelBody', ctx => `<div ...>`);
        Several modules may register the same slot; their output is
        concatenated in registration order. An "append" slot (headerLeading,
        headerExtras, historyChrome, messageMeta, messageAffordance, messageOverflow,
        messageOverflowPanel, threadMenu, planEditorActions) adds to what is already there. A
        "replace" slot (activityPanelBody, activityHoverCard, threadRowStatus,
        goalSection, contextCompactMenu, contextDrawer, questionSurface,
        workingTake:N) substitutes the built-in markup entirely -- but only if
        something is registered, so the stock concept still renders alone.

     2. ACTION HANDLERS -- delegated click behaviour.
          window.PM56_EXT.action('my-thing', (ctx, btn, ev) => { ... });
        Registered actions are consulted BEFORE app.js's own if-chain, so a
        module can add a new data-action or override a built-in one (that is
        how the Wave 2 Goals agent takes over pause-goal / resume-goal /
        stop-goal / clear-goal, which ship here as toast-only fallbacks).
        Return false to decline and let the built-in chain run. Use
          window.PM56_EXT.actionAfter('my-thing', fn)
        instead to run only when nothing built in matched.

     THE data-k RULE -- read this before emitting anything.
     Rendering is a keyed reconcile (pmPatch, below): a node whose data-k is
     unchanged is patched in place, a node without one is matched positionally,
     and a node whose key changed is REMOUNTED -- which replays its CSS
     entrance animation. The work tick re-renders the whole app every 2s, so
     anything a slot emits inside a surface that survives that tick (the
     transcript, the activity panel, the working card, the decision host, a
     thread row) MUST carry a stable data-k, or it will visibly re-animate
     twice a second. Use a constant key for a fixed element (data-k="lensbtn")
     and a subject-keyed one when a replay IS wanted on change
     (data-k="phase:${id}"). Overlays (menus, hover cards, drawers) are torn
     down and rebuilt anyway, so they need no key.

     The ctx object passed to every slot and action carries the fixtures, the
     render helpers, and the mutators that trigger the correct re-render --
     never write to the DOM directly and never re-render by hand.
     ===================================================================== */
  const EXT_SLOTS = ['headerLeading','headerExtras','activityPanelBody','activityHoverCard','threadRowStatus',
    'historyChrome','messageMeta','messageAffordance','messageOverflow','messageOverflowPanel','threadMenu','goalSection','goalEditor',
    'contextCompactMenu','contextLensMenu','contextLensInline','contextDrawer','dialog','systemCardActions','threadSearchMenu','planEditorActions','questionSurface','workingTake:N',
    /* Assistant-redesign wave. transcriptMessage is a DECLINE-able replace slot: return ''
       and the built-in renderMessage chain runs. composerTray/composerRibbon/composerBelow
       are append slots inside the composer; wandRows and modeRows extend those two menus
       without reopening this file again. */
    'transcriptMessage','composerTray','composerRibbon','composerBelow','wandRows','submenu','modeRows',
    /* Append points inside context.js's own replace-slot output, so BSD adds a row and a
       section without re-registering (and therefore duplicating) the whole Context menu. */
    'contextBsdRow','contextBsdSection','editorTabLabel','editorDocument','workRecord',
    /* Chat WOW: FIRST-non-empty (not concatenated) -- a module names the family
       of a message type it renders: prose|user|work|deliverable|needs|people|time|ledger. */
    'transcriptFamily',
    /* closing (PREFS request): inside .chat-title, right after the title's words and before the status, for a mark that
       belongs to the name (ELI5's lock / warning glyph); headerExtras still renders after the search button */
    'headerTitleAfter',
    /* pmx foundation (F0b, DESIGN-SPEC 4.5): an OBSERVER slot, not markup. Each
       registrant is called as fn(ctx, info) with info.phase === ctx.phase:
         'overlay' after every renderOverlays() (info.patched: did the payload change),
         'app'     at the very end of renderApp() (info.flips: the height FLIPs it ran),
         'scope'   at the end of patchScope() -- the 500 ms work tick goes
                   lightTick -> patchScope, never renderApp (info.scope: the node).
       Return values are ignored. PM56_PMX.after() is meant to be the one registrant. */
    'afterRender'];

  function ensureExt(){
    /* Keep in sync with EXT_SHIM in build.py: whichever of the two runs first
       creates the collector, the other upgrades it in place, so a module that
       loads before app.js never loses its registrations. */
    const ext = window.PM56_EXT || (window.PM56_EXT = {});
    ext._slots = ext._slots || Object.create(null);
    ext._actions = ext._actions || Object.create(null);
    /* Collisions are recorded here as well as logged: a console scan does not survive a
       reload and cannot name the action, so harnesses assert PM56_EXT.collisions.length===0
       instead of gating on console warnings. Downgraded warn->info for the same reason --
       a legitimately collision-free build must not look red. */
    ext.collisions = ext.collisions || [];
    ext._after = ext._after || Object.create(null);
    if(!ext.slot) ext.slot = function(name,fn){ (this._slots[name]=this._slots[name]||[]).push(fn); return this; };
    /* Duplicate registrations used to be a SILENT last-wins assignment: two modules claiming
       the same action left the earlier one dead with no diagnostic. That killed History's
       pin FLIP and Goals' reset restore. Now it chains -- later handler first, returning
       false falls through -- and warns, so a collision is visible instead of inferred.
       KEEP IN SYNC with EXT_SHIM in build.py. */
    /* action() = I own this action. chainAction() = I deliberately extend an existing one
       and will return false to fall through. Only UNDECLARED duplicates land in
       collections[], so `PM56_EXT.collisions.length === 0` is a true invariant a harness
       can gate on without punishing intentional chains. KEEP IN SYNC with build.py. */
    if(!ext._reg) ext._reg = function(name,fn,intentional){ var prev=this._actions[name]; if(prev){ if(!intentional){ (this.collisions=this.collisions||[]).push(name); console.info('PM56_EXT: UNDECLARED duplicate action "'+name+'" - chaining; declare it with chainAction() if deliberate'); } this._actions[name]=function(c,b,e){ var r=fn(c,b,e); return r===false?prev(c,b,e):r; }; } else { this._actions[name]=fn; } return this; };
    if(!ext.action) ext.action = function(name,fn){ return this._reg(name,fn,false); };
    if(!ext.chainAction) ext.chainAction = function(name,fn){ return this._reg(name,fn,true); };
    /* actionAfter() was still a silent last-wins assignment after action()/chainAction()
       were fixed -- the same defect one function over. `_after` has 0 keys today so it was
       latent, which is exactly how it would have been found the expensive way later.
       Both handlers run (after-hooks are observers, not owners). KEEP IN SYNC with build.py. */
    if(!ext.actionAfter) ext.actionAfter = function(name,fn){ var prev=this._after[name]; if(prev){ (this.collisions=this.collisions||[]).push('after:'+name); console.info('PM56_EXT: duplicate actionAfter "'+name+'" - chaining both'); this._after[name]=function(c,b,e){ prev(c,b,e); return fn(c,b,e); }; } else { this._after[name]=fn; } return this; };
    ext.has = function(name){ return !!(this._slots[name] && this._slots[name].length); };
    ext.SLOTS = EXT_SLOTS;
    ext.version = 1;
    return ext;
  }
  const EXT = ensureExt();

  function extCtx(extra){
    return Object.assign({
      /* data */
      state, D, M, clone, clamp, esc, uid, icon, hasIcon, providerMark, agentPuppet,
      thread: activeThread(), model: selectedModel(),
      activeThread, selectedModel, statusLabel, activityDefs, activityScope, workStep,
      formatText, formatElapsed, msgIndex, msgClock, isNarrow, isPhone,
      /* mutators -- each triggers the render the change actually needs */
      renderApp, renderGoals: renderGoalSurfaces, renderOverlays, toast, addReceipt, openEditor, closeEditor,
      switchThread, mutateThread, appendMessage, openMenu, closeMenu, setSubmenu,
      openDialog, closeDialog, copyText, savePrefs, extRender, renderOwnedWorking:renderWorkingAnimation,
      /* Chat WOW M1: live-turn plumbing for turn-stream.js and friends. */
      turnBusy, registerTurnOwner, maybeFlushQueue, startWorkingRec, onWorkComplete, releaseNextRun,
      followIfSticky, holdFollow, followTarget, writeScrollInstant, onWorkShrink, stickToBottom, isSticky:()=>tStick, patchScope, runningRecs, armWorkTimer, workRecFor, workInstancesFor, makeWorkCtx,
      /* turn-stream keeps its shrink room for the whole of a run while runHoldsRoom() says so */
      runHoldsRoom
    }, readOnlyRender?{readOnly:true}:{}, extra);
  }
  function extEach(name, extra, each){
    const fns = EXT._slots[name];
    if(!fns || !fns.length) return null;
    const ctx = extCtx(extra);
    const out = [];
    for(const fn of fns){
      try { const html = fn(ctx); if(html) out.push(html); }
      catch(err){ console.error(`PM56_EXT slot "${name}" threw`, err); }
    }
    return each ? each(out) : out.join('');
  }
  /* Append: the built-in markup stays, the slot adds to it. */
  function extRender(name, extra){ return extEach(name, extra) || ''; }
  /* First answer wins: for slots that name one thing rather than add markup. */
  function extFirst(name, extra){
    const fns=EXT._slots[name]; if(!fns||!fns.length) return '';
    const ctx=extCtx(extra);
    for(const fn of fns){ try{ const v=fn(ctx); if(v) return v; }catch(err){ console.error(`PM56_EXT slot "${name}" threw`, err); } }
    return '';
  }
  /* Replace: the slot substitutes the built-in markup, but only if a module
     registered one -- so the concept still renders with no modules loaded. */
  function extReplace(name, extra, fallback){
    const html = extEach(name, extra);
    return (html===null || html==='') ? fallback : html;
  }
  function extRun(action, btn, ev, extra){
    const fn = EXT._actions[action]; if(!fn) return false;
    try { return fn(extCtx(Object.assign({action}, extra)), btn, ev) !== false; }
    catch(err){ console.error(`PM56_EXT action "${action}" threw`, err); return false; }
  }
  function extRunAfter(action, btn, ev, extra){
    const fn = EXT._after[action]; if(!fn) return false;
    try { return fn(extCtx(Object.assign({action}, extra)), btn, ev) !== false; }
    catch(err){ console.error(`PM56_EXT actionAfter "${action}" threw`, err); return false; }
  }
  EXT.ctx = extCtx; EXT.render = extRender; EXT.replace = extReplace;
  EXT.run = extRun; EXT.runAfter = extRunAfter;
  /* F0b (a): the afterRender observer slot (see EXT_SLOTS). One lookup when nothing is
     registered, because renderApp runs on every state change. A hook may render; the
     nested render runs the hooks once more and a third level is dropped, so a hook that
     always re-renders cannot recurse forever. */
  let afterRenderDepth=0;
  function runAfterRender(phase, info){
    const fns=EXT._slots.afterRender;
    if(!fns||!fns.length||afterRenderDepth>1) return;
    afterRenderDepth++;
    try{
      const arg=Object.assign({phase}, info);
      const ctx=extCtx(arg);
      for(const fn of fns.slice()){
        try{ fn(ctx, arg); }catch(err){ console.error('PM56_EXT slot "afterRender" threw', err); }
      }
    } finally { afterRenderDepth--; }
  }

  /* 15d: this claimed "Redacted context exported" and exported nothing. A
     standalone file:// page can still hand the browser a real file through a
     blob URL, so it does -- and if the browser refuses the download it says
     so rather than lying about it. */
  function exportContextJson(){
    const th=activeThread();
    const payload={
      exportedAt:new Date().toISOString(), redacted:true,
      note:'Secrets, tokens and provider credentials are excluded by construction.',
      thread:{id:th.id,title:th.title,status:th.status,messages:th.messages.filter(m=>!isInternalNote(m)).length},
      route:{provider:selectedModel().provider,account:selectedModel().account,model:selectedModel().name,effort:state.effort,fast:state.fast,mode:state.mode,persona:state.persona,worktree:state.worktree},
      capabilities:{...state.capabilities},
      context:{compacted:state.context.compacted}
    };
    let url=null;
    try{
      const blob=new Blob([JSON.stringify(payload,null,2)],{type:'application/json'});
      url=URL.createObjectURL(blob);
      const link=document.createElement('a');
      const name=`pm56-context-${th.id}.json`;
      link.href=url; link.download=name; link.style.display='none';
      document.body.appendChild(link); link.click(); link.remove();
      toast('Redacted context exported',`${name} · secrets and provider credentials excluded.`);
    }catch(err){
      toast('Export unavailable','This browser blocked the download. Use Raw projection to read the same projection on screen.');
    }finally{ if(url) setTimeout(()=>URL.revokeObjectURL(url),2000); }
  }

  function openDialog(d){ state.dialog=d; renderOverlays(); }
  function closeDialog(){ if(state.dialog?.type==='demo'&&state.dialog.geom)lastDemoGeom={...state.dialog.geom}; state.dialog=null; renderOverlays(); }
  /* The concept had no clipboard write at all -- copy-message and copy-mermaid
     only raised a toast. Async Clipboard first, execCommand second (file://
     pages without a secure context still need it), and an honest failure
     toast third: never claim a copy that did not happen. */
  function copyText(text, okTitle='Copied', okDetail=''){
    return new Promise(resolve=>{
      const done = ()=>{ toast(okTitle, okDetail); resolve(true); };
      const refuse = ()=>{ toast('Copy unavailable','This browser blocked clipboard access. Select the text and copy manually.'); resolve(false); };
      const fallback = ()=>{
        try{
          const ta=document.createElement('textarea');
          ta.value=text; ta.setAttribute('readonly','');
          ta.style.cssText='position:fixed;top:0;left:-9999px;opacity:0';
          document.body.appendChild(ta); ta.select();
          const ok=document.execCommand&&document.execCommand('copy');
          ta.remove();
          if(ok) done(); else refuse();
        }catch(err){ refuse(); }
      };
      if(navigator.clipboard&&navigator.clipboard.writeText){
        navigator.clipboard.writeText(text).then(done, fallback);
      } else fallback();
    });
  }

  function activeThread() { return state.threads.find(t => t.id === state.selectedThread) || state.threads[0]; }
  function selectedModel() {
    const models = configuredModels();
    return models.find(m => m.id === state.model) || models[0] ||
      { id: '', name: 'No AI connected', provider: '', account: '', accountId: '', efforts: [], fast: false };
  }
  function workStep() { return D.workSteps[clamp(state.work.step,0,D.workSteps.length-1)]; }
  /* hosted: History pins beside the messages from a 560 px column (a 360 px message area and the 200 px drawer) */
  function isNarrow() { return HOSTED ? HOST.width() < 560 : window.innerWidth < 821; }
  function isPhone() { return window.innerWidth < 591; }
  function assistantLayoutWidth() {
    const pane=document.querySelector('.assistant-pane');
    const measured=pane?.getBoundingClientRect().width;
    if(measured>0) return measured;
    if(isNarrow()) return window.innerWidth;
    return Math.max(0,window.innerWidth*(1-state.editorWidth/100)-5);
  }
  /* Activity Detail is one panel at its full size (Jared, 2026-10-28; DL-254, G1 and G2): it stays open until its x,
     Escape or its Activity-bar icon again, with no Pin and no small view. It docks beside the messages while the column
     has room for it; hosted, the Home column widens by its width to make that room, as it does for pinned History
     (PM56_HOST.reserveActivity, renderApp), and past the window's limit it covers the messages at the column's full
     height (renderChat). Docked, the messages keep at least the 360 px isNarrow() keeps beside pinned History. */
  function activityDocked() {
    if(!state.activity.open || isPhone()) return false;
    if(HOSTED){
      /* the History drawer as it is drawn pinned beside the messages, its hairline included (A4: a 200 px fallback
         let Activity dock beside 331 px of messages when the drawer was its hosted 240) */
      const fl=document.body.dataset.phDrawer==='pinned'?document.querySelector('#pmOverlayRoot .history-flyout'):null;
      const drawer=fl?Math.ceil(fl.getBoundingClientRect().width)+1:0;
      return HOST.width()-drawer>=360+(state.activityWidth||280);
    }
    const gutter=document.body.dataset.phDrawer==='pinned'?Math.min(360,parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--ph-user-w'))||200):0;
    return innerWidth>=821 || innerWidth-gutter>=540;
  }
  function focusActivityControl(selector) {
    requestAnimationFrame(() => {
      const el=document.querySelector(selector);
      if(el && typeof el.focus==='function') el.focus({preventScroll:true});
    });
  }
  function focusActivityBarDomain(domain) {
    if(window.PM56_AB) window.PM56_AB.suppressNextFocusPreview=true;
    focusActivityControl(`[data-hover-domain="${CSS.escape(domain||'')}"]`);
  }
  let phoneLayout=isPhone();
  let activityDockLayout=activityDocked();
  function savePrefs() {
    if(HOSTED){ safeStorage.set('pm56-hosted-prefs', JSON.stringify(hostedPrefs())); return; }
    safeStorage.set(HOSTED?'pm56-hosted-prefs':'pm56-prefs', JSON.stringify({theme:state.theme,historyMode:state.historyMode,historyWidth:state.historyWidth,editorWidth:state.editorWidth,activityWidth:state.activityWidth,model:state.model,effort:state.effort||'',effortChosen:!!state.effort,fast:state.fast,capabilities:state.capabilities}));
    if(window.PM56_NIER_SAVED) window.PM56_NIER_SAVED();   /* NieR Mode's Save signal part (nier-world.js) */
  }
  /* Hosted: only the chat's own choices persist here (model, effort, fast mode, the Activity width, the capability
     switches the chat owns). The look, the History pin and the column widths are PMConcept7's (its look settings and
     the layout's chat column), and the thought stream, its lines and the ELI5 defaults are Settings values
     (PM_CHAT_SETTINGS): no second store for any of them. */
  const HOSTED_PREF_KEYS=['model','effort','effortChosen','fast','activityWidth','capabilities'];
  function hostedPrefs(){
    const caps=Object.assign({},state.capabilities); delete caps.thought; delete caps.thoughtLines; delete caps.eli5;
    return {model:state.model,effort:state.effort||'',effortChosen:!!state.effort,fast:state.fast,activityWidth:state.activityWidth,capabilities:caps};
  }
  function loadPrefs() {
    const raw = HOSTED ? safeStorage.get('pm56-hosted-prefs') : safeStorage.get('pm56-prefs'); if (!raw) return;
    try {
      let p = JSON.parse(raw);
      if (HOSTED) { const q={}; HOSTED_PREF_KEYS.forEach(k=>{ if(k in p) q[k]=p[k]; }); if(q.capabilities){ const own=q.capabilities; q.capabilities=Object.assign({},state.capabilities,own,{thought:state.capabilities.thought,thoughtLines:state.capabilities.thoughtLines,eli5:state.capabilities.eli5}); } p=q; }
      const chosen = !!p.effortChosen;
      delete p.effortChosen;
      Object.assign(state, p);
      if (!chosen) state.effort = '';
    } catch {}
  }
  loadPrefs();
  if(HOSTED) state.theme=HOST.theme();

  function statusLabel(s){ return ({working:'Working',reviewing:'Reviewing',waiting:'Waiting',idle:'Ready',complete:'Complete',blocked:'Blocked',failed:'Failed',paused:'Paused',recovering:'Recovering'}[s] || s); }
  function renderStatus(thread, variant=0) {
    const s=thread.status, p=s==='complete'?100:s==='working'?68:s==='reviewing'?52:s==='blocked'?31:44;
    if (variant===0) return `<span class="status-dot ${s}" title="${esc(statusLabel(s))}"></span>`;
    if (variant===1) return `<span class="status-ring" style="--progress:${p}%" title="${esc(statusLabel(s))}"></span>`;
    if (variant===2) return `<span class="status-bars" title="${esc(statusLabel(s))}"><i></i><i></i><i></i></span>`;
    if (variant===3) return `<span class="status-branch" title="${esc(statusLabel(s))}"></span>`;
    if (variant===4) return `<span class="status-word" title="${esc(statusLabel(s))}">${esc(statusLabel(s).slice(0,4))}</span>`;
    if (variant===5) return `<span class="status-orbit" title="${esc(statusLabel(s))}"></span>`;
    if (variant===6) return `<span class="status-clock" title="${esc(statusLabel(s))}"></span>`;
    return `<span class="status-underline" title="${esc(statusLabel(s))}"></span>`;
  }

  function renderHeader() {
    return `<header class="app-header">
      <div class="brand"><i class="brand-mark"></i><span>Puppet Master</span><small data-concept-model="5.6 Pro">Assistant Concept Lab · 5.6 Pro</small></div>
      <div class="header-spacer"></div>
      <div class="header-actions">
        <button class="header-chip" data-action="toggle-history"${hoverAttrs('header-threads','Thread history')}>${icon('history',14)}<span class="optional">Threads</span></button>
        <button class="header-chip" data-action="open-demo"${hoverAttrs('header-demo','Open the complete demo and component mixer')}>${icon('sliders',14)}<span class="label">Demo Studio</span></button>
        <button class="header-chip" data-action="reset-all"${hoverAttrs('header-reset','Reset the entire concept to its stock state')}>${icon('reset',14)}<span class="optional">Reset</span></button>
      </div>
    </header>`;
  }

  function parseWorkDoc(id){
    const i=String(id||'').indexOf(':');
    const kind=i<0?id:id.slice(0,i);
    const rest=i<0?'':id.slice(i+1);
    const pipe=rest.indexOf('|');
    const dec=s=>{ try { return decodeURIComponent(s); } catch { return s; } };
    const a=dec(pipe<0?rest:rest.slice(0,pipe));
    const b=pipe<0?'':dec(rest.slice(pipe+1));
    return {kind, a, b};
  }
  function editorTabLabel(id){
    const owned=extReplace('editorTabLabel',{editorId:id},'');if(owned)return owned;
    const planId=window.PM56_PLANS?.editorPlanId(id);
    if(planId)return window.PM56_PLANS.get(planId)?.title||'Plan';
    const a=D.artifacts.find(x=>x.id===id);
    if(a) return a.title;
    const ag=D.subagents.find(x=>`thread-${x.id}`===id);
    if(ag) return ag.name;
    if(id==='goal-artifact') return 'Active Goal';
    if(String(id).startsWith('file:')){
      const p=id.slice(5);
      return p.split('/').pop()||p||'File';
    }
    if(String(id).startsWith('search:')){
      const q=parseWorkDoc(id).a;
      return q.length>28?q.slice(0,27)+'\u2026':(q||'Search');
    }
    if(String(id).startsWith('link:')){
      const d=parseWorkDoc(id);
      return d.b||d.a||'Fetched page';
    }
    if(String(id).startsWith('mcp:')) return parseWorkDoc(id).a||'MCP';
    if(String(id).startsWith('app:')) return 'Database inspector';
    return 'Untitled';
  }
  function renderEditor() {
    return `<section class="editor-pane">
      <div class="editor-tabs"><button class="editor-return icon-button" data-action="return-to-chat"${hoverAttrs('editor-return','Return to chat')}>${icon('chat',15)}</button>${state.editorTabs.map(id => {
        const label=editorTabLabel(id);
        return `<button class="editor-tab ${state.activeEditor===id?'active':''}" data-action="select-editor" data-id="${esc(id)}"${hoverAttrs('editor-tab:'+id, label)}><span class="editor-tab-label">${esc(label)}</span><span class="close" data-action="close-editor" data-id="${esc(id)}">${icon('close',12)}</span></button>`;
      }).join('')}</div>
      <div class="editor-body" data-scroll-key="editor">${renderEditorBody()}</div>
    </section>`;
  }

  function renderEditorBody() {
    const id=state.activeEditor;
    const owned=extReplace('editorDocument',{editorId:id},'');if(owned)return owned;
    if(id?.startsWith('plan:'))return window.PM56_PLANS?.editorBody(id)||'<div class="editor-empty">Plan unavailable</div>';
    if (!id) return `<div class="editor-empty">${icon('document',28)}<div><strong>No artifact open</strong><br><span>Plans, files, visual artifacts, links, and child-agent threads open here.</span></div></div>`;
    const agent=D.subagents.find(a=>`thread-${a.id}`===id);
    if (agent) return renderAgentEditor(subagentRecord(agent.id)||agent);
    if (id==='goal-artifact') return extReplace('goalEditor',{}, renderGoalEditor());
    const art=D.artifacts.find(a=>a.id===id);
    if (art) return renderArtifactEditor(art);
    if (id.startsWith('file:')) return renderFileEditor(id.slice(5));
    if (/^(search|link|mcp|app):/.test(id)) return renderWorkDoc(id);
    return `<article class="editor-doc"><h1>${esc(id)}</h1><p>This editor tab demonstrates a durable Puppet Master file-editor destination.</p></article>`;
  }

  /* one editor body for one id (PMConcept7 draws each chat tab in a Home panel; the lab drew only the active one) */
  function renderEditorBodyFor(id){
    const prev=state.activeEditor;
    state.activeEditor=id;
    try { return renderEditorBody(); } finally { state.activeEditor=prev; }
  }
  function renderWorkDoc(id){
    const d=parseWorkDoc(id);
    if(d.kind==='search'){
      const tag=d.b||'results';
      return `<article class="editor-doc" data-k="${esc(id)}"><h1>Search</h1><div class="editor-meta"><span class="meta-pill">Web search</span><span class="meta-pill">${esc(tag)}</span></div><p>Query: <strong>${esc(d.a)}</strong></p><p>This is the search-results destination opened from a working-activity row. Live web results are not fetched in this concept.</p><div class="code-block">${esc(d.a)}\n${esc(tag)}</div></article>`;
    }
    if(d.kind==='link'){
      const host=d.a||'fetched page';
      const title=d.b||host;
      return `<article class="editor-doc" data-k="${esc(id)}"><h1>${esc(title)}</h1><div class="editor-meta"><span class="meta-pill">Fetched page</span><span class="meta-pill">${esc(host)}</span></div><p>Opened from a working-activity fetch row. The live document is not retrieved in this concept; the host and title are the durable record.</p></article>`;
    }
    if(d.kind==='mcp'){
      const tool=d.a||'MCP';
      return `<article class="editor-doc" data-k="${esc(id)}"><h1>MCP · ${esc(tool)}</h1><div class="editor-meta"><span class="meta-pill">MCP call</span><span class="meta-pill">${esc(tool)}</span></div><p>${esc(d.b||'Tool call record opened from a working-activity row.')}</p><div class="code-block">${esc(tool)}</div></article>`;
    }
    if(d.kind==='app'){
      return `<article class="editor-doc" data-k="${esc(id)}"><h1>Database inspector</h1><div class="editor-meta"><span class="meta-pill">App control</span><span class="meta-pill">local</span></div><p>Schema metadata refreshed. The planner selects <strong>idx_events_tenant_created</strong>.</p><div class="code-block">index idx_events_tenant_created (tenant_id, created_at)\nplanner: index-only capable on the tenant-scoped analytics path</div></article>`;
    }
    return `<article class="editor-doc"><h1>${esc(id)}</h1><p>Opened from a working-activity row.</p></article>`;
  }

  function renderGoalEditor(){
    return `<article class="editor-doc"><h1>Optimize analytics query performance</h1><div class="editor-meta"><span class="meta-pill">Running</span><span class="meta-pill">Revision 4</span><span class="meta-pill">Goal Mode</span><span class="meta-pill">feature/query-index</span></div><p>Reduce the tenant-scoped analytics query p95 below 100 ms without exceeding the accepted write-amplification threshold, while preserving a verified rollback path.</p><h2>Current phase</h2><p>Evaluating composite index column order and reconciling the Query Analyzer recommendation with the blocked Schema Reviewer.</p><h2>Acceptance evidence</h2><div class="code-block">p95 baseline       482 ms
p95 candidate       71 ms
unit/integration     42 passed
browser assertions  14 passed
write overhead       +4.8%</div><h2>Subgoals</h2><p>1. Measure the current path. 2. Remove N+1 fan-out. 3. Validate the migration and browser workflow. 4. Produce durable evidence and rollback guidance.</p></article>`;
  }

  /* A child thread is a read-only Turn Stage feed. It must not use .transcript:
     the editor pane precedes the chat, and unscoped querySelector('.transcript')
     calls would bind the chat's spine, stream and sound to this feed. Its head is
     one row: name, status, underlined model, parent and one Read-only marker
     ("Read-only · live" while the agent works); the marker's hover card carries
     the "Read-only child thread" label and what read-only means here.
     Agent-work records, which the parent transcript hides as notes, stay in this
     feed: each run of them between the prose is one stretch row (a compact Step
     Rail, a count, a toggle that lists them; PM56_RECORDS.feedStretch). While
     the agent works, the stretch the feed ends on is live. */
  let readOnlyRender=false;
  function renderReadOnlyItems(agent){
    readOnlyRender=true;
    try{
      return renderTranscriptItems({id:'agent:'+agent.id, messages:agent.messages||[], readOnly:true, live:agent.status==='working'});
    }finally{
      readOnlyRender=false;
    }
  }
  function renderAgentEditor(agent){
    const live=agent.status==='working';
    const name=esc(agent.name);
    return `<article class="editor-doc agent-feed-doc" data-k="agent-feed:${esc(agent.id)}"><header class="agent-feed-head"><h1>${name}</h1><span class="agent-feed-status">${statusMark(agent.status,14)}<span>${esc(lblOf('subagentStatus',agent.status))}</span><span class="agent-feed-elapsed">${esc(agent.elapsed)}</span></span><u class="agent-model">${esc(agent.model)}</u><span class="agent-feed-parent" data-hover-key="agent-feed-parent-${esc(agent.id)}" data-hover-tip="Parent thread&#10;${esc(agent.parent)}">Parent: ${esc(agent.parent)}</span><span class="meta-pill agent-feed-ro" data-hover-key="agent-feed-ro-${esc(agent.id)}" data-hover-tip="Read-only child thread&#10;${live?'This agent\'s work streams here as it happens. ':''}There is no composer, and nothing in this feed acts on the parent thread.">Read-only${live?' · live':''}</span></header><div class="tx-feed" data-variant="16" data-voice="${motionVoice()}" data-readonly="1"${live?' data-feed-live="1"':''} role="log" aria-live="polite" aria-label="${name} live transcript"><div class="tx-spine-layer" data-k="tx-spine:${esc(agent.id)}" data-pm-keep aria-hidden="true"></div><div class="tx-feed-inner">${renderReadOnlyItems(agent)}</div></div><p class="chat-meta">Read-only: this agent's work streams here; there is no composer.</p></article>`;
  }
  function renderArtifactEditor(art){
    if(art.revisions && art.kind!=='plan_document' && window.PM56_ARTIFACTS)return PM56_ARTIFACTS.editor({artifact_id:art.id,artifact_version:Number(art.version),...PM56_ARTIFACTS.scopeOf(art)});
    if(art.kind==='plan'){const owned=window.PM56_PLANS?.editorBody(art.id);if(owned)return owned;}
    /* Assistant-redesign wave: ONE Plan truth, in the header chrome too. This row
       read the legacy artifact record, so the pane's own header said
       "Version 4 · Ready" directly above a card that said "Plan · V5" -- the same
       two-surfaces-disagree defect the body already had. When plans.js owns this
       artifact, the header reads the owner's version and Build state. */
    let ver=`Version ${art.version}`, stat=esc(lblOf('artifactStatus',art.status));
    if(art.kind==='plan' && window.PM56_PLANS && window.PM56_PLANS.editorPlanId){
      const pid=window.PM56_PLANS.editorPlanId(art.id);
      const rec=pid && window.PM56_PLANS.get(pid);
      if(rec){ ver=`V${rec.version}`; stat=esc(window.PM56_PLANS.buildLabel(pid)||stat); }
    }
    const meta=`<div class="editor-meta"><span class="meta-pill">${esc(art.kind)}</span><span class="meta-pill">${esc(ver)}</span><span class="meta-pill">${stat}</span><span class="meta-pill">${esc(art.updated)}</span></div>`;
    let body='';
    if (art.kind==='plan') body=renderPlanDocument(art);
    else if (art.kind==='mermaid') body=renderMermaidEditor(art);
    else if (art.kind==='dashboard') body=renderDashboardEditor(art);
    else if (art.kind==='data') body=renderDataExplorer(art);
    else if (art.kind==='quiz') body=renderQuizEditor(art);
    else if (art.kind==='periodic') body=renderPeriodicEditor(art);
    else if (art.kind==='architecture') body=renderArchitectureEditor(art);
    else if (art.kind==='flowchart') body=renderFlowEditor(art);
    else if (art.kind==='chart') body=renderChartEditor(art);
    else if (art.kind==='image') body=renderImageEditor(art);
    else if (art.kind==='evidence') body=renderEvidenceEditor(art);
    else if (art.kind==='code') body=`<p>${esc(art.summary||'')}</p><pre class="code-block">${esc(art.content||art.body||'')}</pre>`;
    else body=`<p>${esc(art.summary)}</p><div class="code-block">Artifact source, versions, lineage, export, retry, and fallback views appear here.</div>`;
    return `<article class="editor-doc" data-artifact-id="${esc(art.id)}"><h1>${esc(art.title)}</h1>${meta}${art.status==='stale'?`<div class="event-card warning"><span class="event-icon">${icon('warning',14)}</span><div class="event-copy"><strong>A newer source revision exists</strong><p>Open version history, refresh this view, or keep the pinned version.</p></div></div>`:''}${art.status==='error'?`<div class="event-card danger"><span class="event-icon">${icon('warning',14)}</span><div class="event-copy"><strong>Renderer failed safely</strong><p>The source artifact is intact. Use source fallback or retry the native renderer.</p></div><button class="soft-button" data-action="retry-artifact" data-id="${esc(art.id)}">${icon('refresh',13)} Retry</button></div>`:''}${body}</article>`;
  }

  function renderPlanDocument(art){
    /* Assistant-redesign wave: ONE Plan truth. plans.js owns the document, its
       version and its single Build control, so this pane renders the SAME
       record rather than a second hard-coded copy of the body. The literal
       string below said "Version 4 / Revision 3" while the transcript card
       said V5 -- two surfaces disagreeing about one plan. It is kept only as
       the fallback for a build with plans.js dropped from MODULES. */
    if(window.PM56_PLANS && window.PM56_PLANS.editorBody){
      const owned = window.PM56_PLANS.editorBody(art.id);
      if(owned) return owned + extRender('planEditorActions',{art});
    }
    return `<p>${esc(art.summary)}</p><h2>Decision</h2><p>Use a tenant-first composite index as the reversible first step. Remove N+1 fan-out in the same change. Keep the materialized-view design as an explicitly gated follow-up.</p><h2>Build sequence</h2><div class="code-block">1. Capture baseline EXPLAIN ANALYZE evidence
2. Add concurrent tenant_id + created_at index
3. Batch event lookup and remove N+1 queries
4. Run unit, integration, browser, and benchmark gates
5. Compare write amplification against the 8% limit
6. Approve, revise, cancel, or build from the durable chat card</div><h2>Acceptance</h2><p>p95 below 100 ms, no incorrect tenant crossover, write overhead below 8%, all tests green, and a rehearsed forward rollback migration.</p><h2>Revision history</h2><p>Revision 3 added the rollback gate, materialized-view fallback, owner, and benchmark evidence package.</p><div class="plan-actions"><button class="soft-button" data-action="revise-plan" data-id="${esc(art.id)}">${icon('edit',13)} Revise</button><button class="primary-button" data-action="build-plan" data-id="${esc(art.id)}">${icon('play',13)} Build</button></div>${extRender('planEditorActions',{art})}`;
  }

  /* Hoisted so copy-mermaid can copy the real source instead of claiming to. */
  const MERMAID_SOURCE=`flowchart LR
  Chat[Chat Thread] --> Work[Inline Working Animation]
  Chat --> Activity[Chat Activity Bar]
  Activity --> Detail[Activity Detail]
  Detail --> Editor[File Editor]
  Work --> Agents[Read-only Child Threads]
  Chat --> Artifact[Native Visual Artifacts]`;
  function renderMermaidEditor(art){
    const source=MERMAID_SOURCE;
    if(state.artifactState.mermaidSource) return `<div class="plan-actions"><button class="soft-button" data-action="toggle-mermaid-source">${icon('eye',13)} Render</button><button class="soft-button" data-action="copy-mermaid">${icon('copy',13)} Copy source</button></div><div class="code-block">${esc(source)}</div>`;
    return `<div class="plan-actions"><button class="soft-button" data-action="toggle-mermaid-source">${icon('code',13)} Source</button><button class="soft-button" data-action="open-artifact" data-id="${esc(art.id)}">${icon('expand',13)} Fit</button></div><div class="artifact-preview mermaid" style="min-height:330px"><svg viewBox="0 0 760 300" width="100%" height="100%"><defs><linearGradient id="mg" x1="0" x2="1"><stop stop-color="var(--accent)"/><stop offset="1" stop-color="var(--accent-2)"/></linearGradient><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" fill="var(--muted)"/></marker></defs>${[['Chat Thread',30,120],['Working Animation',225,42],['Activity Bar',225,120],['Visual Artifacts',225,198],['Activity Detail',440,120],['Editor + Child Threads',575,120]].map((n,i)=>`<g><rect x="${n[1]}" y="${n[2]}" width="150" height="48" rx="12" fill="${i===0?'url(#mg)':'var(--surface-3)'}" stroke="var(--border-strong)"/><text x="${n[1]+75}" y="${n[2]+29}" fill="${i===0?'white':'var(--text)'}" text-anchor="middle" font-size="12" font-family="var(--font-ui)">${n[0]}</text></g>`).join('')}<g fill="none" stroke="var(--muted)" stroke-width="2" marker-end="url(#arr)"><path d="M180 144 C205 144 205 66 225 66"/><path d="M180 144H225"/><path d="M180 144 C205 144 205 222 225 222"/><path d="M375 144H440"/><path d="M590 144H575"/></g></svg></div>`;
  }

  function renderDashboardEditor(){
    const metrics=[['p50','31 ms','−79%'],['p95','71 ms','−86%'],['Throughput','1,840/s','+164%'],['Cache hit','78%','+21 pt'],['Write overhead','4.8%','within gate'],['Rows scanned','1.2k','−98%']];
    return `<div class="plan-actions"><button class="soft-button" data-action="chart-metric" data-value="p95">p95</button><button class="soft-button" data-action="chart-metric" data-value="throughput">Throughput</button><button class="soft-button" data-action="chart-metric" data-value="cache">Cache</button></div><div class="metric-grid" style="grid-template-columns:repeat(3,1fr)">${metrics.map(m=>`<div class="metric-card"><label>${m[0]}</label><strong>${m[1]}</strong><span style="color:var(--positive);font-size:10px">${m[2]}</span></div>`).join('')}</div><h2>${esc(state.artifactState.chartMetric)} comparison</h2><div class="artifact-preview" style="min-height:280px"><div class="mini-graph" style="height:260px">${[38,62,45,82,56,91,68,43,77,100,72,88].map((h,i)=>`<i style="height:${h}%;animation-delay:${i*35}ms" title="Run ${i+1}: ${h}"></i>`).join('')}</div></div>`;
  }

  function renderDataExplorer(){
    const rows=[['tenant-084','dashboard','71 ms','hit','Index Scan'],['tenant-021','export','83 ms','miss','Index Scan'],['tenant-084','cohort','52 ms','hit','Index Only'],['tenant-103','dashboard','109 ms','miss','Index Scan'],['tenant-021','events','41 ms','hit','Index Only']];
    const filter=state.artifactState.dataFilter;
    const shown=filter==='all'?rows:rows.filter(r=>r[3]===filter);
    return `<div class="plan-actions"><button class="soft-button" data-action="data-filter" data-value="all">All</button><button class="soft-button" data-action="data-filter" data-value="hit">Cache hits</button><button class="soft-button" data-action="data-filter" data-value="miss">Cache misses</button></div><div class="code-block" style="white-space:normal;padding:0;overflow:auto"><table style="width:100%;border-collapse:collapse;font:12px var(--font-mono)"><thead><tr>${['Tenant','Route','Duration','Cache','Plan'].map(h=>`<th style="text-align:left;padding:9px;border-bottom:1px solid var(--border)">${h}</th>`).join('')}</tr></thead><tbody>${shown.map(r=>`<tr>${r.map(c=>`<td style="padding:9px;border-bottom:1px solid var(--border);color:${c==='hit'?'var(--positive)':c==='miss'?'var(--warning)':'inherit'}">${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  }

  function renderQuizEditor(){
    const ans=state.artifactState.quizAnswer;
    return `<p>Which index order best matches a query filtered by equality on <code>tenant_id</code> and sorted by newest <code>created_at</code>?</p><div class="choice-grid">${['created_at, tenant_id','tenant_id, created_at','event_type, tenant_id','created_at only'].map((x,i)=>`<button class="choice ${ans===i?'selected':''}" data-action="quiz-answer" data-value="${i}">${esc(x)}</button>`).join('')}</div>${ans!==null?`<div class="event-card ${ans===1?'positive':'warning'}" style="margin-top:10px"><span class="event-icon">${icon(ans===1?'check':'info',14)}</span><div class="event-copy"><strong>${ans===1?'Correct':'Review the leading-column rule'}</strong><p>${ans===1?'Equality on tenant_id belongs first; created_at then supports the ordered range.':'The leading column should match the stable equality predicate in this workload.'}</p></div></div>`:''}`;
  }

  function renderPeriodicEditor(){
    const cells=[['FE','Frontend','A'],['BE','Backend','A'],['DB','Database','S'],['BR','Browser','A'],['MO','Motion','S'],['PL','Planning','A'],['AU','Audit','S'],['RS','Rust','A'],['SL','Slint','A'],['SE','Security','B'],['DX','Developer UX','A'],['ML','Models','S']];
    return `<p>Capability cells combine qualification, freshness, specialty, model cost, and current availability.</p><div style="display:grid;grid-template-columns:repeat(6,1fr);gap:7px">${cells.map((c,i)=>`<button class="choice" data-action="periodic-cell" data-value="${esc(c[1])}" style="aspect-ratio:1;display:grid;place-items:center;text-align:center;background:${i%3===0?'color-mix(in srgb,var(--accent) 12%,var(--surface-3))':'var(--surface-3)'}"><strong style="font-size:18px">${c[0]}</strong><span style="font-size:9px;color:var(--muted)">${c[1]}</span><b style="font-size:10px;color:var(--positive)">${c[2]}</b></button>`).join('')}</div>`;
  }

  function renderArchitectureEditor(){
    return `<div class="artifact-preview" style="min-height:360px"><svg viewBox="0 0 820 360" width="100%" height="100%">${[['TrueNAS Server',330,130,160,76],['Windows Host',50,45,150,58],['Mac Client',55,255,150,58],['Linux Host',620,45,150,58],['Web Client',615,255,150,58]].map((n,i)=>`<g><rect x="${n[1]}" y="${n[2]}" width="${n[3]}" height="${n[4]}" rx="14" fill="${i===0?'color-mix(in srgb,var(--accent) 22%,var(--surface-3))':'var(--surface-3)'}" stroke="var(--border-strong)"/><text x="${n[1]+n[3]/2}" y="${n[2]+n[4]/2}" fill="var(--text)" text-anchor="middle" font-family="var(--font-ui)" font-size="13">${n[0]}</text></g>`).join('')}<g stroke="var(--accent-2)" fill="none" stroke-width="2" stroke-dasharray="6 5"><path d="M200 74 330 150"/><path d="M205 284 330 190"/><path d="M620 74 490 150"/><path d="M615 284 490 190"/></g></svg></div>`;
  }
  function renderFlowEditor(){ return `<div class="artifact-preview" style="min-height:320px"><svg viewBox="0 0 760 300" width="100%" height="100%"><g font-family="var(--font-ui)" font-size="12" text-anchor="middle">${[['Plan created',40,120,130],['Review',210,120,110],['Approve',390,45,110],['Revise',390,120,110],['Cancel',390,195,110],['Build',580,45,110],['Durable card',580,160,130]].map((n,i)=>`<g><rect x="${n[1]}" y="${n[2]}" width="${n[3]}" height="46" rx="12" fill="${i===0?'var(--accent)':'var(--surface-3)'}" stroke="var(--border-strong)"/><text x="${n[1]+n[3]/2}" y="${n[2]+28}" fill="${i===0?'white':'var(--text)'}">${n[0]}</text></g>`).join('')}</g><g stroke="var(--muted)" fill="none" stroke-width="2"><path d="M170 143H210M320 143C350 143 350 68 390 68M320 143H390M320 143C350 143 350 218 390 218M500 68H580M500 143C540 143 540 183 580 183M500 218C540 218 540 183 580 183"/></g></svg></div>`; }
  function renderChartEditor(){ return renderDashboardEditor(); }
  function renderImageEditor(){ return `<div class="artifact-preview" style="min-height:520px"><div class="generated-scene"></div><div style="position:absolute;inset:12%;border:1px solid rgb(255 255 255/.18);border-radius:28px;background:rgb(8 10 22/.55);backdrop-filter:blur(16px);display:grid;grid-template-columns:180px 1fr;overflow:hidden"><div style="border-right:1px solid rgb(255 255 255/.12);padding:20px"><div style="height:14px;width:80%;border-radius:7px;background:rgb(255 255 255/.18);margin-bottom:18px"></div>${[1,2,3,4,5].map(i=>`<div style="height:32px;border-radius:10px;background:${i===2?'rgb(171 130 255/.35)':'rgb(255 255 255/.07)'};margin:7px 0"></div>`).join('')}</div><div style="padding:28px"><div style="height:26px;width:44%;border-radius:8px;background:rgb(255 255 255/.18)"></div><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:25px">${[1,2,3,4,5,6].map((_,i)=>`<div style="height:${i<3?110:160}px;border-radius:18px;background:linear-gradient(145deg,rgb(255 255 255/.13),rgb(255 255 255/.05));border:1px solid rgb(255 255 255/.12)"></div>`).join('')}</div></div></div></div>`; }
  function renderEvidenceEditor(){ return `<p>Browser, console, network, screenshot, and benchmark evidence are grouped by acceptance gate.</p><div class="metric-grid"><div class="metric-card"><label>Assertions</label><strong>14 / 14</strong></div><div class="metric-card"><label>Console errors</label><strong>0</strong></div><div class="metric-card"><label>Network failures</label><strong>0</strong></div></div><h2>Evidence log</h2><div class="code-block">09:41:12  Opened dashboard at 1440 × 900
09:41:14  Query card visible; no clipping
09:41:18  Opened Model picker and effort sidecar
09:41:22  Sidecar remained on root-menu side
09:41:28  Started browser-control Working Animation
09:41:43  Completed questionnaire morph
09:41:51  Console: clean
09:41:52  Network: clean</div>`; }

  /* One diff row. Line numbers come from l.old / l.new and are NEVER computed
     here -- doing the arithmetic locally is exactly what produced the fake this
     replaces. `kind` maps straight onto the classes styles.css already carries
     (.diff-line.add / .del / .focus); `meta` has no rule there and Wave 1B has
     closed that file, so its muted tone is inline. */
  function renderDiffLine(l, focusLine, deletedFile){
    const cls = l.kind==='add' ? 'add' : l.kind==='del' ? 'del' : '';
    if(l.kind==='meta') return `<span class="diff-line" style="color:var(--subtle)">      ${esc(l.text)}</span>`;
    /* Focus the row the Activity panel said it was opening at: the NEW line
       number, except in a deleted file where only old numbers exist. */
    const num = l.kind==='del' ? l.old : (l.new!=null ? l.new : l.old);
    const focusNum = deletedFile ? l.old : l.new;
    const focus = focusLine!=null && focusNum===focusLine;
    const sign = l.kind==='add' ? '+' : l.kind==='del' ? '-' : ' ';
    return `<span class="diff-line ${cls}${focus?' focus':''}">${String(num==null?'':num).padStart(4)} ${sign} ${esc(l.text)}</span>`;
  }

  /* Reads changes[].hunks (FIXTURE_SCHEMA.md section 1). Until the Wave 2 Demo
     Data agent shipped that field this renderer FABRICATED its own diff: 18
     generated lines printing the same CREATE INDEX migration for every path,
     so opening three different changed files showed three copies of the same
     SQL. When a record has no hunks the honest empty state is shown -- source
     is not invented here.
     white-space:pre is set inline because the hardening layer (styles.css:419)
     relaxes .code-block to pre-wrap, which is right for prose blocks and wrong
     for a diff: wrapping breaks the gutter alignment. Inline keeps that
     override local to the file editor. */
  function renderFileEditor(path){
    const c=D.changes.find(x=>x.path===path);
    const line=state.fileFocus?.[path]||c?.line||null;
    const deleted=c?.status==='deleted';
    const statusLabel=(D.labels&&D.labels.changeStatus&&D.labels.changeStatus[c?.status])
      || (c?.status ? String(c.status).replace(/^./,ch=>ch.toUpperCase()) : 'Working tree');
    const hunks=Array.isArray(c?.hunks)?c.hunks:[];
    const meta=`<div class="editor-meta"><span class="meta-pill">${esc(statusLabel)}</span>${c?.oldPath?`<span class="meta-pill">Renamed from ${esc(c.oldPath)}</span>`:''}${line?`<span class="meta-pill">Focused at line ${line}</span>`:''}${c?.language?`<span class="meta-pill">${esc(c.language)}</span>`:''}<span class="meta-pill">${c?`+${c.add} \u2212${c.del}`:'Working tree'}</span>${hunks.length>1?`<span class="meta-pill">${hunks.length} hunks</span>`:''}</div>`;
    const body = hunks.length
      ? hunks.map(h=>`<div class="code-block" style="white-space:pre" data-k="hunk:${esc(path)}:${esc(h.header||'')}"><span class="diff-line" style="color:var(--subtle)">${esc(h.header||'')}</span>\n${h.lines.map(l=>renderDiffLine(l,line,deleted)).join('\n')}</div>`).join('')
      : `<div class="event-card"><span class="event-icon">${icon('info',14)}</span><div class="event-copy"><strong>No diff recorded for this file</strong><p>This change record carries no hunks, so there is nothing to show. Source is not invented here.</p></div></div>`;
    return `<article class="editor-doc" data-k="file:${esc(path)}"><h1>${esc(path)}</h1>${meta}<p>${esc(c?.summary||'File opened from the Chat Activity Detail panel.')}</p>${body}</article>`;
  }

  function renderHistoryContent(flyout=false){
    const q=state.historySearch.trim().toLowerCase();
    const filtered=state.threads.filter(t=>!q || `${t.title} ${t.summary} ${t.messages.filter(m=>!isInternalNote(m)).map(m=>m.body||m.title||m.detail||'').join(' ')}`.toLowerCase().includes(q));
    const groups=[
      ['pinned','Pinned',filtered.filter(t=>!t.archived&&t.pinned)],
      ['recent','Recent',filtered.filter(t=>!t.archived&&!t.pinned)],
      ['archived','Archived',filtered.filter(t=>t.archived)]
    ];
    const histPinned=document.body.dataset.phDrawer==='pinned';
    const pinTitle=histPinned?'Unpin — float the drawer over the chat again':'Pin left — reserve a gutter so the transcript stays usable';
    const sections=state.historySections||{pinned:true,recent:true,archived:false};
    const sectionHtml=groups.map(([key,name,items])=>{
      const open=sections[key]!==false;
      return `<section class="history-section" data-section="${key}" data-collapsed="${open?'false':'true'}">`+
        `<button type="button" class="section-head" data-action="toggle-history-section" data-section="${key}" aria-expanded="${open?'true':'false'}">`+
        `<span class="section-chev" aria-hidden="true">${icon('down',11)}</span>`+
        `<span class="section-label">${name}</span></button>`+
        `<div class="section-body">${items.length?items.map(renderThreadRow).join(''):`<div class="section-empty">No matching ${name.toLowerCase()} threads.</div>`}</div></section>`;
    });
    if (HOSTED && window.PM56_PROJECT_CHAT) {
      sectionHtml.splice(2, 0, '<div class="pjx-history-slot" data-k="project-chat-history" data-query="'+esc(q)+'" data-pm-keep></div>');
    }
    /* historyChrome still receives [name,items] pairs for any extension chrome. */
    const chromeGroups=groups.map(([,name,items])=>[name,items]);
    return `<div class="history-head"><button class="soft-button hh-new-thread" data-action="new-thread"${hoverAttrs('new-thread','Start a new thread')}>${icon('plus',16,'hh-plus-glyph')}<span class="hh-new-label">New thread</span></button><button class="icon-button ph-head-pin ${histPinned?'is-pinned':''}" data-action="ph-toggle-pin" aria-pressed="${histPinned}"${hoverAttrs('hist-pin',pinTitle)}>${icon(histPinned?'unpin':'pin',13)}</button><button class="icon-button" data-action="close-history"${hoverAttrs('hist-close','Close history')}>${icon('close',13)}</button></div>${extRender('historyChrome',{flyout,groups:chromeGroups})}<div class="history-search"><label class="input-wrap"${hoverAttrs('hist-search','Search active and archived threads')}>${icon('search',13)}<input data-input="history-search" value="${esc(state.historySearch)}" placeholder="Search active and archived threads…" aria-label="Search active and archived threads"></label></div><div class="history-scroll" data-scroll-key="history">${sectionHtml.join('')}</div>`;
  }

  function renderThreadRow(t){
    return `<div class="thread-row ${t.id===state.selectedThread?'active':''}" data-k="thread:${esc(t.id)}" data-action="select-thread" data-id="${esc(t.id)}" tabindex="0"${hoverAttrs('thread-st-'+t.id,statusLabel(t.status))}><span class="thread-lead"><span class="thread-status-slot">${extReplace('threadRowStatus',{thread:t,variant:state.variants[1]},renderStatus(t,state.variants[1]))}</span></span><div class="thread-copy"><div class="thread-title"><span class="thread-time">${esc(t.updated)}</span><span class="thread-name">${esc(t.title)}</span></div><div class="thread-sub"><span class="summary">${esc(t.summary)}</span></div></div><button class="icon-button thread-more" data-action="thread-menu" data-id="${esc(t.id)}" data-menu-anchor="thread-${esc(t.id)}"${hoverAttrs('thread-more-'+t.id,'Thread options')}>${icon('more',14)}</button></div>`;
  }

  function renderHistory(){ return `<aside class="history-panel" data-k="history-panel" data-history-variant="${state.variants[1]}">${renderHistoryContent(false)}<div class="panel-resize" data-resize="history"></div></aside>`; }
  function formatText(body){
    return esc(body).split(/\n{2,}/).map(p=>`<p>${p.replace(/\n/g,'<br>')}</p>`).join('');
  }

  /* ---- transcript item identity (Chat WOW M1) ------------------------
     Every item's root tag is stamped with a stable key and with what it IS:
       data-k        msg:<id>, unless the item already keys itself
       data-role     user | assistant | system
       data-msg-type the message type (the generic event card had no hook)
       data-family   prose | user | work | deliverable | needs | people | time | ledger
       data-turn     turn ordinal (a user turn opens one)
       data-turn-pos first | mid | last | only (assistant side), user (user side)
     Keys make an insert or a reveal animate the RIGHT item: unkeyed items
     matched by position, so a mid-list reveal rewrote every later article and
     played the entrance on the last one. Families let one stylesheet give each
     kind of item its own silhouette without touching the modules that render
     them. The list stays flat -- no wrappers -- so direct-child selectors and
     every harness that walks .transcript-inner keep working. */
  const FAMILY_BY_TYPE={
    'eli5-example-answer':'prose','bc-capture':'user',
    working:'work','order-export-work':'work','b16-work':'work','b17-work':'work',
    'plan-card':'deliverable','plan-card-v2':'deliverable',artifact:'deliverable','af-eli5-preview':'deliverable',
    'b18-result':'deliverable','agent-work':'deliverable','revert-turn':'deliverable','debug-investigation':'deliverable',
    'af-investigation':'deliverable','b14-discovery':'deliverable','b13-wonderer':'deliverable',
    permission:'needs','question-receipt':'needs','bsd-advice':'needs','bsd-advice-v3':'needs','tool-error':'needs',
    'model-unavailable':'needs',blocked:'needs',waiting:'needs',
    'collab-run':'people','live-agents':'people',crew:'people',
    'sched-message':'time'
  };
  function familyOf(m){
    const ext=extFirst('transcriptFamily',{m});
    if(ext) return ext;
    if(m.type==='text') return m.role==='user'?'user':'prose';
    return FAMILY_BY_TYPE[m.type]||'ledger';
  }
  const STAMP_HEAD=/^(\s*(?:<!--[\s\S]*?-->\s*)*)<([a-zA-Z][\w-]*)((?:\s[^>]*)?)>/;
  function stampItem(html,attrs){
    const mt=STAMP_HEAD.exec(html);
    if(!mt) return html;
    const at=mt[3]||'';
    let add='';
    for(const [k,v] of attrs){
      if(v==null) continue;
      if(new RegExp('\\s'+k+'\\s*=').test(at)) continue;   // the item's own value wins
      add+=` ${k}="${esc(String(v))}"`;
    }
    return mt[1]+'<'+mt[2]+add+at+'>'+html.slice(mt[0].length);
  }
  function renderTranscriptItems(t){
    const items=[];
    let turn=0;
    const msgs=t.messages;
    for(let i=0;i<msgs.length;i++){
      const m=msgs[i];
      /* Parent transcript: agent-work notes stay hidden (messageVisible). The
         read-only feed is that agent's live record, so its agent-work records
         stay in place, gathered into stretches: every agent-work record up to
         the next item the feed shows is one item. Nothing else this gate
         hides is pulled back in. */
      if(readOnlyRender && m.type==='agent-work'){
        const run=[m];
        let j=i+1;
        for(;j<msgs.length;j++){
          if(msgs[j].type==='agent-work') run.push(msgs[j]);
          else if(messageVisible(msgs[j])) break;
        }
        i=j-1;
        const html=renderFeedStretch(run, !!t.live && j>=msgs.length);
        if(!html) continue;
        /* one family for every stretch (agent work's own), whatever its first
           record references, so each meets the spine with the same tick */
        const fam=FAMILY_BY_TYPE['agent-work']||familyOf(m);
        items.push({m,html,fam,turn,side:'assistant'});
        continue;
      }
      if(!messageVisible(m)) continue;
      const html=renderMessage(m,t);
      if(!html||!String(html).trim()) continue;
      const fam=familyOf(m);
      if(fam==='user') turn++;
      items.push({m,html,fam,turn,side:fam==='user'?'user':'assistant'});
    }
    const byTurn={};
    for(const it of items) if(it.side==='assistant') (byTurn[it.turn]=byTurn[it.turn]||[]).push(it);
    for(const k in byTurn){ const list=byTurn[k]; list.forEach((it,i)=>{ it.pos=list.length===1?'only':i===0?'first':i===list.length-1?'last':'mid'; }); }
    return items.map(it=>stampItem(it.html,[
      ['data-k',it.m.id?'msg:'+it.m.id:null],
      ['data-role',it.m.role||'system'],
      ['data-msg-type',it.m.type||'text'],
      ['data-family',it.fam],
      ['data-turn',it.turn],
      ['data-turn-pos',it.side==='user'?'user':it.pos],
      ['data-flight',window.PM56_STREAM&&window.PM56_STREAM.flightPending(it.m.id)?'1':null]
    ])).join('');
  }
  /* A thread switch (and boot) mounts every item at once; their entrances are
     finished so the thread arrives as one piece instead of thirty cards fading
     in together. Only items that arrive afterwards animate in. */
  function finishEntrances(root){
    root=root||document.querySelector('.transcript-inner');
    if(!root||!root.getAnimations) return;
    for(const a of root.getAnimations({subtree:true})){
      if(typeof CSSAnimation!=='undefined' && !(a instanceof CSSAnimation)) continue;
      const tm=a.effect&&a.effect.getTiming&&a.effect.getTiming();
      if(!tm||tm.iterations===Infinity) continue;
      try{ a.finish(); }catch(e){}
    }
  }

  /* Chat WOW theme voices: one choreography, four personalities (basic, friendly,
     glass, retro). Light and dark share a voice. Demo Studio can pin a voice to
     judge it on any theme. */
  function motionVoice(){
    const v=state.motionVoice;
    if(v&&v!=='auto') return v;
    const fam=String(state.theme||'basic').split('-')[0];
    /* NieR Mode (nier.js) moves in Retro's stepped, mechanical voice; nier.css strips Retro's glow under its contract. */
    if(fam==='nier') return 'retro';
    return ['basic','friendly','glass','retro'].includes(fam)?fam:'basic';
  }
  function renderChat(){
    const t=activeThread();
    /* keyed, with the grid's other children (A1): a docked Activity Detail or a pinned History coming or going ahead
       of it must not make the reconcile take the stage for a new node and replay the transcript */
    return `<section class="chat-stage" data-k="chat-stage" data-shell="${state.variants[0]}"${HOSTED&&window.PM56_PROJECT_CHAT?.docked()?' data-project-chat-open':''}>
      ${renderChatHeader(t)}
      <div class="lens-dock" data-k="context-lens-dock">${renderInlineLens()}</div>
      <div class="transcript" data-variant="${state.variants[5]}" data-voice="${motionVoice()}" data-scroll-key="transcript"><div class="tx-spine-layer" data-k="tx-spine" data-pm-keep aria-hidden="true"></div><div class="transcript-inner">${renderTranscriptItems(t)}</div></div>
      ${renderDecisionHost()}
      ${renderChatFloat()}
      ${renderComposer()}
      ${state.activity.open&&!activityDocked()?renderActivityPanel('cover'):''}
      ${HOSTED&&window.PM56_PROJECT_CHAT?'<div class="pjx-npc-dock" data-k="project-chat-dock" data-pm-keep></div>':''}
    </section>`;
  }

  /* F0b (g), DESIGN-SPEC 8.14 amendment G-34: the header title is a host PREFS can style.
     The state comes from PM56_FEATURES.state().title (idle when that module is absent); each
     word is its own span keyed by position and word, so an unchanged word keeps its node and
     a changed one enters fresh (PREFS's shimmer and word morph). headerExtras is untouched. */
  function titleState(t){
    const F=window.PM56_FEATURES&&typeof window.PM56_FEATURES.state==='function'?window.PM56_FEATURES.state():null;
    const T=F&&F.title; if(!T||!t) return 'idle';
    if(T.pending&&T.pending[t.id]) return 'naming';
    if(T.locks&&T.locks[t.id]) return 'locked';
    const a=T.attempts&&T.attempts[t.id], last=a&&a.length?a[a.length-1]:null;
    return last&&last.outcome==='unavailable'?'unavailable':'idle';
  }
  function titleWords(t){
    return String(t.title||'').split(/\s+/).filter(Boolean)
      .map((w,i)=>`<span class="pmx-chat-title-word" data-k="tw:${i}:${esc(w)}" style="--i:${i}">${esc(w)}</span>`).join(' ');
  }
  /* The header's status: the thread's live status mark (PM56_NEON.status, keyed st:<status> so a change replays its
     one-shot) beside the word. The .status-dot it replaces stays for the history takes that draw dots; without the
     neon module the dot comes back. */
  function headerStatusMark(s){
    const N=window.PM56_NEON;
    return N&&typeof N.status==='function' ? N.status(s,13) : `<i class="status-dot ${esc(s)}"></i>`;
  }
  /* The word beside it takes the mark's tone (final review, 2026-10-03: it was the warning amber for every status, so
     Ready, Paused and Complete read lit beside their unlit or green marks); neon-icons.css section 12 colours it. */
  function headerStatusTone(s){
    const k=neonStatusKey(s);
    return k ? ` data-tone="${esc(window.PM56_NEON.STATUS[k].tone)}"` : '';
  }
  function renderChatHeader(t){
    /* Demo fixture status is a snapshot. For its work/idle states the live
       turn owns the label, including a reply still streaming after its card. */
    const liveGoal=window.PM56_GOAL?.get(t.id),livePlan=window.PM56_PLANS?.current(t.id);
    const busy=turnBusy(t.id)||!!(liveGoal?.status==='active'&&liveGoal.workRef&&(liveGoal.workRef.kind==='order_export'||livePlan?.workRef))||!!(livePlan?.workRef&&livePlan.status==='building'&&!livePlan.attention);
    const finished=t.messages.some(m=>m.type==='working'&&workRecFor(m)?.completed);
    const status=(t.status==='idle'||t.status==='working')&&(busy||finished)?(busy?'working':'idle'):t.status;
    /* Context ring percentage. The ring's value is an INLINE style attribute, so no
       module stylesheet can reach it -- it has to be resolved here. PM56_CTX comes from
       context.js; the fallback is the historical literal, so this line is a no-op when
       that module is absent. */
    const cp=(window.PM56_CTX&&window.PM56_CTX.ringPct)?window.PM56_CTX.ringPct():64;
    return `<div class="chat-header">
      <button class="icon-button" data-action="toggle-history"${hoverAttrs('open-history','Open thread history')}>${icon('history',14)}</button>
      <button class="icon-button" data-action="new-thread"${hoverAttrs('new-thread','Start a new thread')}>${icon('plus',16,'hh-plus-glyph')}</button>
      ${HOSTED&&window.PM56_PROJECT_CHAT?`<button type="button" class="icon-button pjx-newsplit" data-k="project-chat-new-menu" data-action="project-chat-new-menu" data-c-key="chat:newsplit" aria-haspopup="menu" aria-label="New chat options"${hoverAttrs('project-chat-new-menu','New chat options')}>${icon('down',12)}</button>`:''}
      <div class="chat-title" data-pmx-title-state="${titleState(t)}"><span class="pmx-chat-title">${titleWords(t)}</span>${extRender('headerTitleAfter',{thread:t})}<span class="chat-state"${headerStatusTone(status)}>${headerStatusMark(status)}${esc(statusLabel(status))}</span></div>
      <span class="chat-head-spacer"></span>
      ${extRender('headerLeading',{thread:t})}
      <button class="icon-button" data-action="thread-search" data-menu-anchor="thread-search"${hoverAttrs('thread-search','Search this thread or every thread')}>${icon('search',14)}</button>
      ${extRender('headerExtras',{thread:t})}
      <button class="context-ring" style="--context-pct:${cp}" data-action="context-menu" data-menu-anchor="context-ring" data-value="${cp}"${hoverAttrs('context-ring','Context '+cp+'% used')}></button>
      ${HOSTED?`<button class="icon-button pm56-column-btn" data-action="pm56-column-menu" data-menu-anchor="pm56-column"${hoverAttrs('pm56-column','Chat options')}>${icon('more',14)}</button>`:''}
    </div>`;
  }

  /* Turn playback gating: a message with `revealAfter` waits for that work
     run to complete, and a working card with a `workId` waits for its record
     to exist (the sequencer creates the record when the burst actually
     starts, so the card appears the moment its work begins). */
  function isInternalNote(m){
    if(!m)return false;
    if(m.internalOnly)return true;
    if(m.type==='agent-work'&&window.PM56_RECORDS?.reference(m)?.kind==='note')return true;
    return false;
  }
  function messageVisible(m){
    if(isInternalNote(m))return false;
    if(m.revealAfter&&!(state.works[m.revealAfter]&&state.works[m.revealAfter].completed)) return false;
    if(m.type==='working'&&m.workId&&!state.works[m.workId]) return false;
    /* Thought Stream: a reply waits under its thinking block until the reasoning hands over (thought-stream.js) */
    if(m.thoughtGate) return false;
    if(heldByWorkGate(m)) return false;
    return true;
  }
  /* Demo timing (Jared, 2026-10-23). A demo thread is preloaded: when the PRIMARY record (state.work, the card with
     no workId) plays in one, every later turn of the fixture is already rendered under the card, and each height
     change of the animating card moved all of it -- the whole transcript jumping while the reader watched unrelated
     text. A live turn never has that: what follows the work arrives after it. So while the primary run plays, the
     fixture messages after its card are held, and they appear when it completes, below the finished card, without
     moving the reader (settleWorkGate). Only messages that came with the fixture are held; anything the reader or a
     handler added (a send, a receipt, an approval) shows as it always has. switchThread drops the gate (it stops the
     run), so a thread entered later shows its whole history; boot and Reset all arm it for the run they autostart.
     Stop, the card's Reset, and a pause, a step or an inspect of the run end the turn (g.ended, Round 3 C); a resume
     does not re-arm it (startWorking arms only a run that starts from its beginning), and anything new
     in the thread lifts it (settleWorkGate). Only a tail that is wholly the fixture's is held: a message added after
     the card earlier would otherwise come back below the turns it was written after. state.workGate = {tid, card,
     ids, n, cut}, n the thread's length when it was armed. */
  function armWorkGate(){
    state.workGate=null;
    const tid=state.selectedThread, t=state.threads.find(x=>x.id===tid), fx=(D.threads||[]).find(x=>x.id===tid);
    if(!t||!fx) return;
    const i=t.messages.findIndex(m=>m.type==='working'&&!m.workId);
    if(i<0) return;
    const fixture=new Set(fx.messages.map(m=>m.id).filter(Boolean)), tail=t.messages.slice(i+1);
    if(!(tail.length&&tail.every(m=>m.id&&fixture.has(m.id)))) return;
    /* Round 3 (A): a tail already on screen (a restart in a thread read to its end, a card's Play, Reset all) is not
       a shrink of the card: the render that hides it is a cut (renderApp, rewindTranscript), not a held room */
    const inner=tEl()?.querySelector('.transcript-inner');
    const cut=!!inner&&tail.some(m=>inner.querySelector(`:scope > [data-k="msg:${CSS.escape(m.id)}"]`));
    state.workGate={tid, card:t.messages[i].id||null, ids:tail.map(m=>m.id), n:t.messages.length, cut};
  }
  function heldByWorkGate(m){
    const g=state.workGate;
    return !!(g&&m&&m.id&&g.tid===state.selectedThread&&!state.work.completed&&g.ids.includes(m.id));
  }
  /* Round 3 (E): turn-stream keeps its shrink room for the whole of a run while that run's card is the last thing
     in the transcript with a height and the run is running: a gated demo run (its later turns held), a live agent
     turn (its answer waits for the card), a scripted chain's current card, Queued Message's run. With nothing below
     the card every shrink of it moved all the text above it down and the next growth moved it back (Live agent turn
     175 px down r5, Long agent turn 280 down r9, Multi Orbit 206 down r15 at a 442 px column); the floor only
     ratchets up, capped at RUN_ROOM_MAX (turn-stream.js). It ends when the run stops running (pause, step, Stop,
     completion, a thread switch) or when anything with a height mounts below the card (a revealed tail, an answer,
     an approval ask, a receipt). The reader's own close of the card's history or a phase gives its room back by
     itself (letRoomGo). */
  function lastCardRec(){
    const inner=tEl()?.querySelector('.transcript-inner'); if(!inner) return null;
    let last=inner.lastElementChild;
    while(last&&last.getBoundingClientRect().height<=0) last=last.previousElementSibling;
    if(!last||!last.classList.contains('working-card')) return null;
    const wid=last.dataset.card;
    return (wid==='primary'?state.work:(wid?state.works[wid]:null))||null;
  }
  function runHoldsRoom(){ const rec=lastCardRec(); return !!(rec&&rec.running&&!rec.completed); }
  /* Round 3 (D): the reader closed the card's history or a phase: turn-stream lets the room that close gives back
     go now, eased, instead of holding it for SHRINK_HOLD; the next shrink starts the run-long hold again */
  /* Round 3 (review): it says whether the close was on the running last card; a close on an earlier card gives back
     only the rows it closed */
  function letRoomGo(rec){ try{ const S=window.PM56_STREAM; if(S&&S.letGo) S.letGo(!!rec&&rec===lastCardRec()&&!!rec.running&&!rec.completed); }catch(e){} }
  /* Called by renderApp before it captures the scroll. A gate whose thread is no longer shown is dropped; one whose
     turn is over is lifted, and that render is the reveal: the reader stops following, so the held messages
     mount below the fold instead of the transcript gliding a whole thread's height to the new bottom, and the card's
     follower stands down for the frame (restoreScroll), so the text above the finished card stays where it is while
     the card settles and the first held message rises under it. The jump-to-latest control says more arrived.
     The turn is over when the run completes, when Stop, the card's Reset or a pause ends it (g.ended): that is the
     still reveal. Anything that arrives in the thread lifts the gate too, so the fixture's later turns show above
     it, but the reader's follow is kept ('grow'). */
  function settleWorkGate(){
    const g=state.workGate; if(!g) return false;
    if(g.tid!==state.selectedThread){ state.workGate=null; return false; }
    const over=state.work.completed||g.ended;
    if(!over&&activeThread().messages.length===g.n) return false;
    state.workGate=null;
    /* Round 3 (B): only the end of the turn (completion, Stop, the card's Reset, a pause -- C) is the still reveal.
       Something that arrives (a send, Send now, a receipt) lifts the gate with the reader's follow as it was: a
       reader at the bottom is put at the new bottom in that render (renderApp), on what arrived. The still reveal
       left them at the card with the receipt 1,761 px below in a 603 px view. */
    if(!over) return 'grow';
    tStick=false; cancelGlide();
    return 'still';
  }
  /* One stretch of agent work in the read-only feed (PM56_RECORDS.feedStretch
     owns the markup and the toggle). The stretch id is its first record's id. A
     stretch is live while the agent works and nothing follows it in the feed.
     Without the records module each record falls back to its one-line row. */
  function renderFeedStretch(run, live){
    const R=window.PM56_RECORDS;
    if(R&&typeof R.feedStretch==='function') return R.feedStretch(run,{id:run[0].id, live, esc, icon, clock:msgClock});
    return `<div class="tx-stretch-fallback">${run.map(renderFeedWorkLine).join('')}</div>`;
  }
  /* Compact agent-work line for the read-only feed only. Glyph and wording come
     from the work-record slot (PM56_RECORDS.feedLine); the detail is the hover
     card, not a native title, and the row is not a control. */
  function renderFeedWorkLine(m){
    const line=window.PM56_RECORDS&&typeof window.PM56_RECORDS.feedLine==='function'
      ? window.PM56_RECORDS.feedLine(m)
      : {glyph:'document', label:m.title||'Work note', detail:m.detail||''};
    const tip=esc(line.label)+(line.detail?'&#10;'+esc(line.detail):'');
    const aria=line.detail?line.label+'. '+line.detail:line.label;
    return `<div class="tx-work-line" data-hover-key="feed-work-${esc(m.id)}" data-hover-tip="${tip}" aria-label="${esc(aria)}"><span class="tx-work-glyph" aria-hidden="true">${icon(line.glyph,13)}</span><span class="tx-work-label">${esc(line.label)}</span><span class="tx-work-time">${esc(msgClock(m))}</span></div>`;
  }
  function renderMessage(m,t){
    if(readOnlyRender && m.type==='agent-work') return renderFeedWorkLine(m);
    /* Assistant-redesign wave: feature modules own whole transcript card families
       (Plan cards, collaborative run cards, BSD advice, attachment-bearing turns).
       They register `transcriptMessage` and return '' to decline, which falls
       through to the built-in chain below -- so an unregistered type still renders
       exactly as it did before any module loaded. This is the one engine hook the
       wave needs: without it every new card type would have to be bolted into this
       if-chain, which is precisely the app.js growth the module split exists to stop. */
    const ext = extRender('transcriptMessage', {m, t});
    if(ext) return ext;
    if(m.type==='text') return renderTextMessage(m);
    if(m.type==='working') return renderWorkingAnimation(m);
    if(m.type==='plan-card') return renderPlanCard(m);
    if(m.type==='artifact') return renderArtifactMessage(m);
    if(m.type==='live-agents') return renderLiveAgentsCard();
    return renderEventMessage(m);
  }

  /* Ordinal and wall-clock for a message, derived rather than stored so the
     fixtures need no change. The clock walks forward from a fixed start so a
     timeline reads sensibly and stays deterministic between renders. */
  function msgIndex(id){
    const t=activeThread(); if(!t) return 0;
    const i=t.messages.findIndex(x=>x.id===id);
    return i<0?0:i;
  }
  function msgClock(m){
    /* Prefer the fixture's authoritative wall clock -- every message ships sentAt --
       rendered in the VIEWER's locale. Takes 11 and 14 print content:attr(data-time),
       so if this kept inventing a clock those two takes would contradict the meta row
       on the same message. The invented walk survives only for a message with no
       timestamp at all. */
    const iso = m && (m.sentAt || m.time);
    if(iso){
      const d = new Date(iso);
      if(!isNaN(d.getTime())) return d.toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'});
    }
    const i=msgIndex(m.id);
    const mins=(11*60+42)+i*3;
    return String(Math.floor(mins/60)%24).padStart(2,'0')+':'+String(mins%60).padStart(2,'0');
  }

  function renderTextMessage(m){
    const expanded=!!state.messageExpanded[m.id], details=!!state.messageDetails[m.id];
    /* Chat WOW: a reply still being written is never clamped -- the clamp would
       snap shut mid-stream -- and a streamed reply that ended long ends open. */
    const isLong=!m.streaming && !m.streamedLong && (m.long || String(m.body).length>460);
    const expandTip=expanded?'Collapse the response':'Expand the full response';
    const copied=state.copyFlashId===m.id;
    const copyBtn=`<button class="text-button icon-only${copied?' is-copied':''}" data-action="copy-message" data-id="${esc(m.id)}"${hoverAttrs('msg-copy-'+m.id,copied?'Copied':'Copy this message without changing the thread')}>${icon(copied?'check':'copy',13)}<span>Copy</span></button>`;
    const editBtn=!readOnlyRender&&m.role==='user'&&m.eligibleForEdit?`<button class="text-button" data-action="edit-message" data-id="${esc(m.id)}"${hoverAttrs('msg-edit-'+m.id,'Edit this user message and create a new branch from here')}>${icon('edit',11)}<span>Edit & branch</span></button>`:'';
    const detailsBtn=`<button class="text-button icon-only" data-action="message-details" data-id="${esc(m.id)}"${hoverAttrs('msg-details-'+m.id,'Show model, provider, timing, context, cache, token, and cost details')}>${icon('info',13)}<span>More details</span></button>`;
    const overflowBtn=readOnlyRender?'':extRender('messageOverflow',{message:m});
    const overflowPanel=readOnlyRender?'':extRender('messageOverflowPanel',{message:m});
    const actions=`<div class="message-actions">${copyBtn}${editBtn}${detailsBtn}${overflowBtn}</div>`;
    const overflowOpen=window.PM56_MSG_OVERFLOW&&window.PM56_MSG_OVERFLOW.isOpen(m.id);
    const chromeCls=`message-chrome${m.role==='user'?' message-chrome-user':''}${overflowOpen?' is-overflow-open':''}`;
    const chrome=`<div class="${chromeCls}">${extRender('messageMeta',{message:m})}${actions}${overflowPanel}</div>`;
    /* Chat WOW: while streaming, the body is a JS-owned island (data-pm-keep) that
       turn-stream.js writes word by word; the surface and the island are keyed so
       an affordance inserted before the surface can never be patched onto them. */
    const bodyHtml=m.streaming
      ? `<div class="message-body tx-stream" data-pm-keep data-k="tx-island:${esc(m.id)}"></div>`
      : `<div class="message-body ${isLong&&!expanded?'long-fade':''}">${m.rich&&window.PM56_RICH?window.PM56_RICH.html(m.body):formatText(m.body)}</div>`;
    const terminalHtml=(!m.streaming&&(m.terminal==='stopped'||m.terminal==='error'))
      ? `<div class="tx-terminal tx-terminal-${esc(m.terminal)}" data-k="tx-term:${esc(m.id)}">${icon(m.terminal==='error'?'warning':'stop',11)}<span>${m.terminal==='error'?esc(m.terminalNote||'Stopped by an error'):'Stopped'}</span></div>` : '';
    /* a reply that follows its thinking block arrives as the reasoning folds: no waiting entrance of its own */
    const streamAttr=(m.streaming?` data-streaming="${esc(m.streamPhase||'pending')}"`:'')+(m.afterThought?' data-after-thought="1"':'');
    const afford=readOnlyRender?'':extRender('messageAffordance',{message:m});
    return `<article class="message message-${m.role}" data-message-id="${esc(m.id)}" data-speaker="${m.role==='user'?'You':'Assistant'}" data-index="${msgIndex(m.id)}" data-time="${esc(msgClock(m))}" style="--msg-index:${msgIndex(m.id)}"${streamAttr}>${afford}<div class="message-surface"${m.streaming?` data-k="tx-surface:${esc(m.id)}"`:''}>${m.role==='assistant'?`<div class="message-role">${icon('sparkles',12)} Assistant</div>`:''}${bodyHtml}${terminalHtml}${isLong?`<button class="text-button" data-action="toggle-message" data-id="${esc(m.id)}"${hoverAttrs('msg-expand-'+m.id,expandTip)}>${icon(expanded?'collapse':'expand',12)} ${expanded?'Collapse':'Expand response'}</button>`:''}${details?renderMessageDetails(m):''}</div>${chrome}</article>`;
  }

  function renderMessageDetails(m){
    /* Every field here used to come from selectedModel() and a row of literals, so all 16
       were byte-identical on every message in every thread EXCEPT Turn ID -- and the Model
       row actively misattributed the turn: a Qwen turn printed the Anthropic route. Telling
       a reviewer something false is worse than telling them nothing. Read the per-message
       runtime the fixture ships; fall back to the old behaviour only when it is absent. */
    const r=m.runtime;
    const clock=iso=>{const d=iso?new Date(iso):null;return d&&!isNaN(d.getTime())?d.toLocaleTimeString([],{hour:'2-digit',minute:'2-digit',second:'2-digit'}):null;};
    const num=v=>typeof v==='number'?v.toLocaleString():null;
    /* Fixed 4dp. transcript.js prints 'API billed' and 'Plan estimated' beside this row,
       and three adjacent money values at 2/3/4dp read as three different quantities. */
    const usd=v=>typeof v==='number'?'$'+v.toFixed(4):null;
    /* One source of truth for display labels: if D.labels defines a label for a value the
       panel MUST print the label, never the key. A raw enum on screen is a defect even when
       it happens to look like a word -- 'complete' reads fine and is still the wrong string. */
    const lbl=(map,v)=>{const m=(D.labels&&D.labels[map])||null;if(v==null)return null;
      return (m&&(m[v]||m[String(v).toLowerCase()]))||v;};
    const dash=m.role==='user'?'—':null;
    if(!r){
      /* No runtime means the route is NOT KNOWN. Borrowing selectedModel() here is what
         produced the original misattribution -- a turn claiming a route it never ran on.
         An honest blank beats a confident default. */
      const vals=[['Provider',m.role==='user'?'Local':'—'],['Account','—'],['Model','—'],['Effort','—'],['Persona','—'],['Mode',lbl('mode',state.mode)||'—'],['Started',clock(m.sentAt)||'—'],['Completed','—'],['Duration','—'],['Input tokens','—'],['Output tokens','—'],['Context used','—'],['Cache hit','—'],['Total estimated','—'],['Turn ID',m.id],['Terminal reason',lbl('terminal',m.role==='user'?'submitted':'complete')]];
      return `<div class="message-details">${vals.map(v=>`<div class="detail-kv"><label>${esc(v[0])}</label><strong>${esc(v[1])}</strong></div>`).join('')}</div>`;
    }
    const ctx=r.context||{}, tok=r.tokens||{}, cost=r.cost||{};
    const pct=(typeof ctx.used==='number'&&ctx.limit)?Math.round(ctx.used/ctx.limit*100)+'%':null;
    const dur=typeof r.workedSeconds==='number'?r.workedSeconds+'s':(typeof r.durationMs==='number'?(r.durationMs/1000).toFixed(1)+'s':null);
    const vals=[
      ['Provider', dash||r.provider||'—'],
      ['Account', dash||r.account||'—'],
      ['Model', dash||r.model||'—'],
      ['Effort', dash||lbl('effort',r.effort)||'—'],
      ['Persona', dash||r.persona||'—'],
      ['Mode', lbl('mode',r.mode)||'—'],
      ['Started', clock(r.startedAt||m.sentAt)||'—'],
      ['Completed', dash||clock(r.completedAt)||'—'],
      ['Duration', dash||dur||'—'],
      ['Input tokens', dash||num(tok.input)||'—'],
      ['Output tokens', dash||num(tok.output)||'—'],
      ['Context used', pct||'—'],
      ['Cache hit', dash||(typeof ctx.cacheHitPct==='number'?ctx.cacheHitPct+'%':null)||'—'],
      ['Total estimated', dash||usd(cost.totalUsd)||'—'],
      ['Turn ID', m.id],
      ['Terminal reason', lbl('terminal', r.terminal||(m.role==='user'?'submitted':'complete'))]
    ];
    return `<div class="message-details">${vals.map(v=>`<div class="detail-kv"><label>${esc(v[0])}</label><strong>${esc(v[1])}</strong></div>`).join('')}</div>`;
  }

  function renderPlanCard(m){
    const art=D.artifacts.find(a=>a.id===m.artifactId)||D.artifacts[0];
    return `<article class="system-card plan-card"><div class="system-card-head"><span class="event-icon">${icon('plan',14)}</span><div><span class="title">${m.deep?'Deep Plan':'Created Plan'}</span><span class="sub"> · Revision ${state.planRevision}</span></div><span class="spacer"></span><span class="meta-pill">${esc(state.planStatus)}</span><span class="meta-pill">${m.deep?'Exhaustive':'Thorough'}</span></div><div class="system-card-body"><h3>${esc(art.title)}</h3><p>${esc(art.summary)}</p><div class="plan-actions"><button class="soft-button" data-action="open-artifact" data-id="${esc(art.id)}">${icon('eye',13)} View Plan</button><button class="soft-button" data-action="revise-plan" data-id="${esc(art.id)}">${icon('edit',13)} Revise</button><button class="primary-button" data-action="build-plan" data-id="${esc(art.id)}">${icon('play',13)} Build</button></div></div></article>`;
  }

  function renderArtifactMessage(m){
    const art=D.artifacts.find(a=>a.id===m.artifactId); if(!art) return '';
    let preview='';
    if(art.kind==='mermaid') preview=`<div class="artifact-preview mermaid"><svg viewBox="0 0 500 120" width="100%" height="100%"><g font-family="var(--font-ui)" font-size="10" text-anchor="middle"><rect x="20" y="38" width="100" height="42" rx="10" fill="var(--accent)"/><text x="70" y="63" fill="white">Chat</text><rect x="200" y="38" width="110" height="42" rx="10" fill="var(--surface-3)" stroke="var(--border-strong)"/><text x="255" y="63" fill="var(--text)">Activity</text><rect x="390" y="38" width="90" height="42" rx="10" fill="var(--surface-3)" stroke="var(--border-strong)"/><text x="435" y="63" fill="var(--text)">Editor</text></g><path d="M120 59h80M310 59h80" stroke="var(--muted)" stroke-width="2"/></svg></div>`;
    else if(art.kind==='dashboard'||art.kind==='chart') preview=`<div class="artifact-preview"><div class="mini-graph">${[35,58,42,76,51,91,67,84].map((h,i)=>`<i style="height:${h}%;animation-delay:${i*45}ms"></i>`).join('')}</div></div>`;
    else if(art.kind==='image') preview=`<div class="artifact-preview"><div class="generated-scene"></div></div>`;
    else preview=`<div class="artifact-preview" style="display:grid;place-items:center;color:var(--fam-deliverable,var(--muted))">${icon(art.kind==='document'?'document':'chart',36)}</div>`;
    return `<article class="system-card" data-artifact-id="${esc(art.id)}"><div class="system-card-head"><span class="event-icon">${icon(art.kind==='image'?'image':art.kind==='mermaid'?'code':'artifact',14)}</span><div><span class="title">${esc(art.title)}</span><span class="sub"> · ${esc(art.kind)}</span></div><span class="spacer"></span><span class="meta-pill">${esc(lblOf('artifactStatus',art.status))}</span></div><div class="system-card-body">${preview}<div class="artifact-card"><div><strong>${esc(art.title)}</strong><p style="margin:3px 0 0;color:var(--muted);font-size:11px">${esc(art.summary)}</p></div><button class="soft-button" data-action="open-artifact" data-id="${esc(art.id)}">${icon('expand',13)} Open</button></div></div></article>`;
  }

  /* the thread's child agents as its Subagents domain lists them (PM_WORK, F3-2) */
  function renderLiveAgentsCard(){
    const agents=activityScope(state.selectedThread).subagents;
    return `<article class="system-card"><div class="system-card-head"><span class="event-icon">${icon('users',14)}</span><div><span class="title">Live subagents</span><span class="sub"> · visible while working</span></div><span class="spacer"></span><span class="chat-state"><i class="status-dot working"></i>${agents.filter(a=>a.status==='working').length} active</span></div><div class="system-card-body"><div class="live-agent-list">${agents.slice(0,5).map(renderLiveAgentRow).join('')}</div></div></article>`;
  }

  /* Item 14a: an agent is its puppet mark (module-shell pmxMark), never initials. The role comes from the agent's
     persona (its turns' runtime.persona), the Parent (this chat) is the Coordinator, the seat hue follows the agent's
     place in the roster, and its status maps onto the mark grammar. The slot (cls) carries the state too: a working
     puppet sways on its strings there (module-shell.css), on this card's own node, not on a pmx one. */
  const AGENT_MARK_STATE={working:'working',retrying:'working',fallback:'working',queued:'queued',waiting:'queued',blocked:'needs',complete:'done',failed:'failed'};
  function agentPuppet(cls,a,size,state){
    const S=window.PM56_SHELL; if(!S||typeof S.pmxMark!=='function') return '';
    const st=state||(a?AGENT_MARK_STATE[a.status]:'')||'idle';
    const turn=a&&(a.messages||[]).find(m=>m&&m.runtime&&m.runtime.persona);
    /* the seat follows the agent's place in the roster, found by id too: Orbit hands over a merged copy of the record */
    const seat=a?Math.max(0,(D.subagents||[]).findIndex(x=>x===a||(x&&a.id!=null&&x.id===a.id)))%8+1:1;
    return `<span class="${cls}" data-state="${esc(st)}">${S.pmxMark({role:a?(turn?turn.runtime.persona:a.name):'coordinator',seat,size,state:st})}</span>`;
  }
  function renderLiveAgentRow(a){
    return `<button class="live-agent-row" data-action="open-agent" data-id="${esc(a.id)}" data-hover-key="live-agent:${esc(a.id)}" data-hover-tip="Open the read-only live child thread">${agentPuppet('agent-mark',a,24)}<span><span class="agent-name">${esc(a.name)}</span><span class="agent-now">${esc(a.current)}</span><span class="agent-progress"><i style="width:${a.progress}%"></i></span></span><span class="agent-state ${a.status}">${esc(lblOf('subagentStatus',a.status))}</span></button>`;
  }

  const EVENT_STATUS={offline:'waiting-dep',waiting:'waiting-dep','tool-error':'failed',reconnected:'complete',blocked:'blocked'};
  function renderEventMessage(m){
    const record=extReplace('workRecord',{m},'');if(record)return record;
    const map={
      'question-receipt':['question','Questionnaire waiting','warning'],'bsd-evaluating':['kind-bsd','BSD evaluating',''],'bsd-advice':['kind-bsd','Back Seat Driver','warning'],'context-focus':['filter','Context Lens · Focus','positive'],'context-mute':['eye-off','Context Lens · Mute',''],'context-subcompact':['collapse','Context Lens · Subcompact',''],'offline':['warning','Offline queue','warning'],'reconnected':['refresh','Reconnected','positive'],'attachment':['attach','Attachment','positive'],'attachment-error':['warning','Attachment routing','warning'],'tool-error':['warning','Tool failure','danger'],'permission':['shield','Permission request','warning'],'goal-receipt':['goal','Goal state',''],'route-change':['changes','Route change',''],'crew':['kind-crew','Crew',''],'new-message':['chevron-down','New messages',''],'model-unavailable':['warning','Model availability','danger'],'agent-work':['page','Agent work',''],'blocked':['lock','Blocked','danger'],'waiting':['pause','Waiting','']
    };
    const d=map[m.type]||['info',m.title||m.type,''];
    /* Event icons are concept glyphs (lit steady, host ink). The status-like events show the status set's mark in its
       tone instead: queued offline or behind a dependency waits (hourglass), a tool failure failed, a reconnect
       complete, a blocked step blocked. Static: a record never loops. */
    const st=EVENT_STATUS[m.type];
    const glyph=st?statusMark(st,14):icon(d[0],14,'nx-r-concept');
    const actions=[];
    /* A read-only child feed keeps the card and drops every action: Recover, Resume
       and module buttons would mutate the parent thread. */
    if(!readOnlyRender){
      if(m.type==='question-receipt') actions.push(`<button class="soft-button" data-action="open-questionnaire">Resume</button>`);
      if(m.type==='bsd-advice') actions.push(`<button class="soft-button" data-action="open-bsd-details">${icon('eye',12)} Why?</button><button class="text-button" data-action="dismiss-event" data-id="${esc(m.id)}">Dismiss</button>`);
      if(m.type.startsWith('context-')) actions.push(`<button class="soft-button" data-action="context-details">${icon('info',12)} Details</button>`);
      if(m.type==='permission') actions.push(`<button class="soft-button" data-action="open-permission">Review</button>`);
      if(m.type==='tool-error') actions.push(`<button class="soft-button" data-action="trigger-work-recovery">Recover</button>`);
      /* The actions array is a fixed if-chain, so module-rendered system cards (restore
         points, rewound regions) could carry no buttons at all. Emits nothing unregistered. */
      const extActions=extRender('systemCardActions',{message:m}); if(extActions) actions.push(extActions);
    }
    return `<article class="event-card ${d[2]}" data-message-id="${esc(m.id||'')}"${m.dispatchId?` data-dispatch-id="${esc(m.dispatchId)}"`:''}${m.commandId?` data-command-id="${esc(m.commandId)}"`:''}${m.resultStatus?` data-result-status="${esc(m.resultStatus)}"`:''}><span class="event-icon">${glyph}</span><div class="event-copy">${m.title&&m.title!==d[1]?`<span class="event-kind">${esc(d[1])}</span>`:''}<strong>${esc(m.title||d[1])}</strong><p>${formatText(m.detail||'')}</p></div>${actions.length?`<div class="plan-actions">${actions.join('')}</div>`:''}</article>`;
  }
  function renderWorkingAnimation(m,ownedProjection){
    const rec=ownedProjection||workRecFor(m)||state.work;
    const v=state.variants[2];
    const ctx=makeWorkCtx(rec,m), step=ctx.step, pct=ctx.pct;
    const co=CHROME_OPTS[v]||{}, shut=rec.completed&&rec.openPhase==null;
    const cardId=ctx.cardId, recId=(m&&m.workId)||'primary';
    return `<article class="working-card ${rec.completed?'is-done ':''}working-variant-${v}" data-working-variant="${v}" data-step-kind="${esc(step.kind)}" data-card="${esc(recId)}" data-card-ui="${esc(cardId)}" data-k="workcard:${esc(cardId)}"><div class="working-head"><span class="work-phase-icon" data-k="wpi:${esc(step.id)}">${icon(step.icon,14,rec.running?'nx-r-status nx-t-working':'')}</span><div class="working-status-copy"><strong class="working-status-label">${rec.ownerProjection?esc(rec.statusLabel||(rec.completed?'Completed':'Working')):(rec.completed?'Completed':'Working')}</strong>${extEach('workingHeadCaption',{message:m,rec,ctx})||''}<span class="sub"> · ${formatElapsed(rec.elapsed)}</span></div><span class="spacer"></span><div class="working-controls">${rec.ownerProjection?extRender('workingOwnerControls',{message:m,rec,ctx}):renderWorkDemoControls(rec,cardId)}</div></div><div class="working-body" data-flip data-k="wv:${v}:${esc(cardId)}">${co.noChrome?'':renderPhaseChrome(ctx,co)}${(shut&&!co.keepBody)?'':renderWorkingVariant(v,step,pct,ctx)}${renderLiveAgentInline(step)}${rec.expanded?renderWorkHistory(rec):''}</div>${renderOpenWorkTerminal(cardId,rec)}</article>`;
  }

  /* Chat WOW M4: the lab controls (play/pause, step, complete, reset, history)
     live behind ONE button so the head carries only state, caption and time.
     They are concept-lab controls, not product ones -- Stop lives in the
     composer -- and the PMConcept7 port keeps them as concept-lab chrome
     (Jared, 2026-10-23: "Yes keep it"). Opening shows them in a drawer inside
     the head (a popover would be clipped by the card). */
  function renderWorkDemoControls(rec,cardId){
    const open=!!(state.workDemoOpen&&state.workDemoOpen[cardId]);
    const drawer=open?`<span class="work-demo-drawer" data-k="wdd:${esc(cardId)}">${rec.running?`<button class="icon-button" data-action="pause-working"${hoverAttrs('wd-pause-'+cardId,'Pause the demo run')}>${icon('pause',13)}</button>`:`<button class="icon-button" data-action="start-working"${hoverAttrs('wd-play-'+cardId,'Play or resume the demo run')}>${icon('play',13)}</button>`}<button class="icon-button" data-action="step-working"${hoverAttrs('wd-step-'+cardId,'Advance one subject')}>${icon('step',13)}</button><button class="icon-button" data-action="complete-working"${hoverAttrs('wd-done-'+cardId,'Complete the run')}>${icon('check',13)}</button><button class="icon-button" data-action="reset-working"${hoverAttrs('wd-reset-'+cardId,'Reset this run')}>${icon('reset',13)}</button><button class="icon-button ${rec.expanded?'active':''}" data-action="toggle-work-history"${hoverAttrs('wd-hist-'+cardId,(rec.expanded?'Hide':'Show')+' the organized work history')}>${icon(rec.expanded?'collapse':'expand',13)}</button></span>`:'';
    return `${drawer}<button class="icon-button work-demo-btn${open?' active':''}" data-action="work-demo-menu" data-card-ui="${esc(cardId)}" aria-expanded="${open?'true':'false'}"${hoverAttrs('wd-menu-'+cardId,open?'Hide the demo controls':'Demo controls (concept lab only)')}>${icon(open?'close':'sliders',13)}</button>`;
  }

  /* Everything a working-animation take needs, so takes can live outside
     this IIFE (see motion.js / variants-*.js) and still reach state, the
     fixtures and the shared render helpers. */
  /* Families are 8 options wide except Working Animation (data.js),
     Transcript (data.js), and Question & decision (nine takes). */
  /* Takes that already render child agents themselves must not also get
     the shared inline list appended underneath. */
  const AGENT_OWNING_TAKES=new Set([6]);
  function takeOwnsAgents(v){ return AGENT_OWNING_TAKES.has(v) || !!(window.PM56_WORKING&&window.PM56_WORKING[v]&&window.PM56_WORKING[v].ownsAgents); }
  const FAMILY_SIZES={2:()=>D.workingTakes.length, 5:()=>D.transcriptTakes.length, 6:()=>(window.PM56_QUESTIONS&&window.PM56_QUESTIONS.takes)||9};
  function familyMax(f){ const g=FAMILY_SIZES[f]; return (g?g():8) - 1; }
  function questionFilled(q){
    if(!q) return false;
    if(Array.isArray(q.attachments)&&q.attachments.length) return true;
    if(String(q.other||'').trim()) return true;
    if(Array.isArray(q.answer)) return q.answer.length>0;
    return String(q.answer||'').trim().length>0;
  }
  /* Shared working-chrome opts per take. Take 8 (Step Rail) implements the
     full reference mechanic privately — trail, rows, compaction and
     per-step reopen — so it gets neither the chrome nor the shut-body
     gate (keepBody). Takes 0/11/15 already print concrete per-step rows
     in their bodies, so the chrome skips its row block for them. Takes
     4/6 end on a meaningful final stage that should stay visible after
     compaction. */
  const CHROME_OPTS={0:{noRows:true},1:{noChrome:true,keepBody:true},4:{keepBody:true},6:{keepBody:true},8:{noChrome:true,keepBody:true},11:{noRows:true},15:{noRows:true}};
  /* ---- multi-card work records --------------------------------------
     state.work stays the PRIMARY record every historic consumer targets
     (demo triggers, PM56_DEMO, the status bar, transcript.js). A message
     that names a workId -- the Multi Orbit demo fixtures, /debug, /web --
     gets its own record in state.works. A record may carry a float `clock`
     in demo seconds; a record without one derives clock from step*2, so
     every writer that assigns `step` wholesale keeps working untouched.
     Records with a `runId` follow a scripted timeline from D.workRuns whose
     steps are SUBJECT INSTANCES (duplicates allowed); everything else
     synthesizes the classic 14-step timeline so all other takes keep their
     historic cadence. */
  function workRecFor(m){ return m&&m.workId?state.works[m.workId]:state.work; }
  function workClock(rec){ return rec.clock!=null?rec.clock:rec.step*2; }
  const RUN_CACHE={};
  function rowsFromPhase(s){ return (D.phaseRows[s.kind]&&D.phaseRows[s.kind][s.id])||(s.evidence||[]).slice(0,3).map(t=>({text:t})); }
  function workInstancesFor(rec){
    if(rec?.ownerProjection&&rec.steps)return rec.steps;
    const runId=rec&&rec.runId, key=runId||'__legacy';
    if(RUN_CACHE[key]) return RUN_CACHE[key];
    let list;
    if(runId&&D.workRuns&&D.workRuns[runId]){
      list=D.workRuns[runId].steps.map((s,i)=>{
        /* `ref` inherits a workSteps base; a ref-less instance (the mcp/skill
           subjects) defines id/kind/label/icon/verb/detail inline. */
        const base=s.ref?(D.workSteps.find(x=>x.id===s.ref)||D.workSteps[0]):{};
        const inst={...base,...s,id:(base.id||s.id||s.kind),uid:`${runId}:${i}`};
        inst.rows=(s.rows||rowsFromPhase(base)).map((r,k)=>({at:r.at!=null?r.at:k*0.55,...r}));
        inst.stat=s.stat||((D.phaseMeta[base.kind]||{}).count||'');
        return inst;
      });
    }else{
      list=D.workSteps.map((s,i)=>({...s,uid:s.id,startAt:i*2,dur:2,
        rows:rowsFromPhase(s).map((r,k)=>({at:k*0.55,...r})),
        stat:(D.phaseMeta[s.kind]||{}).count||''}));
    }
    RUN_CACHE[key]=list; return list;
  }
  function workLiveIndex(rec){
    const list=workInstancesFor(rec), c=workClock(rec);
    let i=0;
    for(let k=0;k<list.length;k++){ if(list[k].startAt<=c+1e-6) i=k; else break; }
    return i;
  }
  function workRunEnd(list){ let end=0; for(const s of list) end=Math.max(end,s.startAt+(s.dur!=null?s.dur:2)); const last=list[list.length-1]; return Math.max(end,last.startAt+(last.dur!=null?last.dur:2)); }
  function workLiveSet(rec){
    const list=workInstancesFor(rec), c=workClock(rec), out=new Set();
    if(rec.completed) return out;
    list.forEach((s,i)=>{ const end=s.startAt+(s.dur!=null?s.dur:2); if(s.startAt<=c+1e-6 && c<end-1e-6) out.add(i); });
    if(!out.size){ out.add(workLiveIndex(rec)); }
    return out;
  }
  function workStatusOf(rec,inst){
    const c=workClock(rec);
    if(inst.status==='waiting'&&rec.cleared&&rec.cleared[inst.uid]) return null;     /* the reader answered */
    if(inst.status&&c>=(inst.statusAt!=null?inst.startAt+inst.statusAt:inst.startAt+(inst.dur||0))-1e-6) return inst.status;   /* failed | waiting | cancelled */
    return null;
  }
  function workNarration(rec){
    const def=rec&&rec.runId&&D.workRuns&&D.workRuns[rec.runId];
    return (def&&def.narration)||[];
  }
  function makeWorkCtx(rec,m){
    rec=rec||state.work;
    const steps=workInstancesFor(rec);
    const index=clamp(workLiveIndex(rec),0,steps.length-1);
    const step=steps[index], total=steps.length;
    const pct=Math.round((index/Math.max(1,total-1))*100);
    return {
      state, D, step, pct, steps, index, total,
      running:rec.running, completed:rec.completed, elapsed:rec.elapsed,
      rec, cardId:(m&&m.id)||'work', clock:workClock(rec),
      rowVisible:(inst,r)=>rec.completed||workClock(rec)>=inst.startAt+((r&&r.at)||0),
      /* Chat WOW M4: several subjects can be live at once (parallel tool calls,
         a background command), and a subject can fail or wait for the reader.
         An instance is live while startAt <= clock < startAt+dur; when none is,
         the latest started one is (today's single-live behavior, so every
         existing fixture renders exactly as before). */
      liveSet:()=>workLiveSet(rec),
      statusOf:(inst)=>workStatusOf(rec,inst),
      narration:()=>workNarration(rec),
      icon, esc, formatElapsed, commandForStep, isShellRow, shellRowWrap, workRowWrap, workRowDest,
      workReceipt:(opts)=>renderWorkReceipt(rec,opts),
      M: window.PM56_MOTION
    };
  }

  /* Working-activity detail rows: streamed prose is never a button.
     Destinations come from explicit row fields first, then text/kind
     inference. Bash-kind alone is not a shell row — only `cmd` or a
     "Ran …" command line opens the inline Shell box. */
  function workDocId(kind, a, b){
    return kind+':'+encodeURIComponent(String(a||''))+(b?'|'+encodeURIComponent(String(b)):'');
  }
  function inferPathFromText(text){
    const m=String(text||'').match(/^(?:Read|Edited|Created|Wrote)\s+(\S+)/i);
    return m?m[1]:null;
  }
  function inferSearchQuery(text){
    const m=String(text||'').match(/^Searched\s+"([^"]+)"/i);
    return m?m[1]:null;
  }
  function inferMcpTool(text){
    const t=String(text||'');
    let m=t.match(/^Called\s+([A-Za-z0-9_.:-]+)/i);
    if(m) return m[1];
    m=t.match(/^MCP\s*·\s*([A-Za-z0-9_.:-]+)/i);
    return m?m[1]:null;
  }
  function inferAgentId(text){
    const t=String(text||'');
    const map=[['Query Analyzer','agent-query'],['Schema Reviewer','agent-schema'],['Benchmark Runner','agent-bench']];
    for(const [name,id] of map) if(t.includes(name)) return id;
    return null;
  }
  function workRowDest(step, row){
    if(!row || row.stream) return null;
    const text=String(row.text||'');
    const kind=(step&&step.kind)||'';
    if(row.cmd) return {kind:'shell'};
    if(row.path) return {kind:'file', path:row.path};
    if(row.artifactId) return {kind:'artifact', id:row.artifactId};
    if(row.agentId) return {kind:'agent', id:row.agentId};
    if(row.url) return {kind:'doc', id:workDocId('link', row.url, text)};
    if(row.query) return {kind:'doc', id:workDocId('search', row.query, row.tag||'')};
    if(row.tool) return {kind:'doc', id:workDocId('mcp', row.tool, text)};
    if(row.doc) return {kind:'doc', id:row.doc};
    if(/^Ran\s+/i.test(text)) return {kind:'shell'};
    const mcpTool=inferMcpTool(text);
    if(mcpTool || kind==='mcp') return {kind:'doc', id:workDocId('mcp', mcpTool||text, text)};
    const path=inferPathFromText(text);
    if(path) return {kind:'file', path};
    const q=inferSearchQuery(text);
    if(q) return {kind:'doc', id:workDocId('search', q, row.tag||'')};
    if(kind==='web-search') return {kind:'doc', id:workDocId('search', text, row.tag||'')};
    if(/^Rendered\s+/i.test(text) || kind==='artifact'){
      if(/mermaid|diagram|architecture|rollout/i.test(text)) return {kind:'artifact', id:'mermaid-runtime'};
      return {kind:'artifact', id:'dashboard-query'};
    }
    const agent=inferAgentId(text);
    if(agent) return {kind:'agent', id:agent};
    if(/console errors/i.test(text)) return null;
    if(kind==='browser' || /^(Opened|Captured)\b/i.test(text)){
      if(/dashboard|p50|p95|trace/i.test(text) || kind==='browser') return {kind:'artifact', id:'dashboard-query'};
    }
    if(/p95\s+\d+/i.test(text) && /→/.test(text)) return {kind:'artifact', id:'dashboard-query'};
    if(kind==='app' || /inspector/i.test(text) || /schema metadata/i.test(text)) return {kind:'doc', id:'app:inspector'};
    if(kind==='test' || /^Replayed\s+/i.test(text)) return {kind:'artifact', id:'test-evidence'};
    if(kind==='skill') return {kind:'artifact', id:'report-query'};
    if(/Attached the benchmark artifact/i.test(text)) return {kind:'artifact', id:'dashboard-query'};
    return null;
  }
  function isShellRow(step, row){
    const d=workRowDest(step, row);
    return !!(d && d.kind==='shell');
  }
  function workRowWrap(cardId, step, row, j, inner, key, extraClass, stagger){
    const dest=workRowDest(step, row);
    const shell=!!(dest && dest.kind==='shell');
    const t=state.workTerminal[cardId];
    const on=!!(shell && t && t.stepUid===step.uid && Number(t.rowIndex)===j);
    const click=!!dest;
    const cls=`${extraClass||'wa-row'} pm-materialize${click?' is-click':''}${shell?' is-shell':''}${on?' is-open':''}`;
    const st=stagger!=null?stagger:j;
    if(!dest) return `<span class="${cls}" data-k="${key}" style="--pm-stagger:${st}">${inner}</span>`;
    let attrs='';
    if(shell){
      attrs=`data-action="work-terminal-open" data-card-ui="${esc(cardId)}" data-step="${esc(step.uid)}" data-row="${j}" aria-expanded="${on?'true':'false'}"`;
    }else if(dest.kind==='file'){
      attrs=`data-action="open-change" data-path="${esc(dest.path)}"`;
    }else if(dest.kind==='artifact'){
      attrs=`data-action="open-artifact" data-id="${esc(dest.id)}" data-artifact-id="${esc(dest.id)}"`;
    }else if(dest.kind==='agent'){
      attrs=`data-action="open-agent" data-id="${esc(dest.id)}"`;
    }else{
      attrs=`data-action="open-work-doc" data-id="${esc(dest.id)}"`;
    }
    return `<button type="button" class="${cls}" data-k="${key}" ${attrs} style="--pm-stagger:${st}">${inner}</button>`;
  }
  function shellRowWrap(cardId, step, row, j, inner, key, extraClass, stagger){
    return workRowWrap(cardId, step, row, j, inner, key, extraClass, stagger);
  }
  function inferShellCmd(step, row){
    if(row && row.cmd) return row.cmd;
    const t=String((row&&row.text)||'');
    if(/^Ran\s+/i.test(t)) return t.replace(/^Ran\s+/i,'');
    return commandForStep(step);
  }
  function formatTermDuration(ms){
    const s=Math.max(1, Math.round((ms||0)/1000));
    const m=Math.floor(s/60), sec=s%60;
    return m?`${m}m ${String(sec).padStart(2,'0')}s`:`${s}s`;
  }
  function renderWorkTerminal(cardId, step, row){
    const slotted=HOSTED?extReplace('workTerminal',{cardId,step,row,cmd:inferShellCmd(step,row)},''):'';
    if(slotted) return slotted;
    const cmd=inferShellCmd(step, row);
    const raw=row.output!=null?row.output:(row.tag||row.text||'');
    const lines=Array.isArray(raw)?raw:[raw];
    const exit=row.exitCode!=null?row.exitCode:0;
    const ms=row.durationMs!=null?row.durationMs:(step&&step.dur?step.dur*1000:45000);
    const out=lines.filter(Boolean).map(line=>`<div class="work-terminal-out">${esc(String(line))}</div>`).join('');
    return `<div class="work-terminal" data-k="wterm:${esc(cardId)}">`+
      `<div class="work-terminal-head">${icon('terminal',14)}<span class="work-terminal-ran">Ran command in ${esc(formatTermDuration(ms))}</span></div>`+
      `<div class="work-terminal-box">`+
      `<button type="button" class="icon-button work-terminal-close" data-action="work-terminal-close" data-card-ui="${esc(cardId)}" aria-label="Close the shell output">${icon('close',12)}</button>`+
      `<span class="work-terminal-label">Shell</span>`+
      `<div class="work-terminal-cmd"><span class="work-terminal-prompt">$</span> ${esc(cmd)}</div>`+
      out+
      `<div class="work-terminal-exit">Exit code ${esc(String(exit))}</div>`+
      `</div></div>`;
  }
  function renderOpenWorkTerminal(cardId, rec){
    const t=state.workTerminal[cardId];
    if(!t) return '';
    const steps=workInstancesFor(rec);
    const st=steps.find(s=>s.uid===t.stepUid);
    const row=st&&(st.rows||[])[t.rowIndex];
    if(!st||!row) return '';
    return renderWorkTerminal(cardId, st, row);
  }

  /* The reference-video chrome shared by every take: an icon trail of
     phases, a bold verb + grey count, concrete readable rows for what is
     actually happening right now; on completion it compacts to the trail
     plus an "N steps" roll and the work receipt, and clicking any disc
     re-expands that phase's rows. data-k discipline follows variants-a.js:
     constant keys survive the tick, step/phase-keyed nodes remount and
     replay their entrance animation. */
  function renderPhaseChrome(ctx,opts){
    const {D,step,index,running,completed,M,esc,icon}=ctx;
    const open=ctx.rec.openPhase;
    const shut=completed&&open==null;
    const phases=[];
    for(const s of ctx.steps){
      const p=D.phaseGroups[s.kind]||s.kind;
      const g=phases[phases.length-1];
      if(g&&g.phase===p){g.steps.push(s);}else{phases.push({phase:p,first:s,steps:[s]});}
    }
    const cur=phases.find(g=>g.steps.some(s=>s.id===step.id))||phases[phases.length-1];
    const activeIdx=completed?phases.length-1:phases.indexOf(cur);
    const trail=phases.map((g,i)=>{
      const meta=D.phaseMeta[g.first.kind]||{};
      const cls='pm-rail-item wa-disc '+(completed||i<activeIdx?'done':i===activeIdx?'current enter':'')+(open===g.phase?' open':'');
      const act=completed?` data-action="toggle-work-phase" data-value="${g.phase}"`:'';
      /* neon icons (orbit.css PART 3): the current disc's glyph gets its moving parts (size 14) only while the run runs,
         so it acts; every other disc is drawn still (11, under the registry's 12 px gate) */
      return `<button type="button" class="${cls}" data-k="wa:${i}:${g.phase}"${act} title="${esc(meta.past||meta.verb||g.phase)} ${esc(meta.count||'')}" aria-label="${esc(meta.past||meta.verb||g.phase)}">${icon(g.first.icon,(running&&!completed&&i===activeIdx)?14:11)}</button>`;
    }).join('');
    /* `off` continues the entrance cascade across the steps of one opened
       phase, so rows always land top-to-bottom in document order. */
    const rowsFor=(s,off=0)=>{
      const rows=(s.rows&&s.rows.length)?s.rows:rowsFromPhase(s);
      let w=off;
      return rows.map((r,j)=>{
        const body=r.stream?`<span class="wa-prose pm-stream">${M.words(r.text,w)}</span>`:`<span class="wa-rowtext">${esc(r.text)}</span>`;
        if(r.stream)w+=M.wordCount(r.text);
        const metaBit=r.add!=null?`<span class="wa-meta"><b class="wa-add">+${r.add}</b>${r.del!=null?` <b class="wa-del">−${r.del}</b>`:''}</span>`:r.url?`<span class="wa-meta"><b class="wa-tag">${esc(r.url)}</b></span>`:r.tag?`<span class="wa-meta"><b class="wa-tag">${esc(r.tag)}</b></span>`:'';
        return workRowWrap(ctx.cardId,s,r,j,body+metaBit,`war:${s.id}:${j}`,'wa-row',off+j);
      }).join('');
    };
    let label;
    if(shut){
      label=`<b class="wa-verb" data-k="wv2:sum">${M.roll(index+1)} steps</b>`;
    }else if(open){
      const g=phases.find(x=>x.phase===open)||cur, m=D.phaseMeta[g.first.kind]||{};
      label=`<b class="wa-verb" data-k="wv2:${open}">${esc(m.past)}</b><i class="wa-count" data-k="wc2:${open}">${esc(m.count)}</i>`;
    }else{
      const meta=D.phaseMeta[cur.first.kind]||{};
      label=`<b class="wa-verb ${running?'pm-shimmer':'pm-shimmer pm-settled'}" data-k="wv2:${cur.phase}">${esc(meta.verb)}</b><i class="wa-count" data-k="wc2:${cur.phase}">${esc(meta.count)}</i>`;
    }
    const chev=completed?`<button type="button" class="wa-chev ${open?'open':''}" data-k="wchev" data-action="toggle-work-phase" data-value="${open||(D.phaseGroups[step.kind]||step.kind)}" title="${open?'Collapse phase details':'Show phase details'}">${icon('down',12)}</button>`:'';
    let under='';
    if(shut){ under=`<div class="wa-under wa-shut" data-k="wau">${ctx.workReceipt()}</div>`; }
    else if(!opts.noRows){
      const g=open?phases.find(x=>x.phase===open):null;
      let off=0;const rows=(g?g.steps:[step]).map(st=>{const h=rowsFor(st,off);off+=((st.rows&&st.rows.length)?st.rows:rowsFromPhase(st)).length;return h;}).join('');
      under=`<div class="wa-under pm-rows pm-materialize" data-k="wau:${open||cur.phase}">${rows}</div>`;
    }
    return `<div class="wa-chrome" data-k="wac"><div class="wa-head" data-k="wah"><span class="pm-rail wa-track" data-k="wat">${trail}</span><span class="wa-label" data-k="wal">${label}</span><span class="wa-spacer"></span>${chev}</div>${under}</div>`;
  }
  function renderWorkingVariant(v,step,pct,ctx){
    /* A module may replace a whole take without touching this file or
       PM56_WORKING: slot 'workingTake:1' is the Orbit override Wave 4 uses. */
    ctx=ctx||makeWorkCtx();
    const slotted = extEach(`workingTake:${v}`, {v,step,pct,ctx});
    if(slotted) return slotted;
    const take = window.PM56_WORKING && window.PM56_WORKING[v];
    if(typeof take==='function') return take(ctx);
    if(v===0) return `<div class="reference-stage" data-k="stage"><span class="work-phase-icon" data-k="wicon:${step.id}">${icon(step.icon,14)}</span><div><div class="morph-slot" data-k="morph:${step.id}"><div class="work-verb${ctx.running?' pm-shimmer':''}">${esc(step.verb)}</div><div class="work-detail">${esc(step.detail)}</div></div><div class="work-progress" data-k="prog"><i style="width:${pct}%"></i></div><div class="work-evidence" data-k="ev">${step.evidence.slice(0,3).map((x,i)=>`<div class="evidence-line pm-materialize" style="--pm-stagger:${i}" data-k="ev:${step.id}:${i}">${icon('check',10)}<span>${esc(x)}</span></div>`).join('')}</div><div class="phase-list" data-k="dots">${ctx.steps.map((s,i)=>`<i class="phase-dot ${i<ctx.index?'done':i===ctx.index?'current':''}" data-k="dot:${i}" title="${esc(s.label)}"></i>`).join('')}</div></div></div>${ctx.completed?ctx.workReceipt():''}`;
    if(v===1){
      /* Every step gets a station, not just steps 1-8: the old slice(1,9)
         left steps 0 and 9-13 with no node at all, so the ring sat frozen
         through the whole last third of a run. The ring itself counter-
         rotates so the active station always arrives at the top -- that
         travel is the animation. */
      const nodes=ctx.steps, seg=360/nodes.length;
      return `<div class="orbit-stage" data-k="orbit" style="--seg:${seg}deg;--orbit-rot:${-ctx.index*seg}deg"><i class="orbit-track"></i><div class="orbit-ring" data-k="ring">${nodes.map((sx,i)=>`<span class="orbit-node ${i<ctx.index?'done':i===ctx.index?'current':''}" data-k="node:${sx.id}" data-action="inspect-work-step" data-value="${i}" role="button" tabindex="0" style="--angle:${i*seg}deg;pointer-events:auto;cursor:pointer" title="${esc(sx.label)}">${icon(sx.icon,13)}</span>`).join('')}</div><div class="orbit-core" data-k="core"><div><span class="orbit-core-icon" data-k="coreicon:${step.id}">${icon(step.icon,22)}</span><strong data-k="corelabel:${step.id}">${esc(step.label)}</strong><div class="work-detail">${pct}%</div></div></div></div><div class="orbit-caption work-detail" data-k="cap:${step.id}">${esc(step.detail)}</div>${ctx.completed?ctx.workReceipt():''}`;
    }
    if(v===2){
      /* A real deck. Cards share one origin and differ only by depth, so
         the front card occludes the ones behind it -- which is what stops
         the text collisions the old absolute-offset layout produced (six
         overlapping siblings, three titles printed on top of each other).
         Keying by step id means the card that was current *transitions*
         back to depth 1 as the run advances, instead of being rebuilt. */
      const win=[ctx.index-2,ctx.index-1,ctx.index,ctx.index+1].filter(i=>i>=0&&i<ctx.total);
      return `<div class="step-stack" data-k="deck">${win.map(idx=>{const sx=ctx.steps[idx],rel=idx-ctx.index;
        return `<div class="stack-card ${rel===0?'current':rel<0?'done':'next'}" data-k="card:${sx.id}" style="--depth:${Math.abs(rel)};--dir:${rel<0?-1:1}"><div class="stack-label">${idx+1} / ${ctx.total} · ${esc(sx.label)}</div><div class="stack-body"><span class="work-phase-icon">${icon(sx.icon,13)}</span><div><div class="work-verb${rel===0&&ctx.running?' pm-shimmer':''}">${esc(sx.verb)}</div><div class="work-detail">${esc(sx.detail)}</div></div></div></div>`;}).join('')}</div>${ctx.completed?ctx.workReceipt():''}`;
    }
    if(v===3){
      /* All 14 tools, and the track slides so the active one stays centred
         -- the old slice(1,12) meant steps 0, 12 and 13 highlighted nothing.
         The command line types itself with a steps() reveal sized to the
         string, and keeps a block caret while the run is live. */
      const items=ctx.steps, cmd=commandForStep(step);
      return `<div class="tool-ribbon" data-k="ribbon"><i class="ribbon-spot"></i><div class="ribbon-track" data-k="track" style="--active:${ctx.index}">${items.map((sx,i)=>`<span class="ribbon-item ${i<ctx.index?'done':i===ctx.index?'current':''}" data-k="tool:${sx.id}" title="${esc(sx.label)}">${icon(sx.icon,12)}<span>${esc(sx.label)}</span></span>`).join('')}</div></div><div class="ribbon-focus" data-k="focus"><div class="ribbon-command${ctx.running?' typing':''}" data-k="cmd:${step.id}" style="--ch:${cmd.length}">${esc(cmd)}</div><div class="ribbon-output" data-k="out">${step.evidence.slice(0,3).map((x,i)=>`<span class="ribbon-line pm-materialize" style="--pm-stagger:${i}" data-k="ol:${step.id}:${i}">${esc(x)}</span>`).join('')}</div><div class="work-progress" data-k="prog"><i style="width:${pct}%"></i></div></div>${ctx.completed?ctx.workReceipt():''}`;
    }
    if(v===4){
      /* The receipt prints itself: every metric rolls to its new value
         rather than snapping, and the build bar is a real element whose
         width transitions -- the old ::after animated a gradient, which
         does not interpolate, so it jumped. */
      const tools=Math.min(14,Math.max(0,ctx.index)); const files=Math.min(3,Math.floor(ctx.index/3)); const agents=ctx.index>=7?Math.min(2,ctx.index-6):0; const tests=ctx.index>=10?(ctx.index-9)*7:0;
      const cells=[['Elapsed',formatElapsed(ctx.elapsed)],['Tools',tools],['Files',files],['Agents',agents],['Tests',Math.min(42,tests)],['Evidence',Math.min(18,ctx.index+1)],['p95',`${Math.max(71,482-ctx.index*32)} ms`],['State',ctx.completed?'Ready':step.label]];
      return `<div class="receipt-stage" data-k="receipt">${cells.map(([k,val],i)=>`<div class="receipt-metric ${k==='State'?'rc-state':''} pm-materialize" style="--pm-stagger:${i}" data-k="metric:${k}"><label>${esc(k)}</label><strong>${M.roll(val)}</strong></div>`).join('')}<div class="receipt-building" data-k="building"><span class="work-phase-icon" data-k="ricon:${step.id}">${icon(step.icon,13)}</span><div class="receipt-copy"><div class="work-verb${ctx.running?' pm-shimmer':''}">${esc(step.verb)}</div><div class="work-detail">The completion receipt is assembling as evidence arrives.</div></div><span class="receipt-bar" data-k="rbar"><i style="width:${pct}%"></i></span></div></div>`;
    }
    if(v===5){
      /* The panels hand off: what was the current operation becomes Next,
         so each panel is keyed by the step it describes and slides through
         the bench rather than being rebuilt in place. */
      const next=ctx.steps[Math.min(ctx.total-1,ctx.index+1)];
      const panels=[
        ['Current operation', step.verb, step.detail, 'active', `cur:${step.id}`],
        ['Next', next.label, next.verb, '', `next:${next.id}`],
        ['Evidence', step.evidence[0], step.evidence[1]||'Collecting supporting evidence', '', `ev:${step.id}`],
        ['Resources', ctx.index>=8?'3 files changed':'Reading safely', ctx.index>=7?'2 agents participating':'No mutations yet', '', `res:${ctx.index>=8?'a':'b'}`]
      ];
      return `<div class="workbench" data-k="bench">${panels.map(([lab,head,sub,cls,k],i)=>`<div class="bench-panel ${cls}" data-k="bench:${i}">${cls?'<i class="bench-scan"></i>':''}<label>${esc(lab)}</label><span class="bench-slot pm-materialize" style="--pm-stagger:${i}" data-k="${k}"><strong class="${cls&&ctx.running?'pm-shimmer':''}">${esc(head)}</strong><p>${esc(sub)}</p></span></div>`).join('')}</div><div class="work-progress" data-k="prog"><i style="width:${pct}%"></i></div>${ctx.completed?ctx.workReceipt():''}`;
    }
    if(v===6){
      /* Lanes promote and demote with a spring, and a blocked lane shakes
         once when it becomes blocked -- keyed on the status so the shake
         fires on the transition, not on every render. */
      const parentStatus=ctx.completed?'done':'';
      return `<div class="agent-stage" data-k="stage"><div class="agent-lane parent ${parentStatus}" data-k="lane:parent">${agentPuppet('lane-mark',null,22,ctx.completed?'done':ctx.running?'working':'idle')}<span class="lane-copy"><strong class="${ctx.running?'pm-shimmer':''}">Parent · ${esc(step.label)}</strong><span data-k="pverb:${step.id}">${esc(step.verb)}</span></span>${ctx.running?`<span class="lane-wave"><i></i><i></i><i></i></span>`:icon(ctx.completed?'check':'pause',13)}${ctx.running?'<i class="lane-pulse"></i>':''}</div>${(()=>{const pool=D.subagents.slice(0,4);const able=pool.filter(x=>x.status!=='blocked');const baton=able.length?able[ctx.index%able.length].id:null;const lead=pool.filter(x=>x.id===baton);return lead.concat(pool.filter(x=>x.id!==baton));})().map((a,i)=>{const able=D.subagents.slice(0,4).filter(x=>x.status!=='blocked');const baton=able.length?able[ctx.index%able.length].id:null;const live=a.status!=='blocked'&&a.id===baton&&!ctx.completed;const st=a.status==='blocked'?'blocked':ctx.completed?'done':'';const line=live?(step.evidence[i%step.evidence.length]||a.current):a.current;const lanePct=live?Math.max(6,Math.min(100,pct+(i%2?-9:7))):(ctx.completed?100:0);return `<button class="agent-lane ${st} ${live?'live':''}" data-flip-move style="--lane-pct:${lanePct}%" data-k="lane:${esc(a.id)}" data-action="open-agent" data-id="${esc(a.id)}">${agentPuppet('lane-mark',a,22,a.status==='blocked'?'needs':ctx.completed?'done':live?'working':'queued')}<span class="lane-copy"><strong>${esc(a.name)}</strong><span class="pm-materialize ${live&&ctx.running?'pm-shimmer':''}" data-k="ln:${esc(a.id)}:${esc(line)}">${esc(line)}</span></span>${live&&ctx.running?`<span class="lane-wave"><i></i><i></i><i></i></span>`:(()=>{const lbl=a.status==='blocked'?'blocked':ctx.completed?'done':live?'working':'queued';return `<span class="agent-state ${lbl}">${esc(lbl)}</span>`;})()}<i class="lane-track"><b></b></i>${ctx.running&&!ctx.completed?'<i class="lane-pulse"></i>':''}</button>`;}).join('')}</div>${ctx.completed?ctx.workReceipt():''}`;
    }
    /* The calmest take: nothing arrives, it simply becomes. The glyph
       breathes, the palette drifts with --pm-step as phases change, and a
       single travelling marker slides along the dot track. */
    return `<div class="calm-stage" data-k="calm"><div><span class="calm-glyph" data-k="glyph:${step.id}">${icon(step.icon,20)}</span><div class="calm-verb${ctx.running?' pm-shimmer':''}" data-k="cverb:${step.id}">${esc(step.verb)}</div><div class="calm-detail pm-stream" data-k="cdet:${step.id}">${M.words(step.detail)}</div><div class="calm-dots" data-k="cdots" style="--travel:${ctx.index}"><i class="calm-marker"></i>${ctx.steps.map((s,i)=>`<i class="${i<ctx.index?'done':''}" data-k="cdot:${i}"></i>`).join('')}</div></div></div>${ctx.completed?ctx.workReceipt():''}`;
  }

  function renderLiveAgentInline(step){
    if(step.kind!=='agents'||takeOwnsAgents(state.variants[2])) return '';
    return `<div style="margin-top:10px;padding-top:9px;border-top:1px solid var(--border)"><div class="section-head" style="padding:0 0 5px"><span>Live child agents</span><span class="count">2</span></div><div class="live-agent-list">${D.subagents.slice(0,2).map(renderLiveAgentRow).join('')}</div></div>`;
  }
  function renderWorkReceipt(rec,opts){
    rec=rec||state.work; opts=opts||{};
    const run=rec.runId&&D.workRuns&&D.workRuns[rec.runId];
    const chips=[];
    /* The elapsed chip is redundant wherever the card head already prints the
       time -- the compact strips and the rails summary pass {elapsed:false}. */
    if(opts.elapsed!==false) chips.push(`Worked for ${formatElapsed(rec.elapsed)}`);
    if(run&&run.receipt) chips.push(...run.receipt);
    else chips.push('14 tools',`${(D.changes||[]).length} files`,`${(D.subagents||[]).length} agents`,'42 tests',`${(D.artifacts||[]).length} artifacts`);
    return `<div class="work-receipt">${chips.map(c=>`<span class="receipt-chip">${esc(c)}</span>`).join('')}</div>`;
  }
  function renderWorkHistory(rec){
    rec=rec||state.work;
    const list=workInstancesFor(rec);
    const n=clamp(rec.step,0,list.length-1);
    /* The live stage can regroup or replace its preview above an open history.
       Its body's height FLIP holds the outer edge, not the history's position
       inside it. Retain this block and let the existing move FLIP absorb that
       internal displacement with the same motion used for reordered lanes. */
    return `<div class="work-history" data-k="work-history" data-flip-move><div class="section-head" style="padding:0 2px 3px"><span>Organized work stream and evidence</span><span class="count">${n+1}</span></div>${list.slice(0,n+1).map((s,i)=>`<button class="history-step ${i===n?'current':'done'}" data-action="inspect-work-step" data-value="${i}"><span class="work-phase-icon" style="width:20px;height:20px;border-radius:6px">${icon(i<n?'check':s.icon,10)}</span><span><strong style="display:block;font-size:10px">${esc(s.label)} · ${esc(s.verb)}</strong><span style="font-size:10px;color:var(--muted)">${esc((s.rows||[]).map(r=>r.text).slice(0,3).join(' · ')||(s.evidence||[]).join(' · '))}</span></span><span class="time">${i===n?'now':`${Math.max(1,(n-i)*8)}s ago`}</span></button>`).join('')}</div>`;
  }
  function commandForStep(step){
    const map={prepare:'pm resolve --thread query-performance',thought:'reasoning: compare index selectivity and write pressure',files:'read src/analytics/{queries,schema}.rs', 'web-search':'web search "PostgreSQL multicolumn index leading column"','web-fetch':'fetch docs/postgresql/indexes-multicolumn','browser':'browser control dashboard/query-performance','bash':'cargo bench analytics_query -- --profile','agents':'spawn query-analyzer schema-reviewer','edit':'apply migration 0043 + batch query patch','app':'control database-inspector --refresh-schema','test':'browser test query-dashboard --widths all','validate':'cargo test && cargo clippy && pm audit','artifact':'render benchmark-dashboard + mermaid','complete':'complete: evidence package ready'};
    return map[step.kind]||step.verb;
  }
  function formatElapsed(s){ const m=Math.floor(s/60),sec=String(s%60).padStart(2,'0');return `${m}m ${sec}s`; }

  /* ---------------------------------------------------------------------
     activityDefs() is DERIVED, not authored, and it is PER THREAD.
     Counts come from the selected thread's owned collections plus artifacts
     the transcript actually invoked. A domain with nothing on this thread is
     omitted from the returned object, so the bar, filter, and panel cannot
     show Query Performance's Goal 3/6 on a conversation that never ran a goal.
     Field shapes are in FIXTURE_SCHEMA.md.

     `state` stays in the vocabulary styles.css already understands
     (live | changed | anything-else-is-idle). `tone` is the richer shared
     signal (blocked | attention | working | changed | done | idle) consumed by
     the Activity Bar and Activity Detail renderers.
     --------------------------------------------------------------------- */
  const DONE_STATES=['done','completed'];
  const ACTIVE_STATES=['doing','in_progress','running','next','pending','verifying','replanned'];
  const RUNNING_STATES=['doing','in_progress','running','working','verifying'];
  /* Assistant-redesign wave: BrainStorm, Review and Chat Room join the bar. They sit next to
     Crew because they are the other three collaborative kinds, and BEFORE changes/artifacts so
     the compaction tiers drop file-level domains first under width pressure. Subagents stays a
     separate domain -- a Crew member is not a subagent. */
  const ACTIVITY_ORDER=['goal','todo','subagents','processes','crew','brainstorm','review','chat_room','changes','artifacts'];
  const COLLAB_DOMAINS={crew:'Crew',brainstorm:'BrainStorm',review:'Review',chat_room:'Chat Room'};
  const COLLAB_ATTENTION={attention:1,limit:1,failed:1,blocked:1}, COLLAB_TONE_RANK=['attention','working','done','idle'];
  /* collaboration.js owns the runs; app.js only projects whatever is there, so the bar is
     correct with the module absent (no runs -> no domains) and correct with it loaded. */
  function collabRuns(tid){
    const rt=window.PM56_RUNTIME&&window.PM56_RUNTIME.collab;
    const runs=(rt&&Array.isArray(rt.runs))?rt.runs:[];
    return runs.filter(r=>r&&r.threadId===tid);
  }
  const plural=(n,one,many)=>`${n} ${n===1?one:many}`;
  /* Used only when a thread HAS an attached goal but D.goal fields are thin.
     It does not create Goal presence on threads that do not own one. */
  /* Goal V2 fallback: objective, lifecycle, revision. No phase counters -- a Goal has no numerator. */
  const GOAL_FALLBACK={title:'Optimize analytics query performance',status:'active',revision:1,blocker:''};
  /* Goal V2: one objective plus a four-value lifecycle. There is no phase count
     to project, so the bar shows the revision instead of a done/total pair --
     a Goal has no numerator. Legacy phase fields are read only to migrate an
     older fixture's text, never to render structure. */
  function goalSummary(){
    const g=window.PM56_GOAL?.get?.()||null;
    if(!g) return {...GOAL_FALLBACK, derived:false};
    return {
      title:g.objective||g.title||GOAL_FALLBACK.title,
      status:g.status||'active',
      revision:g.revision||1,
      blocker:g.blockedReason||'',
      derived:true
    };
  }
  function mostRecentArtifact(list){
    list=list||D.artifacts||[];
    if(!list.length) return null;
    const dated=list.filter(a=>a.updatedAt);
    if(!dated.length) return list[0];
    return dated.slice().sort((a,b)=>String(b.updatedAt).localeCompare(String(a.updatedAt)))[0];
  }
  function threadById(tid){
    return (state.threads||[]).find(t=>t.id===tid) || (D.threads||[]).find(t=>t.id===tid) || null;
  }
  /* Subagents (D7, DR-078; final check F3-2): a thread's child agents are a filter of the one work projection, the list
     the status bar, the rail and Home's Agents board read, so no surface disagrees with another in any scenario. Each
     keeps the chat's own record of the same id (its transcript, route and counts) and takes its state, words and time
     from PM_WORK; a record's finer status for the same state stays (Fallback route is working, on another route). The
     standalone chat, with no projection, reads its fixture. */
  const AGENT_STATUS={working:'working',reviewing:'working',blocked:'blocked',waiting:'waiting','waiting-dep':'waiting',recovering:'retrying',pending:'queued',paused:'queued',idle:'queued',off:'queued',complete:'complete',failed:'failed',warning:'failed',skipped:'failed'};
  const AGENT_STATE={working:'working',fallback:'working',blocked:'blocked',waiting:'waiting-dep',retrying:'recovering',queued:'pending',complete:'complete',failed:'failed'};
  function workAgent(it,rec){
    const W=window.PM_WORK, same=!!rec&&AGENT_STATE[rec.status]===it.state;
    const status=same?rec.status:(AGENT_STATUS[it.state]||'queued');
    const base=rec||{group:null,route:null,counts:null,messages:[],progress:null};
    return Object.assign({},base,{
      id:it.id, name:it.title, model:it.model||base.model||'', status, parentThreadId:it.thread,
      current:same&&base.current?base.current:(it.detail||base.current||''),
      blocker:W.needsYou(it)?(it.ask||''):same?(base.blocker||''):status==='blocked'?(it.detail||''):'',
      progress:status==='complete'?100:status==='queued'?0:(base.progress==null?null:base.progress),
      elapsed:W.time(it), work:it
    });
  }
  function workSubagents(tid){
    const W=window.PM_WORK, all=D.subagents||[];
    if(!W||typeof W.items!=='function') return all.filter(a=>a.parentThreadId===tid);
    const recs=new Map(all.map(a=>[a.id,a]));
    return W.sort(W.items({thread:tid,kind:'agent'}).filter(it=>it.role!=='main')).map(it=>workAgent(it,recs.get(it.id)||null));
  }
  /* one child agent by id, the same merge (its transcript tab keeps the projection's state) */
  function subagentRecord(id){
    const rec=(D.subagents||[]).find(a=>a.id===id)||null, W=window.PM_WORK, it=W&&typeof W.item==='function'?W.item(id):null;
    return it&&it.kind==='agent'?workAgent(it,rec):rec;
  }
  /* Owned collections for `tid`, plus artifacts the transcript invoked
     (`artifact` / `plan-card`). Goal stays when attached (D.goal.thread or
     thread.goalId), when the thread has a goal-receipt / durable goal artifact,
     or when Goal Mode is On with a per-thread stamp (stub, count —). Off
     drops only that stamp; it does not wipe other threads or erase receipts.
     Crew stays when the thread has a `crew` event, or when Crew Mode is On
     on the selected thread (stub). A `crew` event is not Subagents. */
  function activityScope(tid){
    tid=tid||state.selectedThread;
    const thread=threadById(tid);
    const msgs=(thread&&thread.messages)||[];
    const g=window.PM56_GOAL?.get?.(tid)||null;
    const hasAttachedGoal=!!g;
    const hasGoalHistory=hasAttachedGoal;
    const hasGoal=hasAttachedGoal;
    /* Assistant-redesign wave: To-Dos have ONE owner, todos.js (ToDo_Runtime.md).
       The legacy flat `D.todos` fixture is thread-scoped only for `query`, so
       reading it here hid the chip on every other thread that genuinely has a
       list. Project the owner's leaves into the {status,label} shape the
       activityDefs code below already expects, and fall back to the old fixture
       only if the module did not load. */
    const todos=(function(){
      const api=window.PM56_TODOS;
      if(api && api.get){
        const items=api.get(tid);
        if(items) {
          // B16: project the shared owner's leaves; no quadratic peer scan.
          const leaves=api.leaves ? api.leaves(tid) : (()=>{
            const parents=new Set(items.map(x=>x.parent_todo_id).filter(Boolean));
            return items.filter(x=>!parents.has(x.todo_id));
          })();
          return leaves.map(x=>({id:x.todo_id, threadId:tid, status:x.status, label:x.title}));
        }
      }
      return (D.todos||[]).filter(t=>t.threadId===tid);
    })();
    const subagents=workSubagents(tid);
    const hasSubagents=subagents.length>0||msgs.some(m=>m.type==='live-agents');
    const hasCrewEvent=msgs.some(m=>m.type==='crew');
    /* E-02: the crew capability is a permission (Crew Auto may call a Crew), on by default, so it no longer conjures an
       empty Crew domain in every chat's Activity; a Crew shows there when one has run (COLLAB_DOMAINS below) */
    const hasCrew=hasCrewEvent;
    /* F0b (j): no invented members. Real Crew runs are collab.crew (projected below by
       activityDefs); the legacy domain alone says "No Crews in this chat yet." */
    const crew=[];
    const changes=(D.changes||[]).filter(c=>c.threadId===tid);
    const invoked=new Set();
    msgs.forEach(m=>{ if((m.type==='artifact'||m.type==='plan-card')&&m.artifactId) invoked.add(m.artifactId); });
    const artifacts=(D.artifacts||[]).filter(a=>a.threadId===tid||invoked.has(a.id));
    const runs=collabRuns(tid);
    const collab={brainstorm:runs.filter(r=>r.kind==='brainstorm'),review:runs.filter(r=>r.kind==='review'),chat_room:runs.filter(r=>r.kind==='chat_room'),crew:runs.filter(r=>r.kind==='crew')};
    /* Processes (W6, D1-D4): what this thread's agent and its subagents started, from the one work projection (PM_WORK,
       DR-078). The domain shows only while a process runs or needs input (PM_WORK.thread().processes), and stays while
       its hover card or Activity Detail view is open, so it never vanishes under the pointer (D4). */
    const work=window.PM_WORK;
    const processes=work?work.items({thread:tid,kind:['process','scheduled'],view:'thread:'+tid}):[];
    const workThread=work&&work.thread?work.thread(tid):null;
    /* D4: shown while a process runs or needs input, and held while its view or card is open whatever its rows are (a
       Clear that empties the view leaves an empty Processes view, never another domain; A9) */
    const procShown=!!(workThread&&workThread.processes)||!!(work&&((state.activity.open&&state.activity.domain==='processes')||(state.hover&&state.hover.type==='activity'&&state.hover.domain==='processes')));
    return {
      tid, hasAttachedGoal, hasGoalReceipt:false, hasGoalHistory, capGoal:false, hasGoal,
      todos, subagents, hasSubagents, hasCrewEvent, hasCrew, crew, changes, artifacts,
      collab, processes,
      live:{
        goal:hasGoal,
        todo:todos.length>0,
        subagents:hasSubagents,
        processes:procShown,
        crew:hasCrew||collab.crew.length>0,
        brainstorm:collab.brainstorm.length>0,
        review:collab.review.length>0,
        chat_room:collab.chat_room.length>0,
        changes:changes.length>0,
        artifacts:artifacts.length>0
      }
    };
  }
  function revealActivityDomain(id){
    if(!state.activity.expanded.includes(id)) state.activity.expanded.push(id);
    state.activity.open=true;
    state.activity.domain=id;
    state.activity.scope='focus';
  }
  function stampActivityCap(kind, on){
    state.activityCaps=state.activityCaps||{goal:{},crew:{}};
    state.activityCaps[kind]=state.activityCaps[kind]||{};
    const tid=state.selectedThread;
    if(on) state.activityCaps[kind][tid]=true;
    else delete state.activityCaps[kind][tid];
  }
  function liveDomainIds(tid){
    const live=activityScope(tid).live;
    return ACTIVITY_ORDER.filter(id=>live[id]);
  }
  function syncActivityDomain(){
    const live=liveDomainIds();
    if(!live.length){
      /* pinned, it stays open in a thread with no activity yet (G1 B) and shows that, rather than closing for good */
      if(state.activity.open&&!state.activity.pinned) state.activity.open=false;
      return live;
    }
    if(!live.includes(state.activity.domain)){
      state.activity.domain=live[0];
      if(state.activity.selected&&!live.includes(state.activity.selected.domain)) state.activity.selected=null;
    }
    return live;
  }
  /* Display label from one of D.labels' 11 maps. The MAP MATTERS: artifactStatus maps
     error -> 'Needs retry', subagentStatus maps blocked -> 'Stalled'. Passing a subagent
     status to the artifact map silently returns the raw enum -- right-looking, wrong source.
     Falls back to the raw value so an unmapped key still renders something. */
  function lblOf(map,v){const m=(D.labels&&D.labels[map])||null;return (m&&m[v])||v;}

  function activityDefs(){
    const scope=activityScope();
    const out={};
    if(scope.live.goal){
      if(scope.hasAttachedGoal){
        const g=goalSummary();
        const GSTAT={active:'Running',paused:'Paused',blocked:'Blocked',completed:'Completed'};
        out.goal={icon:'goal',label:'Goal', attached:true,
          count:`V${g.revision}`,
          state:g.status==='active'?'live':'changed',
          tone:g.blocker?'blocked':g.status==='active'?'working':g.status==='completed'?'done':'idle',
          summary:g.title,
          detail:[GSTAT[g.status]||g.status,`revision ${g.revision}`,g.blocker?'blocked':null].filter(Boolean).join(' · ')};
      } else {
        const title=(threadById(scope.tid)||{}).title||'this thread';
        const rec=((threadById(scope.tid)||{}).messages||[]).find(m=>m.type==='goal-receipt');
        const stub=!!(state.capabilities.goal&&scope.capGoal);
        out.goal={icon:'goal',label:'Goal', attached:false,
          count:'—', state:stub?'live':'changed', tone:'idle',
          summary:stub?'Goal Mode is on':((rec&&rec.title)||'Goal history'),
          detail:stub?`No durable goal on ${title} yet · invoke with /goal or Activity Detail`:((rec&&rec.detail)||'Goal receipts remain on this thread')};
      }
    }
    if(scope.live.todo){
      const todos=scope.todos;
      const tDone=todos.filter(x=>DONE_STATES.includes(x.status)).length;
      const tActive=todos.filter(x=>RUNNING_STATES.includes(x.status)).length;
      const tOpen=todos.filter(x=>ACTIVE_STATES.includes(x.status)).length;
      const tBlocked=todos.filter(x=>x.status==='blocked').length;
      const tSkipped=todos.filter(x=>x.status==='skipped').length;
      const tNow=todos.find(x=>RUNNING_STATES.includes(x.status))||todos.find(x=>ACTIVE_STATES.includes(x.status))||todos[0];
      out.todo={icon:'todo',label:'Todo',
        count:`${tDone}/${todos.length}`,
        state:tActive?'live':'changed',
        tone:tBlocked?'blocked':tActive?'working':tOpen?'idle':'done',
        summary:tNow?tNow.label:'No todos recorded',
        detail:`${tDone} done · ${tActive} active · ${tBlocked} blocked · ${tSkipped} skipped`};
    }
    if(scope.live.subagents){
      const agents=scope.subagents;
      const aWorking=agents.filter(a=>a.status==='working').length;
      const aBlocked=agents.filter(a=>a.status==='blocked').length;
      const aWaiting=agents.filter(a=>a.status==='waiting').length;
      out.subagents={icon:window.PM56_NEON&&PM56_NEON.has&&PM56_NEON.has('robot')?'robot':'users',label:'Subagents',
        count:String(agents.length),
        state:aWorking?'live':'changed',
        tone:aBlocked?'blocked':aWorking?'working':aWaiting?'idle':'done',
        summary:agents.length?`${plural(aWorking,'agent','agents')} working, ${aBlocked} blocked`:'No child agents',
        detail:agents.slice(0,2).map(a=>`${a.name} ${a.status}`).join(' · ')||'No child agents'};
    }
    if(scope.live.processes){
      const W=window.PM_WORK, ps=scope.processes;
      const live=ps.filter(x=>W.isLive(x)), needs=ps.filter(x=>W.needsYou(x)).length;
      const failed=ps.filter(x=>x.state==='failed').length, lost=ps.filter(x=>x.state==='warning').length;
      const lead=W.sort(live)[0];
      out.processes={icon:'processes',label:'Processes',
        count:String(live.length),
        state:live.length?'live':'changed',
        tone:needs||lost?'attention':failed?'blocked':live.length?'working':'idle',
        summary:lead?lead.title:'No processes running',
        detail:[`${live.length} running`,needs?`${needs} ${needs===1?'needs':'need'} input`:null,failed?`${failed} failed`:null,lost?`${lost} lost`:null].filter(Boolean).join(' · ')};
    }
    /* F0b (j): the legacy domain (a crew event or "Allow Crews in this chat" on, with no Crew
       run) no longer lists invented members. A thread with Crew runs is projected by the
       COLLAB_DOMAINS loop below, which replaces this entry. */
    if(scope.live.crew){
      out.crew={icon:'kind-crew',label:'Crew',count:'0',state:'changed',tone:'idle',
        summary:'No Crews in this chat yet.',
        detail:'A Crew you start in this chat shows up here.'};
    }
    if(scope.live.changes){
      const changes=scope.changes;
      const cAdd=changes.reduce((s,c)=>s+(Number(c.add)||0),0);
      const cDel=changes.reduce((s,c)=>s+(Number(c.del)||0),0);
      out.changes={icon:'changes',label:'Changes',
        count:String(changes.length),
        state:'changed', tone:changes.length?'changed':'idle',
        summary:`${plural(changes.length,'file','files')} changed`,
        detail:`+${cAdd} −${cDel} · exact ranges available in the editor`};
    }
    /* One projection for all three collaborative kinds: same count/state/tone grammar, so a
       reviewer can see they are one runtime rather than three. Status wording comes from each
       run's own record; nothing here invents progress. */
    Object.keys(COLLAB_DOMAINS).forEach(id=>{
      if(!scope.live[id] || !(scope.collab[id]||[]).length) return;
      const runs=scope.collab[id]||[];
      const running=runs.filter(r=>r.status==='running');
      const failed=runs.filter(r=>r.status==='failed'||r.degraded);
      const latest=runs[runs.length-1]||{};
      /* fpfix cycle 1: the tone is the worst of each run's own presentation state, the one the cards, dock and receipt
         read (PM56_COLLAB.presentState, A1-20): blocked, a pending decision, a blocked helper, a Chat Room's "your
         move", an unclean completion, a limit stop and a failure need you (attention); running and starting work;
         completed is done; waiting, paused and cancelled stay idle. Raw status is only the fallback without the store. */
      const C=window.PM56_COLLAB, ps=r=>{try{return C&&C.presentState?C.presentState(r):r.status;}catch(e){return r.status;}};
      const runTone=r=>{const s=ps(r);return r.degraded||COLLAB_ATTENTION[s]?'attention':s==='running'||s==='starting'?'working':s==='completed'?'done':'idle';};
      const tones=runs.map(runTone), tone=tones.reduce((w,t)=>COLLAB_TONE_RANK.indexOf(t)<COLLAB_TONE_RANK.indexOf(w)?t:w,'idle');
      /* fpfix cycle 2: the detail line counts the same per-run tones, so its words match the colour (a Chat Room on
         "your move" or a blocked run says it needs you instead of "running" or nothing) */
      const nTone=t=>tones.filter(x=>x===t).length, nYou=nTone('attention'), nRun=nTone('working'), nDone=nTone('done');
      /* neon 3B: each collaborative domain shows its kind mark (one glyph per concept: the bar, the hover card head and
         Activity Detail all read this icon) */
      out[id]={icon:'kind-'+id,label:COLLAB_DOMAINS[id],
        count:String(runs.length),
        state:running.length?'live':failed.length?'changed':'changed',
        tone,
        summary:latest.title||COLLAB_DOMAINS[id],
        detail:[nYou?plural(nYou,'needs you','need you'):null,nRun?`${nRun} running`:null,nDone?`${nDone} completed`:null,latest.participants?plural(latest.participants.length,'participant','participants'):null].filter(Boolean).join(' · ')||'No runs'};
    });
    if(scope.live.artifacts){
      const arts=scope.artifacts;
      const artReady=arts.filter(a=>a.status==='ready').length;
      const artStale=arts.filter(a=>a.status==='stale').length;
      const artError=arts.filter(a=>a.status==='error').length;
      const artLoading=arts.filter(a=>a.status==='loading').length;
      const recent=mostRecentArtifact(arts);
      out.artifacts={icon:'artifact',label:'Artifacts',
        count:String(arts.length),
        state:artLoading?'live':'changed',
        tone:artError||artStale?'attention':artLoading?'working':'done',
        summary:recent?recent.title:'No artifacts',
        detail:[`${artReady} ready`,artStale?`${artStale} stale`:null,artError?`${plural(artError,'recoverable renderer error','recoverable renderer errors')}`:null,artLoading?`${artLoading} loading`:null].filter(Boolean).join(' · ')};
    }
    return out;
  }

  /* The bar draws every domain glyph through icon(), the kind marks included (neon 3B): a bar glyph is the bar's own lit
     icon, not a pmx surface, so it carries no pmx-glyph/pmx-kind class (pmx-verify's loop census would otherwise count
     the bar's rhythm against a pmx host's zero-loop budget). kindMark() stays the fallback without the neon family. */
  function renderActivityBar(){
    const defs=activityDefs();
    const items=Object.entries(defs);
    if(!items.length) return '';
    // The hidden sizer holds the bar twice, labelled and compact, laid out at max-content inside the live wrap: the
    // same cascade, container and media regime and inherited host variables, so syncActivityCompact's observer reads
    // every tier width from layout. The copies carry no action, domain id or accessible name (aria-hidden, inert);
    // data-hover-domain and .active stay, because the bar's rules size items by them.
    const inner=(id,d)=>`<i class="state-mark ${d.state}"></i><span class="ab-glyph">${COLLAB_DOMAINS[id]&&!hasIcon(d.icon)?kindMark(id,12,'users'):icon(d.icon,12)}</span><span class="label">${d.label}</span><span class="count">${d.count}</span>`;
    const isActive=id=>state.activity.open&&state.activity.scope==='focus'&&state.activity.domain===id;
    const fitRow=tier=>`<div class="activity-fit${tier?' is-ab-compact':''}"><div class="activity-bar" data-variant="${state.variants[3]}" data-domains="${items.length}">${items.map(([id,d])=>`<button class="activity-item ${isActive(id)?'active':''}" data-hover-domain="${id}" tabindex="-1">${inner(id,d)}</button>`).join('')}</div></div>`;
    return `<div class="activity-wrap${abCompactTier>=1?' is-ab-compact':''}${abCompactTier>=2?' is-ab-icon-only':''}" data-k="activity-wrap"><div class="activity-bar" data-variant="${state.variants[3]}" data-domains="${items.length}" aria-label="Thread activity">${items.map(([id,d])=>{const active=isActive(id);return `<button class="activity-item ${active?'active':''}" data-action="open-activity" data-domain="${id}" data-hover-domain="${id}" aria-label="${esc(d.label)} activity, ${esc(d.count)}" aria-haspopup="dialog" aria-controls="activity-domain-preview" aria-expanded="${active?'true':'false'}">${inner(id,d)}</button>`;}).join('')}</div><div class="activity-sizer" data-k="activity-sizer" aria-hidden="true" inert>${fitRow(0)}${fitRow(1)}</div></div>`;
  }
  function renderJumpBottom(){
    const working=turnBusy();
    const tip=working?'Scroll to latest':'Scroll to bottom';
    const cls=`jump-bottom${jumpBottomVisible?' is-visible':''}${working?' is-working':''}`;
    return `<button type="button" class="${cls}" data-k="jump-bottom" data-action="scroll-to-bottom"${hoverAttrs('jump-bottom',tip)} aria-label="${esc(tip)}">${icon('down',12)}</button>`;
  }
  function renderChatFloat(){
    const bar=renderActivityBar();
    const q=renderSendQueue();
    const jump=renderJumpBottom();
    if(!bar&&!q&&!jump) return '';
    return `<div class="chat-float" data-k="chat-float">${jump}${bar}${q}</div>`;
  }

  /* Size the domain tabs to their words. When the row is wider than the panel, unselected
     tabs keep the icon and the hover tag; the selected tab keeps its whole label. */
  function fitActivityTabs(){
    document.querySelectorAll('.activity-filter').forEach(filter=>{
      if(filter.classList.contains('hidden')||filter.clientWidth<8) return;
      filter.classList.remove('tabs-icon');
      const buttons=[...filter.children].filter(el=>el.tagName==='BUTTON');
      if(buttons.length<2) return;
      const box=filter.getBoundingClientRect();
      const last=buttons[buttons.length-1].getBoundingClientRect();
      const cut=buttons.some(b=>{const s=b.querySelector('span');return !!(s&&s.scrollWidth>s.clientWidth+1);});
      if(!(cut||last.right>box.right+0.5)) return;
      filter.classList.add('tabs-icon');
      const active=filter.querySelector('button.active')||buttons[0];
      const fr=filter.getBoundingClientRect();
      const ar=active.getBoundingClientRect();
      if(ar.right>fr.right+0.5) filter.scrollLeft+=Math.ceil(ar.right-fr.right);
      else if(ar.left<fr.left-0.5) filter.scrollLeft-=Math.ceil(fr.left-ar.left);
    });
  }

  function renderActivityPanel(layout='dock'){
    const cover=layout==='cover';
    const defs=activityDefs();
    const live=ACTIVITY_ORDER.filter(id=>defs[id]);
    if(!live.length&&!state.activity.pinned) return '';
    const d=defs[state.activity.domain]?state.activity.domain:live[0];
    const allScope=state.activity.scope!=='focus';
    const sections=allScope?live:[d];
    const n=live.length;
    const headDef=defs[d]||defs[live[0]];
    /* Pin (G1 B, 2026-10-30): pinned, Activity Detail stays open across thread switches and shows the new thread;
       unpinned, a thread switch closes it like the other per-thread surfaces. One size either way. */
    const pinned=!!state.activity.pinned;
    const pinButton=`<button class="icon-button activity-head-pin${pinned?' is-pinned':''}" data-action="toggle-activity-pin" data-ui-action-id="ui.activity_detail.pin" data-binding-id="chat.activity.pin" aria-pressed="${pinned}"${hoverAttrs('act-pin',pinned?'Unpin — close Activity Detail when you switch threads':'Pin — keep Activity Detail open when you switch threads')}>${icon(pinned?'unpin':'pin',13)}</button>`;
    if(!live.length){
      const S=window.PM56_SHELL, text='No activity in this thread yet. It shows here as soon as there is some.';
      const empty=S&&S.pmxEmpty&&window.PMLogo?S.pmxEmpty({tag:'div',cls:'pmap-empty',key:'pmap-empty',text:`<span>${esc(text)}</span>`}):`<div class="pmap-empty" data-k="pmap-empty">${icon('info',12)}<span>${esc(text)}</span></div>`;
      return `<aside class="activity-panel${cover?' cover':''}" data-k="activity-panel-${layout}" data-variant="${state.variants[4]}" data-scope="all" data-domain="" data-layout="${layout}" ${cover?'role="dialog" aria-modal="false"':'role="region"'} aria-label="Activity Detail"><div class="activity-panel-head"><span class="event-icon activity-head-icon">${icon('info',13,'nx-t-idle')}</span><strong>Activity Detail</strong><span class="spacer"></span>${pinButton}<button class="icon-button" data-action="close-activity"${hoverAttrs('act-close','Close Activity Detail')}>${icon('close',13)}</button></div><div class="activity-scroll" data-scroll-key="activity">${empty}</div>${cover?'':'<div class="panel-resize" data-resize="activity" aria-hidden="true"></div>'}</aside>`;
    }
    const filterButton=`<button class="icon-button activity-head-filter" data-action="toggle-activity-filter" aria-pressed="${state.activity.filterVisible?'true':'false'}"${hoverAttrs('act-filter','Show or hide category filter')}>${icon('filter',13)}</button>`;
    const overflow=`<details class="activity-head-overflow"><summary class="icon-button" aria-label="More Activity Detail actions">${icon('more',13)}</summary><div class="activity-head-menu"><button data-action="toggle-activity-filter" aria-pressed="${state.activity.filterVisible?'true':'false'}">${icon('filter',12)} ${state.activity.filterVisible?'Hide':'Show'} domains</button></div></details>`;
    return `<aside class="activity-panel${cover?' cover':''}" data-k="activity-panel-${layout}" data-variant="${state.variants[4]}" data-scope="${allScope?'all':'focus'}" data-domain="${esc(d)}" data-layout="${layout}" ${cover?'role="dialog" aria-modal="false"':'role="region"'} aria-label="Activity Detail"><div class="activity-panel-head"><span class="event-icon activity-head-icon">${icon(headDef.icon,13,'nx-t-'+(headDef.tone||'idle'))}</span><strong>Activity Detail</strong><span class="spacer"></span>${filterButton}${overflow}${pinButton}<button class="icon-button" data-action="close-activity"${hoverAttrs('act-close','Close Activity Detail')}>${icon('close',13)}</button></div><div class="activity-filter ${state.activity.filterVisible?'':'hidden'}" style="--activity-n:${n}" role="toolbar" aria-label="Activity domains">${live.map(id=>{const x=defs[id],active=!allScope&&d===id;return `<button class="${active?'active':''}" data-action="focus-activity" data-domain="${id}" aria-label="${esc(x.label)} activity, ${esc(x.count)}" aria-pressed="${active?'true':'false'}" data-hover-key="act-dom-${esc(id)}" data-hover-tip="${esc(x.label)}">${icon(x.icon,13,'nx-t-'+(x.tone||'idle'))}<span class="act-flbl">${x.label}</span></button>`;}).join('')}</div><div class="activity-scroll" data-scroll-key="activity">${extReplace('activityPanelBody',{domain:d,layout},sections.map(renderActivitySection).join(''))}</div>${cover?'':'<div class="panel-resize" data-resize="activity" aria-hidden="true"></div>'}</aside>`;
  }

  function renderActivitySection(id){
    const d=activityDefs()[id]; if(!d) return '';
    const open=state.activity.expanded.includes(id);
    return `<section class="activity-section" data-domain-section="${id}"><button class="activity-section-head" data-action="toggle-activity-section" data-domain="${id}"><span class="event-icon" style="width:24px;height:24px">${icon(d.icon,12)}</span><strong>${d.label}</strong><span style="font-size:10px;color:var(--muted)">${esc(d.summary)}</span><span class="spacer"></span><span class="meta-pill">${d.count}</span>${icon(open?'up':'down',11)}</button>${open?`<div class="activity-section-body">${renderActivitySectionBody(id)}</div>`:''}</section>`;
  }

  /* Activity lines carry their tone as data-tone (neon-icons.css colours the icon), never an inline colour. A To-Do's
     mark is the status set's (complete check, blocked lock, working ring, pending dashed ring); an unknown status
     keeps the domain glyph, untoned. */
  function lineTone(s){ const k=neonStatusKey(s); const t=k&&window.PM56_NEON.STATUS[k].tone; return t?` data-tone="${t}"`:''; }
  function lineMark(s,fallback){ const k=neonStatusKey(s); return k?icon(window.PM56_NEON.STATUS[k].glyph,10):icon(fallback,10); }
  function renderActivitySectionBody(id){
    const scope=activityScope();
    if(id==='goal') return extReplace('goalSection',{}, `<div class="activity-line"><span class="status-dot working"></span><div class="copy"><strong>Optimize analytics query performance</strong><span>Running · Phase 2/4 · 68% · Revision 4</span></div><span class="right">2m 06s</span></div><div class="activity-line"><span class="event-icon" style="width:20px;height:20px">${icon('warning',10)}</span><div class="copy"><strong>Exact blocker</strong><span>Production schema modification requires explicit approval.</span></div></div><div class="plan-actions"><button class="soft-button" data-action="open-goal">View Goal</button><button class="soft-button" data-action="edit-goal">Edit</button><button class="soft-button" data-action="pause-goal">Pause</button><button class="soft-button" data-action="resume-goal">Resume</button><button class="soft-button" data-action="stop-goal">Stop</button><button class="text-button danger" data-action="clear-goal">Clear</button></div>`);
    if(id==='todo') return scope.todos.map(x=>`<div class="activity-line"><span class="event-icon" style="width:20px;height:20px"${lineTone(x.status)}>${lineMark(x.status,'todo')}</span><div class="copy"><strong>${esc(x.label)}</strong><span>${esc(x.source)}${x.blocker?` · ${esc(x.blocker)}`:''}</span></div><span class="right">${esc(x.status)}</span></div>`).join('');
    /* a subagent's face is its puppet mark (item 14), never initials */
    if(id==='subagents') return scope.subagents.map(a=>`<button class="activity-line" data-action="open-agent" data-id="${esc(a.id)}">${agentPuppet('activity-agent-mark',a,22)}<span class="copy"><strong>${esc(a.name)} · ${esc(a.model)}</strong><span>${esc(a.current)}${a.blocker?` · ${esc(a.blocker)}`:''}</span></span><span class="right">${esc(lblOf('subagentStatus',a.status))} · ${esc(a.elapsed)}</span></button>`).join('');
    if(id==='crew') return `<div class="activity-line"><span class="copy"><strong>No Crews in this chat yet.</strong><span>A Crew you start in this chat shows up here.</span></span></div>`;
    if(id==='changes') return scope.changes.map(c=>`<button class="activity-line" data-action="open-change" data-path="${esc(c.path)}"><span class="event-icon" style="width:20px;height:20px">${icon('file-edit',10)}</span><span class="copy"><strong>${esc(c.path)}:${c.line}</strong><span>${esc(c.summary)}</span></span><span class="right" data-tone="done">+${c.add} <i data-tone="blocked">−${c.del}</i></span></button>`).join('');
    return scope.artifacts.map(a=>`<button class="activity-line" data-action="open-artifact" data-id="${esc(a.id)}" data-artifact-id="${esc(a.id)}"><span class="event-icon" style="width:20px;height:20px"${a.status==='error'?' data-tone="blocked"':a.status==='stale'?' data-tone="attention"':''}>${icon(a.kind==='image'?'image':a.kind==='mermaid'?'code':'artifact',10)}</span><span class="copy"><strong>${esc(a.title)}</strong><span>${esc(a.kind)} · version ${a.version} · ${esc(a.summary)}</span></span><span class="right">${esc(lblOf('artifactStatus',a.status))}</span></button>`).join('');
  }
  /* D1: .decision-host.empty transitions max-height, but only if children stay
     mounted for the collapse. Snapshot the last surface, render it under .empty,
     then clear after transitionend (or a 600ms fallback). */
  let decisionExit=null;
  function finishDecisionExit(){
    if(!decisionExit) return;
    if(decisionExit.timer) clearTimeout(decisionExit.timer);
    decisionExit=null;
    renderApp();
  }
  function armDecisionExitClear(){
    requestAnimationFrame(()=>{
      const host=document.querySelector('.decision-host.empty');
      if(!host || !decisionExit){ finishDecisionExit(); return; }
      const done=()=>{
        host.removeEventListener('transitionend', onEnd);
        finishDecisionExit();
      };
      const onEnd=(e)=>{
        if(e.target!==host || e.propertyName!=='max-height') return;
        done();
      };
      host.addEventListener('transitionend', onEnd);
      if(decisionExit.timer) clearTimeout(decisionExit.timer);
      decisionExit.timer=setTimeout(done, 600);
    });
  }
  function closeDecision(thenRender=true){
    const host=document.querySelector('.decision-host:not(.empty)');
    const html=host?host.innerHTML:'';
    if(decisionExit?.timer) clearTimeout(decisionExit.timer);
    state.decision=null;
    if(html){
      decisionExit={html, timer:null};
      if(thenRender){ renderApp(); armDecisionExitClear(); }
      else armDecisionExitClear();
    } else {
      decisionExit=null;
      if(thenRender) renderApp();
    }
  }
  function renderDecisionHost(){
    if(decisionExit){
      return `<div class="decision-host empty" data-k="decision-host" data-variant="${state.variants[6]}">${decisionExit.html}</div>`;
    }
    /* FO-128 (Jared, 2026-11-10: the Studio's Ask permission answers in the bar, in the compact ladder): while dock-asks.js
       is loaded it asks the 'permission' decision in the composer dock (Deny, Once, For session, Always), so the host stays empty */
    if(!state.decision||(state.decision.type==='permission'&&window.PM56_ASKS)) return `<div class="decision-host empty" data-k="decision-host" data-variant="${state.variants[6]}"></div>`;
    const type=state.decision.type;
    let body='';
    if(type==='question') body=renderQuestionDecision();
    else if(type==='question-preparing') body=renderPreparingDecision();
    else if(type==='question-submitting') body=renderSubmittingDecision();
    else if(type==='plan') body=renderPlanDecision();
    else if(type==='permission') body=renderPermissionDecision();
    else if(type==='conflict') body=renderConflictDecision();
    body=extReplace('questionSurface',{type,decision:state.decision,variant:state.variants[6]},body);
    return `<div class="decision-host" data-k="decision-host" data-variant="${state.variants[6]}">${body}</div>`;
  }

  function renderPreparingDecision(){ return `<section class="decision-surface"><div class="decision-top"><span class="event-icon">${icon('sparkles',13)}</span><strong>Preparing questions…</strong><span class="spacer"></span><button class="icon-button" data-action="close-decision">${icon('close',12)}</button></div><div class="decision-body"><div class="work-progress"><i style="width:72%;animation:activity-scan 1.6s linear infinite"></i></div><p style="color:var(--muted);font-size:11px;margin:9px 0 0">Resolving what is already known so the assistant asks only material questions.</p></div></section>`; }
  function renderSubmittingDecision(){ return `<section class="decision-surface"><div class="decision-top"><span class="event-icon">${icon('send',13)}</span><strong>Submitting answers…</strong></div><div class="decision-body"><div class="work-progress"><i style="width:100%"></i></div><p style="color:var(--muted);font-size:11px;margin:9px 0 0">Answers are being attached to the durable thread and planning context.</p></div></section>`; }
  function renderQuestionDecision(){
    const q=state.questions[state.questionIndex];
    const answered=state.questions.filter(x=>Array.isArray(x.answer)?x.answer.length:String(x.answer||'').trim()).length;
    let input='';
    if(q.type==='choice') input=`<div class="choice-grid">${q.options.map(o=>`<button class="choice ${q.answer===o?'selected':''}" data-action="answer-choice" data-value="${esc(o)}">${esc(o)}</button>`).join('')}</div>`;
    else if(q.type==='multi') input=`<div class="choice-grid">${q.options.map(o=>`<button class="choice ${Array.isArray(q.answer)&&q.answer.includes(o)?'selected':''}" data-action="answer-multi" data-value="${esc(o)}">${esc(o)}</button>`).join('')}</div>`;
    else if(q.type==='text') input=`<textarea class="decision-textarea" data-input="question-text" placeholder="Optional constraints…">${esc(q.answer||'')}</textarea>`;
    else input=`<div class="decision-evidence" style="display:block"><strong>Resolved deployment</strong><p>Server: ${esc(state.questions[0].answer||'Not answered')}</p><p>Windows execution: ${esc((state.questions[1].answer||[]).join(', ')||'Not answered')}</p><p>Fallback: ${esc(state.questions[2].answer||'Not answered')}</p></div>`;
    return `<section class="decision-surface"><div class="decision-top"><span class="event-icon">${icon('question',13)}</span><strong>Deployment questionnaire</strong><span class="meta-pill">${answered}/${state.questions.length} answered</span><span class="spacer"></span><button class="text-button" data-action="skip-question">Skip</button><button class="icon-button" data-action="close-decision" title="Close and return later; answers are preserved">${icon('close',12)}</button></div><div class="decision-body"><div class="question-progress">${state.questions.map((x,i)=>`<i class="${i<state.questionIndex?'done':i===state.questionIndex?'current':''}"></i>`).join('')}</div><div class="question-prompt">${esc(q.prompt)} ${q.required?'<span style="color:var(--danger)">*</span>':''}</div>${input}<div class="decision-evidence"><strong>Why this matters</strong><p>This answer changes host selection, fallback routing, and the resulting Plan artifact.</p></div><div class="decision-actions"><button class="soft-button" data-action="cancel-questionnaire">Cancel questionnaire</button><span style="flex:1"></span><button class="soft-button" data-action="prev-question" ${state.questionIndex===0?'disabled':''}>${icon('left',12)} Back</button>${state.questionIndex===state.questions.length-1?`<button class="primary-button" data-action="submit-questionnaire">Submit answers ${icon('send',12)}</button>`:`<button class="primary-button" data-action="next-question">Next ${icon('chevron',12)}</button>`}</div></div></section>`;
  }

  function renderPlanDecision(){
    const revise=state.decision.mode==='revise';
    return `<section class="decision-surface"><div class="decision-top"><span class="event-icon">${icon('plan',13)}</span><strong>${revise?'Revise the Plan':'Plan ready for review'}</strong><span class="meta-pill">Revision ${state.planRevision}</span><span class="spacer"></span><button class="icon-button" data-action="close-decision">${icon('close',12)}</button></div><div class="decision-body"><strong>${esc(D.artifacts[0].title)}</strong><p style="color:var(--muted);font-size:11px;margin:4px 0 8px">${esc(D.artifacts[0].summary)}</p>${revise?`<textarea class="decision-textarea" data-input="plan-feedback" placeholder="Describe what the next immutable Plan revision should change…">${esc(state.decision.feedback||'')}</textarea>`:`<div class="decision-evidence"><strong>Material evidence</strong><p>p95 482 → 71 ms · 42 tests passed · write overhead +4.8% · rollback gate included</p></div>`}<div class="decision-actions"><button class="text-button" data-action="cancel-plan">Cancel</button><button class="soft-button" data-action="open-artifact" data-id="plan-query">${icon('eye',12)} View full Plan</button>${revise?`<button class="primary-button" data-action="submit-plan-revision">Create revision</button>`:`<button class="soft-button" data-action="revise-plan">${icon('edit',12)} Revise</button><button class="primary-button" data-action="approve-plan">Approve And Build</button>`}</div></div></section>`;
  }

  function renderPermissionDecision(){ return `<section class="decision-surface"><div class="decision-top"><span class="event-icon">${icon('shield',13)}</span><strong>Permission required</strong><span class="meta-pill">Execution host</span><span class="spacer"></span><button class="icon-button" data-action="close-decision">${icon('close',12)}</button></div><div class="decision-body"><div class="question-prompt">Reconnect to Windows execution host and resume browser control?</div><p style="color:var(--muted);font-size:11px">The prior host connection dropped during step 7. The checkpoint is intact; no command will be replayed twice.</p><div class="decision-evidence"><strong>Command scope</strong><p>Reconnect host · restore browser session · continue from checkpoint · no schema mutation</p></div><div class="decision-actions"><button class="soft-button" data-action="deny-permission">Deny</button><button class="primary-button" data-action="approve-permission">Approve once</button></div></div></section>`; }

  function renderConflictDecision(){ return `<section class="decision-surface"><div class="decision-top"><span class="event-icon">${icon('warning',13)}</span><strong>Resolve agent recommendation</strong><span class="spacer"></span><button class="icon-button" data-action="close-decision">${icon('close',12)}</button></div><div class="decision-body"><div class="question-prompt">Choose the next safe implementation path</div><div class="choice-grid"><button class="choice" data-action="resolve-conflict" data-value="indexes"><strong>Approve indexes</strong><br><span style="font-size:10px;color:var(--muted)">Fast, reversible first step</span></button><button class="choice" data-action="resolve-conflict" data-value="views"><strong>Use materialized views</strong><br><span style="font-size:10px;color:var(--muted)">Faster reads, refresh state</span></button><button class="choice" data-action="resolve-conflict" data-value="override"><strong>Override policy</strong><br><span style="font-size:10px;color:var(--muted)">Permit schema reviewer changes</span></button></div><div class="decision-evidence"><strong>Parent mediation</strong><p>Given the 95% read workload and modest write rate, the composite index is the safer first step. Materialized views remain a follow-up after measuring index performance.</p></div></div></section>`; }

  function renderComposer(){
    const m=selectedModel();
    /* handleSend() has always pushed every sent draft here; nothing ever read
       it back, so the store was write-only. It is now a real affordance --
       icon-only, and only while the composer is empty, because restoring a
       draft over text you are typing is not an offer worth making and a text
       button here costs the five selector chips ~30% of their width. */
    const drafts=state.draftHistory[state.selectedThread]||[];
    const showDrafts=drafts.length&&!state.composer.trim();
    const capDots=renderCapabilityDots();
    const sendBtn=sendButtonHtml();
    /* Neon (3D): one glyph per concept -- Persona is the person glyph, Permissions the shield (as on the permission
       card); the picker glyphs are controls (unlit, they ignite on hover). The Fast bolt sits in its .nx-bolt
       wrapper, whose backlight flashes with the strike (neon-icons.css 8b). */
    return `<div class="composer">${extRender('composerBelow',{position:'above'})}<div class="composer-box${composerCompact?' is-compact':''}" data-k="composer-box">${extRender('composerRibbon',{})}${extRender('composerTray',{})}<div class="composer-field"><textarea class="composer-input" data-input="composer" placeholder="Ask Puppet Master, use natural language, or type / for commands…">${esc(state.composer)}</textarea><div class="composer-infield"><div class="composer-infield-l"><button class="icon-button" data-action="attach"${hoverAttrs('attach','Attach files or images')}>${icon('attach',16)}</button><span class="capability-indicators">${capDots}</span></div>${sendBtn}</div></div><div class="composer-tools"><button class="selector-button active" data-kind="persona" data-action="open-menu" data-menu="persona" data-menu-anchor="persona"${hoverAttrs('sel-persona','Persona · '+state.persona)}><span class="sel-icon">${icon('user',13)}</span><span class="sel-label">${esc(state.persona)}</span></button><button class="selector-button active" data-kind="model" data-action="open-menu" data-menu="model" data-menu-anchor="model"${hoverAttrs('sel-model','Model · '+m.name)}><span class="sel-icon">${providerMark(m.provider,13)}</span><span class="sel-label">${esc(m.name)}</span>${state.fast&&m.fast?`<span class="nx-bolt">${icon('lightning',11,'fast-bolt')}</span>`:''}</button><button class="selector-button active" data-kind="mode" data-action="open-menu" data-menu="mode" data-menu-anchor="mode"${hoverAttrs('sel-mode','Mode · '+state.mode)}><span class="sel-icon">${modeGlyph(state.mode,13)}</span><span class="sel-label">${esc(state.mode)}</span></button><button class="selector-button active" data-kind="permissions" data-action="open-menu" data-menu="permissions" data-menu-anchor="permissions"${hoverAttrs('sel-permissions','Permissions · '+state.permissions)}><span class="sel-icon">${icon('shield',13)}</span><span class="sel-label">${esc(state.permissions)}</span></button><button class="icon-button ${Object.values(state.capabilities).some(x=>x===true||x==='On'||x==='Focus'||x==='Expanded')?'active':''}" data-action="open-menu" data-menu="wand" data-menu-anchor="wand"${hoverAttrs('wand','Capabilities and Goal Mode')}>${icon('wand',14)}</button></div><div class="composer-hint">${esc(state.persona)} · ${esc(m.name)} · ${esc(state.mode)} · ${esc(state.permissions)}</div></div></div>`;
  }

  function queueOf(){
    state.sendQueue[state.selectedThread] ??= [];
    return state.sendQueue[state.selectedThread];
  }
  function renderSendQueue(){
    const q=queueOf();
    if(!q.length) return '';
    return `<div class="send-queue" data-k="send-queue">${q.map(e=>`<div class="send-queue-row" data-k="q:${esc(e.id)}"><span class="send-queue-text"${hoverAttrs('q-text-'+e.id,e.text)}>${esc(e.text)}</span><button class="icon-button" data-action="queue-edit" data-id="${esc(e.id)}"${hoverAttrs('q-edit-'+e.id,'Edit')}>${icon('edit',13)}</button><button class="icon-button" data-action="queue-send-now" data-id="${esc(e.id)}"${hoverAttrs('q-send-'+e.id,'Send now')}>${icon('send',13)}</button></div>`).join('')}</div>`;
  }
  function sendButtonHtml(){
    const liveGoal=window.PM56_GOAL?.get(activeThread().id),livePlan=window.PM56_PLANS?.current(activeThread().id);const busy=turnBusy()||!!(liveGoal?.status==='active'&&liveGoal.workRef&&(liveGoal.workRef.kind==='order_export'||livePlan?.workRef))||!!(livePlan?.workRef&&livePlan.status==='building'&&!livePlan.attention);
    const qlen=(state.sendQueue[state.selectedThread]||[]).length;
    /* Send/Stop is send-stop.js's (step SS, "solid-living"): one button patched in place, so the plane lifts off,
       morphs into the square and back as CSS transitions. The two lines below are its no-module fallback. */
    if(window.PM56_SENDSTOP) return window.PM56_SENDSTOP.html({busy,text:state.composer,qlen,tid:state.selectedThread},hoverAttrs);
    const queueFull=busy&&qlen>=2;
    if(busy && !state.composer.trim()){
      return `<button class="send-button is-stop" data-k="send-btn" data-action="stop-run"${hoverAttrs('send-btn','Stop the current run')}>${icon('stop',13)}</button>`;
    }
    return `<button class="send-button" data-k="send-btn" data-action="send"${hoverAttrs('send-btn','Send message')} ${queueFull?'disabled':''}>${icon('send',13)}</button>`;
  }
  function syncSendStop(){
    const host=document.querySelector('.composer-infield');
    if(!host) return;
    const cur=host.querySelector('[data-k="send-btn"]');
    if(!cur) return;
    const tpl=document.createElement('template');
    tpl.innerHTML=sendButtonHtml();
    const neu=tpl.content.firstElementChild;
    /* patched, never replaced: a replaced button would cut the Send/Stop morph (send-stop.js) */
    if(neu) pmPatchNode(cur,neu);
  }

  function renderStatusBar(){ return `<footer class="status-bar"><span>${icon('check-circle',10)} Agent · ${esc(selectedModel().name)} · ${formatElapsed(state.work.elapsed)}</span><span class="center">${esc(state.worktree)} · Local server</span><span class="right">Ready · ${state.context.compacted?'Context compacted':`Context ${(window.PM56_CTX&&window.PM56_CTX.ringPct)?window.PM56_CTX.ringPct():64}%`} ${icon('info',10)}</span></footer>`; }

  let composerRO=null, composerCompact=false, labeledToolsMin=0, measuringCompact=false;
  let abCompactTier=0;
  function toolsContentWidth(tools){
    const kids=[...tools.children];
    if(!kids.length) return 0;
    const gap=parseFloat(getComputedStyle(tools).gap)||0;
    return kids.reduce((n,el)=>n+el.getBoundingClientRect().width,0)+gap*Math.max(0,kids.length-1);
  }
  function measureLabeledTools(box, tools){
    measuringCompact=true;
    box.classList.add('is-measuring');
    const w=toolsContentWidth(tools);
    box.classList.remove('is-measuring');
    measuringCompact=false;
    return w;
  }
  let composerMeasureCache=null;
  // FO-156: a look can measure its fallback font before the final face loads.
  // Neither a look/motion change nor font completion must resize the fixed-width
  // tools row, so both invalidate the intrinsic width and use the resize sync.
  function invalidateComposerMeasure(){
    composerMeasureCache=null;
    if(window.PM_LOOK_HOLD&&window.PM_LOOK_HOLD.after&&window.PM_LOOK_HOLD.after(invalidateComposerMeasure)) return;
    if(chromeSyncFrame===null) chromeSyncFrame=requestAnimationFrame(runChromeSync);
  }
  new MutationObserver(invalidateComposerMeasure).observe(document.documentElement,
    {attributes:true,attributeFilter:['data-theme','data-motion','data-o55-nier']});
  if(document.fonts){
    document.fonts.addEventListener('loadingdone',invalidateComposerMeasure);
    document.fonts.addEventListener('loadingerror',invalidateComposerMeasure);
  }
  function syncComposerCompact(){
    if(measuringCompact) return;
    // FO-143: only this chat's own composer (#pmRoot), never another surface's .composer-box on the same page
    const own=document.getElementById('pmRoot')||document;
    const box=own.querySelector('.composer-box[data-k="composer-box"]');
    const tools=own.querySelector('.composer-tools');
    if(!box||!tools) return;
    const slack=8;
    if(box.clientWidth<=320){
      composerCompact=true;
      box.classList.add('is-compact');
      return;
    }
    const avail=tools.clientWidth||box.clientWidth;
    // The measured value is the tools' intrinsic labeled width (content, font, theme): it does not
    // depend on the available width. Keying the cache on clientWidth re-measured (class toggles plus
    // rect reads, i.e. forced layouts) on every step of a chat resize drag.
    const signature=[tools.textContent,state.theme,document.fonts?.status].join('|');
    if(!composerMeasureCache||composerMeasureCache.node!==tools||composerMeasureCache.key!==signature)
      composerMeasureCache={node:tools,key:signature,value:measureLabeledTools(box,tools)};
    const need=composerMeasureCache.value;
    if(need>0) labeledToolsMin=need;
    if(composerCompact) composerCompact=avail<labeledToolsMin+slack;
    else composerCompact=labeledToolsMin>0 && avail<labeledToolsMin+slack;
    box.classList.toggle('is-compact', composerCompact);
  }
  function setStageVar(stage, name, px){
    const v=`${Math.max(0, Math.round(px))}px`;
    if(stage.style.getPropertyValue(name)!==v) stage.style.setProperty(name, v);
  }
  let lensStripObserved=null;
  function observeLensStrip(strip){
    if(!composerRO||!strip) return;
    if(lensStripObserved===strip) return;
    if(lensStripObserved) composerRO.unobserve(lensStripObserved);
    composerRO.observe(strip);
    lensStripObserved=strip;
  }
  function syncChatDock(){
    const stage=document.querySelector('.chat-stage');
    if(!stage) return;
    const composer=stage.querySelector('.composer');
    const dock=composer?composer.getBoundingClientRect().height:0;
    setStageVar(stage, '--chat-dock-h', dock);
    const float=stage.querySelector('.chat-float');
    setStageVar(stage, '--thread-float-h', float ? float.offsetHeight : 0);
    const host=stage.querySelector('.decision-host');
    const decisionH=(host && !host.classList.contains('empty') && host.offsetHeight)?host.getBoundingClientRect().height:0;
    setStageVar(stage, '--decision-h', decisionH);
    const strip=stage.querySelector('.lens-inline');
    // The grid already reserves the lens height. No scroll-away padding proxy.
    setStageVar(stage, '--lens-strip-h', 0);
    if(strip) observeLensStrip(strip);
    else if(lensStripObserved&&composerRO){ composerRO.unobserve(lensStripObserved); lensStripObserved=null; }
  }
  /* Activity tiers (FO-76). renderActivityBar puts a hidden sizer in the wrap: the bar again, labelled and compact,
     at max-content. One ResizeObserver reads the sizer's content box (the wrap's content width, through inherited
     padding) and both copies' border boxes as layout delivers them, so text, counts, fonts, hosted rules, generated
     content and the container and media regimes all reach the fit through layout, a Chat revealed after hiding
     included, and a resize step reads three stored numbers instead of probing the live strip. The copies' widths do
     not depend on the tier chosen, so the 8 px hysteresis below cannot feed back into them. */
  const abFit={ro:null,mo:null,sizer:null,rows:[],bar:null,foreign:null,avail:0,labeled:0,compact:0};
  function applyActivityTier(){
    const wrap=abFit.sizer&&abFit.sizer.parentElement;
    const {avail,labeled,compact}=abFit;
    // A hidden Chat lays nothing out: keep the tier until the observer reports the revealed sizes.
    if(!wrap||avail<=0||labeled<=0||compact<=0) return;
    const slack=8;
    let tier=abCompactTier;
    if(tier===0){
      if(avail+0.5<labeled) tier=avail+0.5<compact?2:1;
    } else if(tier===1){
      if(avail>=labeled+slack) tier=0;
      else if(avail+0.5<compact) tier=2;
    } else if(avail>=labeled+slack) tier=0;
    else if(avail>=compact+slack) tier=1;
    abCompactTier=tier;
    wrap.classList.toggle('is-ab-compact', tier>=1);
    wrap.classList.toggle('is-ab-icon-only', tier>=2);
  }
  function onActivityFit(entries){
    for(const e of entries){
      const box=e.target===abFit.sizer?e.contentBoxSize:e.borderBoxSize;
      const w=box&&box[0]?box[0].inlineSize:e.contentRect.width;
      if(e.target===abFit.sizer) abFit.avail=w;
      else if(e.target===abFit.rows[0]) abFit.labeled=w;
      else if(e.target===abFit.rows[1]) abFit.compact=w;
    }
    applyActivityTier();
  }
  /* An item another layer put into the live strip, which the template never renders (the background-activity
     concept's Processes button is one), is copied into both fit rows at the same place, so the fit measures every
     item the strip actually shows. A MutationObserver on the live bar and on the rows runs this; it reads no layout.
     The rows are written only when what is foreign changed: such a layer may rewrite its item with the same values on
     a timer and re-insert it from its own observer, and an unconditional write here would answer it forever. The
     copies lose ids, actions, domain ids, ARIA and tab stops, as the template's copies do. */
  const AB_COPY_DROP=/^(?:id|tabindex|data-action|data-domain|aria-.*)$/;
  function mirrorForeignActivityItems(){
    const {bar,rows}=abFit;
    if(!bar||!bar.isConnected||rows.length!==2) return;
    const order=[...rows[0].children].filter(e=>!e.hasAttribute('data-ab-foreign')).map(e=>e.getAttribute('data-hover-domain'));
    const plan=[];
    let j=0;
    for(const e of bar.children){
      if(j<order.length&&e.getAttribute('data-action')==='open-activity'&&e.getAttribute('data-domain')===order[j]){ j++; continue; }
      plan.push({e,before:j<order.length?order[j]:null});
    }
    const key=plan.map(p=>p.before+'\n'+p.e.outerHTML).join('\n\n');
    if(key===abFit.foreign&&rows.every(r=>r.querySelectorAll(':scope > [data-ab-foreign]').length===plan.length)) return;
    abFit.foreign=key;
    for(const row of rows){
      for(const n of row.querySelectorAll(':scope > [data-ab-foreign]')) n.remove();
      for(const p of plan){
        const c=p.e.cloneNode(true);
        for(const n of [c,...c.querySelectorAll('*')]) for(const a of [...n.attributes]) if(AB_COPY_DROP.test(a.name)) n.removeAttribute(a.name);
        c.setAttribute('data-ab-foreign','');
        row.insertBefore(c,p.before?row.querySelector(`:scope > [data-hover-domain="${CSS.escape(p.before)}"]:not([data-ab-foreign])`):null);
      }
    }
  }
  // Called on every chrome sync: it (re)arms the observers when render replaced the sizer or the live bar, brings
  // the copies of foreign items up to date, and reads no layout.
  function syncActivityCompact(){
    const sizer=document.querySelector('.activity-wrap > .activity-sizer');
    const rows=sizer?[...sizer.querySelectorAll(':scope > .activity-fit > .activity-bar')]:[];
    const bar=sizer?sizer.parentElement.querySelector(':scope > .activity-bar'):null;
    if(!sizer||rows.length!==2){
      if(abFit.sizer){ abFit.ro.disconnect(); abFit.mo.disconnect(); abFit.sizer=null; abFit.rows=[]; abFit.bar=null; }
      abCompactTier=0;
      return;
    }
    if(sizer!==abFit.sizer||rows[0]!==abFit.rows[0]||rows[1]!==abFit.rows[1]||bar!==abFit.bar){
      if(!abFit.ro){ abFit.ro=new ResizeObserver(onActivityFit); abFit.mo=new MutationObserver(mirrorForeignActivityItems); }
      else { abFit.ro.disconnect(); abFit.mo.disconnect(); }
      Object.assign(abFit,{sizer,rows,bar,foreign:null,avail:0,labeled:0,compact:0});
      abFit.ro.observe(sizer);
      for(const row of rows){ abFit.ro.observe(row,{box:'border-box'}); abFit.mo.observe(row,{childList:true}); }
      if(bar) abFit.mo.observe(bar,{childList:true,subtree:true,attributes:true,characterData:true});
    }
    mirrorForeignActivityItems();
  }
  function syncChatChrome(){
    syncComposerCompact();
    syncChatDock();
    syncActivityCompact();
    syncJumpBottom();
  }
  let chromeSyncFrame=null, chromeObserved=new Set(), chromeLastSync=0, chromeTrailT=null;
  function runChromeSync(){
    chromeSyncFrame=null;
    // Hosted resize drags resize the chat column every frame; the chrome syncs below read rects and
    // scroll metrics after each width write. Dock heights and the jump pill may lag one cadence
    // mid-drag (the editor/terminal kinds use the same 120ms rule); a trailing sync lands on release.
    // The composer's compact tier is not held: it compares a cached intrinsic width against the current
    // one (no measuring), and on the pass-3 tape a one-cadence lag showed as labels overflowing for
    // 1-2 frames at each threshold crossing. The Activity tier needs no call here: its own observer
    // decides it at layout delivery in the same frame (syncActivityCompact).
    if(document.body && document.body.classList.contains('pm-resizing') && performance.now()-chromeLastSync<100){
      syncComposerCompact();
      if(!chromeTrailT) chromeTrailT=setTimeout(()=>{chromeTrailT=null;chromeLastSync=performance.now();syncChatChrome();},100);
      return;
    }
    chromeLastSync=performance.now();
    syncChatChrome();
  }
  function armComposerObserver(){
    // The keyed shell retains these nodes. Recreating the observer every render
    // delivered another initial resize callback and repeated both forced-layout probes.
    // A look revealed over the onboarding window covers the chat (PM_LOOK_HOLD, 11-motion-start.js).
    // This re-measured the hidden composer in the reveal's first frame (E4 section 3: a cache miss is
    // getComputedStyle plus one rect for each of the five tool buttons). It waits, then runs once.
    if(!composerRO) composerRO=new ResizeObserver(function onComposerResize(){
      if(window.PM_LOOK_HOLD&&window.PM_LOOK_HOLD.after&&window.PM_LOOK_HOLD.after(onComposerResize))return;
      if(chromeSyncFrame!==null)return;
      chromeSyncFrame=requestAnimationFrame(runChromeSync);
    });
    const next=new Set((document.getElementById('pmRoot')||document).querySelectorAll('.composer-box,.composer-tools,.chat-stage>.composer,.decision-host,.activity-wrap,.chat-float,.lens-inline'));
    for(const n of chromeObserved)if(!next.has(n))composerRO.unobserve(n);
    for(const n of next)if(!chromeObserved.has(n))composerRO.observe(n);
    chromeObserved=next;
    syncChatChrome();
  }

  /* ---------------------------------------------------------------------
     Keyed DOM patch.
     renderApp() used to assign innerHTML wholesale, which destroyed and
     rebuilt every node on the 1050ms work tick. That restarted every
     entrance animation forever and made all CSS transitions unreachable,
     because a transition needs a node that survives the change.
     pmPatch() reconciles the new markup into the living tree instead:
     nodes are matched by data-k when present and by tag/position otherwise,
     attributes and text are updated in place, and only genuinely new nodes
     are created. Give an element a data-k that encodes the thing it
     represents (e.g. the step id) and it will be replaced -- and so replay
     its entrance -- exactly when that thing actually changes.
     --------------------------------------------------------------------- */
  const PM_KEY='data-k';
  function pmKey(n){ return n.nodeType===1 ? n.getAttribute(PM_KEY) : null; }
  function pmSameType(a,b){
    if(a.nodeType!==b.nodeType) return false;
    return a.nodeType!==1 || a.tagName===b.tagName;
  }
  /* The menus open and close through the one menu sprout, PM6_SPROUT (PMConcept7's base/script/pm7-sprout.js and its
     class contract pm7-sprout.css, which build.py also puts in this page; Jared L8 B 2026-10-30: one sprout owner for
     every menu). renderMenu's root menu and sidecar carry pm-sprout, so the patch inserts them closed; positionOverlays
     places them and sproutOverlays opens each new one from its trigger; the patch keeps the sprout's state on a menu
     it re-renders (pmSyncAttrs) and hands a menu it drops to sproutLeave, which collapses it into its trigger. */
  const SPROUT=window.PM6_SPROUT||null, sprouted=new WeakSet(), sproutKey=new WeakMap();
  function sproutOverlays(){
    if(!SPROUT) return;
    for(const el of document.querySelectorAll('#pmOverlayRoot > .overlay-menu.pm-sprout')){
      const key=el.style.height||String(el.offsetHeight);
      if(sprouted.has(el)){
        /* a list that changed size (the model search, an effort count) springs its height: the sprout's size bounce */
        if(sproutKey.get(el)!==key){ sproutKey.set(el,key); SPROUT.bounce(el); }
        continue;
      }
      sprouted.add(el); sproutKey.set(el,key);
      /* a root menu grows from its trigger's centre across the edge facing it; a sidecar from the edge facing its root
         menu, 28 % down (the corners the chat's menus have always opened from) */
      if(el.getAttribute('data-overlay')==='sidecar'){
        const right=state.menu?.side==='right';
        SPROUT.open(el,null,null,{display:false,origin:{ox:right?'0%':'100%',oy:'28%',tx:right?'-10px':'0px',ty:'0px',sx:'0.48',sy:'0.72',mark:right?'l':'r'}});
      } else {
        SPROUT.open(el,null,state.menu&&document.querySelector(`[data-menu-anchor="${CSS.escape(state.menu.anchor)}"]`),{display:false,origin:'trigger'});
      }
    }
  }
  /* a dropped menu leaves the overlay root (nothing finds, hovers or counts it there: its hooks go), keeps its place and
     size, and collapses into its trigger; hosted, body.appendChild puts it in the chat's effects layer (00-host.js) */
  function sproutLeave(n){
    if(!SPROUT||!sprouted.has(n)) return false;
    const w=n.offsetWidth, h=n.offsetHeight;
    for(const x of [n,...n.querySelectorAll('*')]){
      if(x.id) x.removeAttribute('id');
      for(const a of [...x.attributes]) if(/^(data-|name$|title$|aria-label$|role$|tabindex$)/.test(a.name)) x.removeAttribute(a.name);
    }
    n.setAttribute('aria-hidden','true');
    n.inert=true;
    n.style.width=`${w}px`; n.style.height=`${h}px`;
    n.classList.add('pm56-menu-leaving');
    /* its open state is computed where it now stands, at rest, so the collapse runs from it: a move restarts animations,
       and NieR's slice would otherwise start again from its 1px line and leave nothing to fold */
    n.style.animation='none';
    document.body.appendChild(n);
    void n.offsetWidth;
    SPROUT.close(n,()=>n.remove());
    n.style.animation='';
    return true;
  }
  /* hosted: PMConcept7's hover controller adds data-pm-hover-* and aria-describedby, and moves title into its label */
  const HOSTED_KEEP_ATTR=/^(data-pm-hover|data-pmh|aria-describedby)/;
  function pmSyncAttrs(el,src){
    const skipValue = el===document.activeElement && ('value' in el);
    /* the sprout's state (is-open, its corner) is not in the template: a menu it opened keeps it */
    const sprout=SPROUT&&sprouted.has(el)?SPROUT.keep(el):null;
    const seen=new Set();
    for(const at of src.attributes){
      seen.add(at.name);
      if(skipValue && (at.name==='value'||at.name==='checked')) continue;
      if(HOSTED && at.name==='title' && el.hasAttribute('data-pm-hover-label') && !el.hasAttribute('title')) continue;
      /* hosted: PMConcept7's NieR cursor gives the hovered row o55np-cur-over (the paper words key on it) and marks a
         row once per pointerover; the template does not carry it, so a render under a resting pointer (a live work
         tick) kept the ink bar and dropped the words' paper. Keeping the class here replaces the old
         ':hover :where(*)' rule (pm7-port/css/42-nier-parts.css), which made Chrome's page-wide :hover set
         "whole subtree" (lane J, 2026-11-11). */
      if(HOSTED && at.name==='class' && el.classList.contains('o55np-cur-over') && !/(^|\s)o55np-cur-over(\s|$)/.test(at.value)){
        const v=at.value+' o55np-cur-over';
        if(el.getAttribute('class')!==v) el.setAttribute('class',v);
        continue;
      }
      if(el.getAttribute(at.name)!==at.value) el.setAttribute(at.name,at.value);
    }
    /* hosted: PMConcept7's hover controller bridges a disabled control to aria-disabled and marks it was-disabled;
       the mark goes once the chat enables the control again (its aria-disabled already goes with the patch) */
    /* These dock measurements belong to syncChatDock / the Ask Card, not the
       markup. Dropping them briefly removes transcript padding: a guide FLIP
       then clamps scrollTop before syncChatChrome can put the padding back. */
    for(const at of [...el.attributes]) if(!seen.has(at.name) && !(HOSTED && HOSTED_KEEP_ATTR.test(at.name) && !(at.name==='data-pm-hover-was-disabled' && !src.hasAttribute('disabled')))
      && !(at.name==='style' && (el.classList.contains('chat-stage') || el.classList.contains('chat-float')))) el.removeAttribute(at.name);
    // Form controls keep their live property in step with the attribute,
    // except while the user is actually typing into them.
    if(!skipValue){
      if(el.tagName==='INPUT'||el.tagName==='TEXTAREA'){
        /* A <textarea> has no `value` attribute -- its value is its child text,
           and once that value is dirty (script set it, or the user typed) the
           child text no longer drives what is displayed. Reading the ATTRIBUTE
           therefore always gave null for a textarea and this branch never ran,
           so a programmatic clear left the old text on screen. */
        const v = el.tagName==='TEXTAREA' ? src.textContent : src.getAttribute('value');
        if(v!=null && el.value!==v) el.value=v;
      }
      if(el.tagName==='SELECT'){
        const opt=src.querySelector('option[selected]');
        if(opt && el.value!==opt.getAttribute('value')) el.value=opt.getAttribute('value');
      }
    }
    if(sprout) sprout();
  }
  function pmPatchNode(el,src){
    if(el.nodeType!==1){ if(el.nodeValue!==src.nodeValue) el.nodeValue=src.nodeValue; return; }
    // Native equality skips unchanged text/icon/button subtrees. Do not skip
    // form or JS-owned subtrees: live properties still need normal reconciliation.
    if(['svg','SPAN','STRONG','SMALL','P','BUTTON','PRE','CODE'].includes(el.tagName) &&
       !el.querySelector('input,textarea,select,[data-pm-keep]') && el.isEqualNode(src)) return;
    pmSyncAttrs(el,src);
    // A subtree owned by JS (streamed words, canvases) opts out of patching.
    if(el.hasAttribute('data-pm-keep')) return;
    pmPatchChildren(el,src);
  }
  function pmPatchChildren(parent,src){
    const news=[...src.childNodes];
    const olds=[...parent.childNodes];
    const keyed=new Map();
    for(const n of olds){ const k=pmKey(n); if(k && !keyed.has(k)) keyed.set(k,n); }
    const used=new Set();
    const out=[];
    let scan=0;
    for(const nn of news){
      const k=pmKey(nn);
      let match=null;
      if(k){
        const cand=keyed.get(k);
        if(cand && !used.has(cand) && pmSameType(cand,nn)) match=cand;
      } else {
        while(scan<olds.length && (used.has(olds[scan])||pmKey(olds[scan]))) scan++;
        if(scan<olds.length && pmSameType(olds[scan],nn)){ match=olds[scan]; scan++; }
      }
      if(match){ used.add(match); pmPatchNode(match,nn); out.push(match); }
      else out.push(document.importNode(nn,true));
    }
    for(const n of olds) if(!used.has(n) && n.parentNode===parent && !sproutLeave(n)) parent.removeChild(n);
    out.forEach((n,i)=>{ const at=parent.childNodes[i]; if(at!==n) parent.insertBefore(n,at||null); });
    while(parent.childNodes.length>out.length) parent.removeChild(parent.lastChild);
  }
  function pmPatch(container,html){
    const tpl=document.createElement('template');
    tpl.innerHTML=html;
    const active=document.activeElement;
    const keepSel = active && container.contains(active) && ('selectionStart' in active);
    const selStart=keepSel?active.selectionStart:null, selEnd=keepSel?active.selectionEnd:null;
    pmPatchChildren(container,tpl.content);
    if(active && active.isConnected && container.contains(active)){
      if(document.activeElement!==active) active.focus({preventScroll:true});
      if(keepSel){ try{ active.setSelectionRange(selStart,selEnd); }catch(e){} }
    }
  }

  /* Theme changes were a hard cut. Rather than leave a permanent colour
     transition on everything -- which would drag on hovers and on the takes'
     own colour work -- arm one for the length of the swap and disarm it. */
  let themeFadeTimer=null;
  function applyTheme(id){
    if(HOSTED){ state.theme=HOST.theme(); renderApp(); return; }   /* the look is PMConcept7's (Settings, Demo Studio) */
    if(!D.themes.some(t=>t.id===id)) return;
    state.theme=id;
    document.body.classList.add('pm-theming');
    clearTimeout(themeFadeTimer);
    themeFadeTimer=setTimeout(()=>document.body.classList.remove('pm-theming'), 320);
    renderApp();
  }
  function renderApp(preserve=true){
    renderGen++; appRenderGen++;
    syncActivityDomain();
    const wasFollowing=tStick, revealing=settleWorkGate();
    /* Round 3 (A): the render that hides a tail already on screen (armWorkGate g.cut) is a cut: no scroll capture,
       no FLIPs (no shrink reaches holdShrink), no keep-top; rewindTranscript puts the reader on the card */
    const cut=!!(state.workGate&&state.workGate.cut); if(cut) state.workGate.cut=false;
    const positions=preserve&&!cut?captureScroll():{};
    /* T6: a working-card height change moves every message below it under a
       stationary cursor unless scrollTop absorbs the delta. Browser scroll
       anchoring is unreliable here (card is overflow:hidden; restores fight
       the anchor), so measure the card before the patch and compensate after. */
    const workBefore=(document.querySelector('.working-card:not(.is-done)')||document.querySelector('.working-card'));
    const workKey=workBefore?workBefore.getAttribute('data-k'):null;
    const workH=workBefore?workBefore.getBoundingClientRect().height:null;
    const flipTargets=[...document.querySelectorAll('[data-flip]')];
    const flipBefore=new Map(flipTargets.map(el=>[el, el.getBoundingClientRect().height]));
    const rollBefore=new Map([...document.querySelectorAll('.pm-roll')].map(el=>[el, el.textContent]));
    const moveTargets=[...document.querySelectorAll('[data-flip-move]')];
    const moveBefore=new Map(moveTargets.map(el=>{const r=el.getBoundingClientRect();return [el,{x:r.left,y:r.top}];}));
    /* NieR Mode paints Basic: nier.js answers basic-light/dark for a NieR theme and writes PMConcept7's contract
       attributes on <html> in the same call (every other theme id comes back unchanged). */
    if(HOSTED){ state.theme=HOST.syncTheme(); }
    else document.body.dataset.theme=window.PM56_NIER_PAINT?window.PM56_NIER_PAINT(state.theme):state.theme;
    const historyPinned=state.historyMode==='pinned'&&!isNarrow();
    /* hosted: the Home column takes Activity Detail's width first (one synchronous ladder pass), so the panel docks in
       the same frame the column widens, never a frame squeezed beside the messages */
    if(HOSTED&&HOST.reserveActivity) HOST.reserveActivity(state.activity.open?(state.activityWidth||280):0);
    const activityPinned=activityDocked();
    activityDockLayout=activityPinned;
    const gridClass=`assistant-grid ${historyPinned?'':'history-closed'} ${activityPinned?'activity-pinned':''}`;
    const panelWidth=(historyPinned?Math.min(state.historyWidth,200):0)+(activityPinned?state.activityWidth:0);
    const editorMax=Math.max(220,window.innerWidth-5-panelWidth-360);
    const effectiveEditor=Math.min(state.editorWidth,editorMax/window.innerWidth*100);
    const varRoot=HOSTED?HOST.root():document.documentElement;
    varRoot.style.setProperty('--editor-w',`${effectiveEditor}%`);
    varRoot.style.setProperty('--history-w',`${Math.min(state.historyWidth,200)}px`);
    varRoot.style.setProperty('--activity-w',`${state.activityWidth}px`);
    const preTop=keepTopBefore();
    if(HOSTED) pmPatch(document.getElementById('pmRoot'),`<main class="pm-shell" data-pm56-hosted><div class="workspace"><section class="assistant-pane"><div class="${gridClass}">${historyPinned?renderHistory():''}${activityPinned?renderActivityPanel('dock'):''}${renderChat()}</div></section></div></main>`);
    else pmPatch(document.getElementById('pmRoot'),`<main class="pm-shell">${renderHeader()}<div class="workspace ${state.editorRevealed?'editor-revealed':''}">${renderEditor()}<div class="resizer main-resizer" data-resize="editor"></div><section class="assistant-pane"><div class="${gridClass}">${historyPinned?renderHistory():''}${activityPinned?renderActivityPanel('dock'):''}${renderChat()}</div></section></div>${renderStatusBar()}</main>`);
    { const r=document.getElementById('pmRoot'); if(r.getAttribute('aria-busy')!=='false') r.setAttribute('aria-busy','false'); } // only when it differs: each full render rewrote it, a write every DOM watcher of the page heard (pm7-perf lane K)
    const post=snapScroll();
    const flips=cut?[]:flipHeights(flipTargets, flipBefore);
    if(!cut){ keepTopAfter(preTop,post); flipMoves(moveTargets, moveBefore); }
    rollDigits(rollBefore);
    if(cut) rewindTranscript();
    else restoreScroll(positions,{workH, workKey, post, workGrow:workFlipped(flips), still:revealing==='still', wasFollowing});
    /* Round 3 (B): a gate lifted by something arriving puts a following reader at the new bottom in this frame */
    if(revealing==='grow'&&tStick){
      /* The reader is leaving the gated card for the arrival below the revealed tail. Its old room belongs to
         the card's former position at the bottom, not to this new bottom. Drop it before the arrival is painted. */
      try{ window.PM56_STREAM?.cut?.(); }catch(e){}
      stickToBottom(true);
    }
    renderOverlays();
    fitActivityTabs();
    retainHoverAfterRender();
    armComposerObserver();
    armJumpBottomListener();
    armFollowObserver();
    syncJumpBottom();
    if(HOSTED) hostedSyncTabs();
    if(HOSTED){window.PM56_PROJECT_HISTORY?.sync();window.PM56_PROJECT_CHAT?.sync();}
    runAfterRender('app',{flips});
  }

  /* A cover changes only Activity Detail. Keep the transcript, its geometry,
     scroll custody and work FLIPs out of this opening path. */
  function renderActivityCover(){
    if(HOSTED&&HOST.reserveActivity) HOST.reserveActivity(state.activityWidth||280);
    const stage=document.querySelector('#pmRoot .chat-stage');
    if(!stage||activityDocked()||activityDockLayout){ renderApp(); return; }
    const old=stage.querySelector('.activity-panel');
    const panel=document.createElement('template');panel.innerHTML=renderActivityPanel('cover');
    if(old) pmPatchNode(old,panel.content.firstElementChild);
    else stage.appendChild(panel.content.firstElementChild);
    const live=old||stage.querySelector('.activity-panel');
    const bar=stage.querySelector('.activity-wrap');
    if(bar){const tpl=document.createElement('template');tpl.innerHTML=renderActivityBar();pmPatchNode(bar,tpl.content.firstElementChild);}
    fitActivityTabs();
    // Only the Activity hover card changed; overlay-wide hooks measure and
    // refit unrelated sheets and editor surfaces.
    syncHoverCard();
    runAfterRender('scope',{scope:live,flips:[]});
  }

  /* SW-36: a resize that only moves open Activity Detail between docked beside the messages and covering them moves
     that one panel and the grid's class, as renderApp would draw them, before the frame at the new size. renderApp
     there rebuilt the transcript and restyled the whole chat first, and in an opaque iframe the parent kept showing the
     old frame clipped meanwhile. false when anything else changed too, or standalone, where the editor's width follows
     the dock: the caller renders the app. */
  function moveActivityPanel(docked){
    const grid=HOSTED&&document.querySelector('#pmRoot .assistant-grid'), stage=grid&&grid.querySelector(':scope > .chat-stage');
    const old=stage&&(docked?stage.querySelector(':scope > .activity-panel.cover'):grid.querySelector(':scope > .activity-panel:not(.cover)'));
    if(!old||!state.activity.open||grid.classList.contains('history-closed')===(state.historyMode==='pinned'&&!isNarrow())) return false;
    const tpl=document.createElement('template');tpl.innerHTML=renderActivityPanel(docked?'dock':'cover');
    const panel=tpl.content.firstElementChild; if(!panel) return false;
    const scroll=old.querySelector('[data-scroll-key="activity"]'), top=scroll?scroll.scrollTop:0;
    old.remove();
    grid.classList.toggle('activity-pinned',docked);
    if(docked) grid.insertBefore(panel,stage); else stage.appendChild(panel);
    /* it was open already: it moves, it does not enter again. New nodes replay their entrances (styles.css panel-pin on
       the panel, the selected record's card), so the first frame at the new size showed the messages through a faded
       panel. Finite ones only: a running mark keeps its loop. */
    for(const a of panel.getAnimations({subtree:true})) if(a.effect&&a.effect.getComputedTiming().endTime!==Infinity) a.finish();
    activityDockLayout=docked;
    if(top) restoreScroll({activity:top},{});
    fitActivityTabs();
    if(state.menu||state.hover){ renderOverlays(); retainHoverAfterRender(); }
    runAfterRender('scope',{scope:panel,flips:[]});
    return true;
  }

  /* patchScope (Chat WOW M1): re-render ONE keyed live node with the same
     before/after steps renderApp runs around a full patch -- height FLIPs,
     move FLIPs, rolling digits, scroll custody, hover retention -- so a caller
     that knows only one surface changed (the work tick, a streaming turn) does
     not pay for rebuilding the whole shell. Returns false when there is
     nothing to patch, so callers can fall back to renderApp(). */
  function patchScope(live, html){
    if(!live||!live.isConnected||!html) return false;
    renderGen++;
    const tpl=document.createElement('template'); tpl.innerHTML=String(html).trim();
    const src=tpl.content.firstElementChild; if(!src) return false;
    if(src.getAttribute('data-k')!==live.getAttribute('data-k')) return false;
    const positions=captureScroll(live);
    const flipTargets=[...live.querySelectorAll('[data-flip]')]; if(live.hasAttribute('data-flip')) flipTargets.unshift(live);
    const flipBefore=new Map(flipTargets.map(el=>[el, el.getBoundingClientRect().height]));
    const rollBefore=new Map([...live.querySelectorAll('.pm-roll')].map(el=>[el, el.textContent]));
    const moveTargets=[...live.querySelectorAll('[data-flip-move]')];
    const moveBefore=new Map(moveTargets.map(el=>{const r=el.getBoundingClientRect();return [el,{x:r.left,y:r.top}];}));
    const workH=live.classList.contains('working-card')?live.getBoundingClientRect().height:null;
    const workKey=workH!=null?live.getAttribute('data-k'):null;
    const affectsTranscript=!!live.closest('.transcript')||!!live.querySelector('.transcript');
    const preTop=affectsTranscript?keepTopBefore():null;
    pmPatchNode(live,src);
    const post=snapScroll(live);
    const flips=flipHeights(flipTargets, flipBefore);
    if(affectsTranscript) keepTopAfter(preTop,post);
    flipMoves(moveTargets, moveBefore);
    rollDigits(rollBefore);
    restoreScroll(positions,{scope:live, workH, workKey, post, workGrow:workFlipped(flips)});
    retainHoverAfterRender();
    runAfterRender('scope',{scope:live, flips});
    return true;
  }

  /* G2: goal mutations project into a handful of in-tree islands. Patch those
     instead of regenerating the whole shell (bare renderApp ~69ms). Falls back
     to a full render when an expected keyed host is missing. */
  function renderGoalSurfaces(){
    const G=window.PM56_GOAL;
    if(!G||!G.render){ renderApp(); return; }
    const ctx=extCtx();
    const positions=captureScroll();
    const moveTargets=[...document.querySelectorAll('[data-flip-move]')];
    const moveBefore=new Map(moveTargets.map(el=>{const r=el.getBoundingClientRect();return [el,{x:r.left,y:r.top}];}));
    let patched=0;
    const patchKey=(html)=>{
      if(!html||!String(html).trim()) return false;
      const tpl=document.createElement('template');
      tpl.innerHTML=String(html).trim();
      const src=tpl.content.firstElementChild;
      if(!src) return false;
      const k=src.getAttribute('data-k');
      if(!k) return false;
      const live=document.querySelector(`[data-k="${CSS.escape(k)}"]`);
      if(!live) return false;
      pmPatchNode(live,src);
      patched++;
      return true;
    };
    const sectionHost=document.querySelector('[data-domain-section="goal"] .activity-section-body');
    if(sectionHost){
      const html=extReplace('goalSection',{},'');
      if(html){ pmPatch(sectionHost, html); patched++; }
      else { sectionHost.innerHTML=''; patched++; }
    }
    if(state.activeEditor==='goal-artifact'){
      const ed=extReplace('goalEditor',{},'');
      if(ed && !patchKey(ed)){ renderApp(); return; }
    }
    if(typeof G.chip==='function'){
      const chip=G.chip(ctx);
      if(chip){ if(!patchKey(chip) && document.querySelector('.chat-header')){ renderApp(); return; } }
      else {
        const dead=document.querySelector('[data-k="goalheadchip"]');
        if(dead) dead.remove();
      }
    }
    if(typeof G.sidebar==='function'){
      const side=G.sidebar(ctx);
      if(side){ if(!patchKey(side) && document.querySelector('.history-panel')){ renderApp(); return; } }
      else {
        const dead=document.querySelector('[data-k="goalsidebar"]');
        if(dead) dead.remove();
      }
    }
    if(patched===0){ renderApp(); return; }
    flipMoves(moveTargets, moveBefore);
    restoreScroll(positions);
    renderOverlays();
  }

  /* height:auto is not animatable, so a card that gains a receipt or an
     agent list used to snap open. Measure before the patch, animate the
     delta after it, and clip for the duration so growing content does not
     spill past the edge mid-flight. */
  /* A counter that changes should read as an odometer, not a flicker. The
     incoming digit is animated by CSS when pmPatch replaces it; this keeps
     the outgoing value alive as a ghost for the same 260ms so the box is
     never empty. Works for every M.roll() call site without touching them,
     because it reads the old text off the live DOM before the patch. */
  /* Reordering keyed nodes moves them instantly, because the patch just
     re-inserts them. Capture where they were, then play the delta back so
     the rearrangement is something you can watch. */
  function flipMoves(targets, before){
    if(window.PM56_MOTION && window.PM56_MOTION.reduced()) return;
    for(const el of targets){
      if(!el.isConnected) continue;
      const b=before.get(el); if(!b) continue;
      const r=el.getBoundingClientRect();
      const dx=b.x-r.left, dy=b.y-r.top;
      if(Math.abs(dx)<1 && Math.abs(dy)<1) continue;
      el.animate([{transform:`translate(${dx}px,${dy}px)`},{transform:'none'}],
        {duration:420, easing:'cubic-bezier(.22,.80,.28,1)'});
    }
  }

  function rollDigits(before){
    if(window.PM56_MOTION && window.PM56_MOTION.reduced()) return;
    for(const [el, oldText] of before){
      if(!el.isConnected) continue;
      const now=el.textContent;
      if(now===oldText || oldText==null || oldText==='') continue;
      el.querySelectorAll(':scope > .pm-roll-ghost').forEach(g=>g.remove());
      const ghost=document.createElement('i');
      ghost.className='pm-roll-ghost';
      ghost.textContent=oldText;
      el.appendChild(ghost);
      const done=()=>{ if(ghost.parentNode) ghost.remove(); };
      const a=ghost.getAnimations()[0];
      if(a) a.finished.then(done, done);
      setTimeout(done, 320);
    }
  }

  /* A FLIP is only honest if the target it measured is where the box actually
     ends up, and here it often was not. flipHeights runs synchronously one line
     after the pmPatch, so `h1` is read at t=0 of whatever CSS transitions that
     patch just started -- and by spec a transition still presents its OLD value
     at t=0. The Orbit take flips the panel track 0fr <-> 1fr over 420ms
     (orbit.css:206-213, row-axis form at orbit.css:570-579), so the rect came
     back WITHOUT the panel's 188-260px: on an expand h1 was 40px SMALLER than
     h0 and on a collapse 40px LARGER (that residual is the .orbit-caption,
     which exists only while collapsed). The card therefore travelled backwards
     for 320ms and then handed the box back to layout in a single frame --
     +231.4px on expand, -271.0px on collapse, measured at t=338ms.
     Evidence: handoff/w6/flip/e1-expand.json, e1-collapse.json; killing just
     `.orbit-layout`'s transition at runtime drops that frame to +29.9px and
     makes h1 read the correct 384.06px (e4-orbit-transition-none.json), while
     killing `.working-body`'s own min-height transition changes nothing
     (e4-workingbody-transition-none.json) -- so this is the grid track, not
     styles.css:192.

     Deferring the measurement by a frame is not a fix: one rAF later the panel
     has travelled ~1px of 200, so the reading is just as wrong. Instead, watch
     the CONTENT while the FLIP plays. If the children's own heights move at all
     after the patch, `h1` described a layout that no longer exists, and the
     honest thing is to get out of the way: cancel, un-clip, and let the CSS
     transition that is already running own the height. That is take-agnostic --
     it keys off the FLIP subject's own children, not off any take's markup --
     and it degrades to the motion Orbit already does well, since the panel
     track grows smoothly on its own. */
  /* A completing body's min-height is itself transitioning (122 -> 0). Its
     first layout still has that old floor; using it as the FLIP destination
     left a 30px drop when the 320ms animation finished. Measure the content's
     final floor without advancing or restarting either animation's clock. */
  function flipTargetHeight(el){
    const h=el.getBoundingClientRect().height;
    if(!el.classList.contains('working-body')) return h;
    const floor=el.getAnimations().find(a=>a.constructor.name==='CSSTransition'&&a.transitionProperty==='min-height');
    if(!floor) return h;
    const keys=floor.effect.getKeyframes(), end=parseFloat(keys[keys.length-1].minHeight);
    const css=getComputedStyle(el), min=parseFloat(css.minHeight);
    if(!Number.isFinite(end)||end>=min||Math.abs(h-min)>1) return h;
    const last=el.lastElementChild;
    if(!last||last.offsetParent!==el.offsetParent) return h;
    const natural=last.offsetTop-el.offsetTop+last.offsetHeight+(parseFloat(getComputedStyle(last).marginBottom)||0)
      +(parseFloat(css.paddingBottom)||0)+(parseFloat(css.borderBottomWidth)||0);
    return Math.min(h,Math.max(end,natural));
  }
  function flipHeights(targets, before){
    const done=[];
    /* F0b (review cycle 1, DESIGN-SPEC 5.7): body.pm56-reduced is the same policy as the media
       query (PM56_PMX.reduced() reads both), but PM56_MOTION.reduced() reads only the query, so
       the 320 ms height FLIP still ran on .pmx-run cards under the class. Under either, nothing
       animates and the end height is already laid out. The changes are still measured, as
       done.instant, so restoreScroll can keep a scrolled-away reader's content still when a pmx
       card above it changes height (workFlipGrowth). `done` itself stays the FLIPs that ran. */
    if((window.PM56_MOTION && window.PM56_MOTION.reduced()) || document.body.classList.contains('pm56-reduced')){
      done.instant=[];
      for(const el of targets){
        if(!el.isConnected) continue;
        const h0=before.get(el); if(h0==null) continue;
        const h1=el.getBoundingClientRect().height;
        if(Math.abs(h1-h0)>=1) done.instant.push({el,h0,h1});
      }
      return done;
    }
    for(const el of targets){
      if(!el.isConnected) continue;
      const h0=before.get(el); if(h0==null) continue;
      const card=el.parentElement;
      const simpleDone=el.classList.contains('working-body')&&card&&card.dataset.workingVariant==='8'&&card.classList.contains('is-done');
      const h1=simpleDone?flipTargetHeight(el):el.getBoundingClientRect().height;
      /* Clock-only work ticks change elapsed text / ring rotation but not
         card height — skip FLIP so messages below do not jitter. */
      if(Math.abs(h1-h0)<1) continue;
      const prevOverflow=el.style.overflow;
      el.style.overflow='hidden';
      /* A completed card's long History already reveals through this body's
         height clip. Its second, list-sized details-open clip trails that
         reveal: follow can scroll below all revealed rows while the reply is
         still below the view, blanking the whole transcript. Keep the same
         fade, translation and clock; let the body own the growing edge. */
      const history=card&&card.classList.contains('is-done')&&h1>h0&&el.classList.contains('working-body')?el.querySelector(':scope > .work-history'):null;
      const transcript=history&&el.closest('.transcript');
      if(transcript&&history.getBoundingClientRect().height>transcript.clientHeight){
        for(const opening of history.getAnimations()){
          if(opening.animationName!=='details-open') continue;
          opening.effect.setKeyframes(opening.effect.getKeyframes().map(key=>{const k={...key};delete k.clipPath;return k;}));
        }
      }
      const a=el.animate([{height:`${h0}px`},{height:`${h1}px`}],
        {duration:320, easing:'cubic-bezier(.22,.80,.28,1)'});
      /* Start the clock on the NEXT frame, not this one. This frame still has
         to lay out and paint everything pmPatch just wrote, and on a card that
         gains the whole work history that costs 33-50ms -- during which the
         animation clock was already running, so the FIRST frame the user
         actually saw was 36-64% of the way through a 547px travel: a 282-349px
         jump on every one of the 24 takes, measured identically before and
         after the target fix above (handoff/w6/flip/measure-baseline.json vs
         measure-fixed.json). A paused animation still applies its effect, so
         holding at h0 for that one frame shows the old height rather than a
         gap, and the travel afterwards is the plain 19%-per-frame first step
         the easing is supposed to give. */
      a.pause();
      const release=()=>{el.style.overflow=prevOverflow;};
      /* A CANCEL is the guard's business, not a release: it hands over to the
         hold, which is still clipping. Only an honest finish releases here. */
      a.finished.then(release, ()=>{});
      guardFlip(el, a, h0, release, layoutTransitionPending(el));
      done.push({el,h0,h1});
    }
    return done;
  }

  /* Properties whose transition, anywhere in this subtree, could change this
     box's height. The `spin 24s` ring, `orbit-pulse` and `.lane-pulse` are
     infinite CSS ANIMATIONS, and they are excluded by the CSSTransition test
     rather than by this list -- getAnimations({subtree:true}) returns them all
     and a naive scan would treat every Orbit card as permanently suspect. */
  const FLIP_LAYOUT_PROPS=new Set(['height','min-height','max-height','flex-basis',
    'grid-template-rows','grid-template-columns','gap','row-gap','column-gap',
    'padding-top','padding-bottom']);
  function layoutTransitionPending(el){
    let list; try{ list=el.getAnimations({subtree:true}); }catch(e){ return false; }
    for(const an of list)
      if(an.constructor.name==='CSSTransition' && an.playState==='running'
         && FLIP_LAYOUT_PROPS.has(an.transitionProperty)) return true;
    return false;
  }

  /* The guard for the above, and the part that keeps the correction itself
     from being a second lurch.

     It watches the CONTENT, summing the children's offsetHeight rather than
     reading the parent's: the parent's height is exactly what the WAAPI
     animation is currently faking, while the children are content-sized and
     immune to it. Transform-immune too, so an entrance that slides or scales a
     row does not register. The comparison is against the sum captured at FLIP
     time, not the previous frame, so a slow 420ms grid track trips it within a
     frame or two instead of creeping under a per-frame threshold.

     Cancelling alone is not enough, twice over.

     First, on an Orbit expand the caption disappears the instant the patch
     lands while the panel needs 420ms to arrive, so the honest live height is
     30px BELOW where the card started -- hand the box straight back to layout
     and it visibly flinches downward before growing. So we HOLD it at h0 until
     layout catches up, and only then let go. The hold is a second WAAPI
     animation pinned at h0; to read the true live height underneath it we
     cancel it, measure, and re-pin inside the SAME rAF callback, which is
     before style and paint, so no unpinned frame is ever rendered and the
     reading needs no arithmetic guess about padding.

     Second, detecting the divergence only AFTER it appears always leaves one
     frame of exposure, and measurement caught it: in 2 of 12 recorded expands
     the grid transition's first content movement landed one frame later than
     the FLIP's first moving frame, and the card rendered a single 7.5px dip
     before the guard could react (handoff/w6/flip/blip-diagnosis.json). So when
     a layout-affecting transition is already running at FLIP time we start
     HELD rather than playing, which has zero exposure by construction. If the
     content then never moves, the target was honest after all -- a descendant
     transition that cannot reach this box, such as take 12's phase register
     inside its fixed-height row (variants-b.css:99) -- and the real FLIP plays,
     five frames late and none the worse. That grace is 5 rather than 3 because
     the slow runs above only moved on the third frame. */
  function guardFlip(el, a, h0, release, suspect){
    const h1=parseFloat(a.effect.getKeyframes()[1].height), shrinking=h1<h0;
    const content=()=>{let s=0; for(const c of el.children) s+=c.offsetHeight; return s;};
    const at0=content();
    const t0=performance.now();
    let hold=null, dir=0, grace=0;
    const pinAt=h=>el.animate([{height:`${h}px`},{height:`${h}px`}],{duration:800});
    const pin=()=>pinAt(h0);
    /* A PAUSED animation still applies its effect, so `a` has to be cancelled
       before the live height can be read -- otherwise every measurement comes
       back as h0 and the guard concludes layout has caught up on its very
       first frame. That mistake froze the Orbit card at 224.77px forever
       (handoff/w6/flip/t1-orbit-repeat.json, before this line existed). */
    const letGo=()=>{ if(hold){hold.cancel(); hold=null;} if(a.playState==='paused') a.cancel(); release(); };
    if(suspect) hold=pin();                       // held before this frame paints
    const tick=()=>{
      if(!el.isConnected){ a.cancel(); letGo(); return; }
      const moved=content()-at0;
      if(hold){
        /* Growth can also arrive before a suspect close starts its clock.
           Keep its paused start height while handing the pin back to FLIP. */
        if(dir===0 && shrinking && moved>1 && a.playState==='paused'){
          a.effect.setKeyframes([{height:`${h0}px`},{height:`${h1+moved}px`}]);
          hold.cancel(); hold=null; a.play();
          requestAnimationFrame(tick); return;
        }
        if(dir===0 && Math.abs(moved)>1){ dir=moved; a.cancel(); }
        if(dir!==0){
          /* Releasing the hold for one measurement lays the page out shorter for
             an instant, and the browser clamps the transcript's scroll to it --
             an upward jump the follow logic would read as the reader leaving.
             Keep the scroll position across the measurement (Chat WOW). */
          const trS=scrollKeyEl('transcript'), s0=trS?trS.scrollTop:null;
          hold.cancel(); hold=null;               // read the truth underneath
          const live=el.getBoundingClientRect().height;
          /* 640ms is a hard stop: the longest layout transition the concept
             runs is 520ms (--spring), so anything still moving past that is
             not a handover this FLIP can wait out. */
          if((dir>0 ? live>=h0-0.5 : live<=h0+0.5) || performance.now()-t0>640){ letGo(); return; }
          hold=pin();
          if(trS&&s0!=null&&Math.abs(trS.scrollTop-s0)>0.5) writeScrollInstant(trS,s0);
        } else if(++grace>5){
          hold.cancel(); hold=null; a.play();
        }
        requestAnimationFrame(tick); return;
      }
      const st=a.playState;
      if(st==='finished'){ letGo(); return; }
      if(st!=='running' && st!=='paused') return; // cancelled by someone else
      if(Math.abs(moved)>1){
        /* Retarget a running close as content grows, keeping its clock and
           easing so the natural-height handover does not expose stale h1. */
        if(st==='running' && shrinking){
          if(moved>1) a.effect.setKeyframes([{height:`${h0}px`},{height:`${h1+moved}px`}]);
          requestAnimationFrame(tick); return;
        }
        const trS=scrollKeyEl('transcript'), s0=trS?trS.scrollTop:null;
        dir=moved; a.cancel();
        /* Direction-aware pin. Pinning at h0 when the content GREW painted
           one frame clipped to the old height -- measured as the reopen's
           black flicker (repro R1: a strip-height band for exactly one
           frame). The cancel+measure happens inside this same rAF callback,
           before style and paint, so pinning at the live height is seamless;
           a SHRINK (the dip this guard exists for) still holds at h0. */
        hold=pinAt(moved>0?el.getBoundingClientRect().height:h0);
        if(trS&&s0!=null&&Math.abs(trS.scrollTop-s0)>0.5) writeScrollInstant(trS,s0);
        requestAnimationFrame(tick); return;
      }
      if(st==='paused') a.play();                 // clock starts on the SECOND frame
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  /* --- scroll custody (T2) ---------------------------------------------
     `.transcript` carries scroll-behavior:smooth (styles.css:153), so every
     programmatic scrollTop write ANIMATES. captureScroll/restoreScroll run
     around every patch, and a capture taken while such an animation is in
     flight records a position the scroller is only passing THROUGH; writing
     that back on the next frame cancels the animation and parks the scroller
     there. Measured at boot: 0 -> 847 -> 116 of 2892 -- the transcript came up
     near the top and stayed there permanently.
     So a commanded scroll registers an INTENT, and capture reports the intent
     instead of the live offset until the scroller arrives or the reader takes
     over. 'end' is a sentinel rather than a number so it stays correct even
     when the patch that ran in between grew the content.
     This is deliberately robust to a scroll still in flight rather than being
     a race the fast path happens to win: the same CSS property has now broken
     two measuring instruments on this project as well as this feature. */
  const scrollIntents=new Map();
  let jumpBottomVisible=false;
  let jumpScrollEl=null;
  let jumpResizeRO=null;
  /* A reader who scrolls owns the scroller. keydown is deliberately NOT in
     this list: typing in the composer is not scrolling, and Ctrl+Enter would
     cancel the very intent the send it triggered had just registered. */
  for(const ev of ['wheel','touchstart'])
    document.addEventListener(ev,()=>scrollIntents.clear(),{passive:true,capture:true});
  function scrollKeyEl(key){ return document.querySelector(`[data-scroll-key="${key}"]`); }

  /* ---- stick-to-bottom follow (Chat WOW M1) ---------------------------
     The transcript follows its bottom edge while the reader is AT the bottom
     (tStick) and never otherwise. Growth -- a streaming reply, a working card
     opening, a card landing -- is observed on .transcript-inner and closed with
     a critically damped glide written as INSTANT scrolls (the element carries
     scroll-behavior:smooth, which would otherwise animate every write and fight
     the next one). Only real input unsticks it: wheel-up, touch, a scrollbar
     drag, or a scrolling key outside a text field. Scroll events we cause are
     not input, so anchoring and clamping never flip the state. */
  let tStick=true, tUserInputAt=0, tDragging=false, tExpectTop=null, tLastTop=null, tLastCh=null, tInputDir=0;
  let glideRAF=0, glideTs=0, glideDragAt=0, tRO=null, tROTarget=null;
  let followTargetFn=null;
  function followTarget(fn){ followTargetFn=typeof fn==='function'?fn:null; }
  const GLIDE_TAU=70;
  const GLIDE_DT_MAX=120;   /* a late frame still advances the glide by the time it took (to 120 ms); at 60 fps nothing changes */
  /* pm7-perf lane C: the transcript, looked up once while it stays in the page. An attribute query walks the whole
     document, and PMConcept7's is tens of thousands of nodes: tEl() alone was 25 ms a second of a Working run on Home
     (CPU profile, Windows), from the glide, the jump pill and the room's checks. Only renderChat makes this element. */
  var tElNode=null;   /* var, as the other state below: no read before its line runs can throw */
  function tEl(){ if(tElNode&&tElNode.isConnected) return tElNode; tElNode=scrollKeyEl('transcript'); return tElNode; }
  function tAtBottom(el){
    el=el||tEl(); if(!el) return true;
    const limit=el.scrollHeight-el.clientHeight;
    /* A close can temporarily exclude its empty height FLIP from the follow.
       Query its endpoint without advancing the close's frame budget. */
    const target=tStick&&followTargetFn?followTargetFn(el,limit,true):null;
    return (target==null?limit:Math.min(limit,target))-el.scrollTop<=24;
  }
  function writeScrollInstant(el,top){ try{ el.scrollTo({top, behavior:'instant'}); }catch(e){ const prev=el.style.scrollBehavior; el.style.scrollBehavior='auto'; el.scrollTop=top; el.style.scrollBehavior=prev; } tExpectTop=el.scrollTop; tLastTop=el.scrollTop; tLastCh=el.clientHeight; followMoved=true; }
  function cancelGlide(){ if(glideRAF){ cancelAnimationFrame(glideRAF); glideRAF=0; } glideTs=0; }
  /* The glide's time constant is real time; a late frame catches up the time it lost instead of falling further behind (P1, 2026-10-23: 302-367 ms on a loaded standalone). */
  function glideStep(ts){
    glideRAF=0;
    const el=tEl(); if(!el||!tStick){ glideTs=0; return; }
    if(followHoldFn&&followHoldFn()){ glideTs=0; return; }
    // Hosted resize drag: the transcript is rewrapping every frame and the glide's reads pay that
    // frame's forced layout in every drag (even Home divider drags). While stuck to the bottom,
    // pin instantly (the same follow target/clamp) and let the normal glide resume after release.
    // The reads themselves are the cost, so during a drag they run on the same 100ms cadence as the
    // chat's other held work: between ticks the step reschedules without touching scroll metrics.
    if(document.body && document.body.classList.contains('pm-resizing')){
      const nowD=performance.now();
      if(nowD-glideDragAt>=100){
        glideDragAt=nowD;
        const limitD=el.scrollHeight-el.clientHeight, targetD=followTargetFn&&followTargetFn(el,limitD);
        const maxD=targetD==null?limitD:Math.min(limitD,targetD);
        if(maxD-el.scrollTop>0.5) writeScrollInstant(el,maxD);
      }
      glideTs=0; glideRAF=requestAnimationFrame(glideStep); return;
    }
    glideDragAt=0;
    const limit=el.scrollHeight-el.clientHeight, target=followTargetFn&&followTargetFn(el,limit);
    const max=target==null?limit:Math.min(limit,target), cur=el.scrollTop, d=max-cur;
    if(target!=null&&d<-.5){ writeScrollInstant(el,max); glideRAF=requestAnimationFrame(glideStep); return; }
    if(d<=0.5){ glideTs=0; followMoved=false; syncJumpBottom(); return; }
    const tn=performance.now(), dt=glideTs?Math.min(GLIDE_DT_MAX,Math.max(1,tn-glideTs)):16.7; glideTs=tn;
    let next;
    if(window.PM56_MOTION&&window.PM56_MOTION.reduced()) next=max;
    else if(d>el.clientHeight*1.25) next=max-el.clientHeight*0.6;   /* far off: close most of it in one frame */
    else next=cur+d*(1-Math.exp(-dt/GLIDE_TAU));
    if(max-next<0.75) next=max;
    writeScrollInstant(el,next);
    /* Integer scroll offsets can round the final subpixel step back to cur forever (2px short at 120Hz). Finish
       that near-bottom settle so the next card starts a fresh glide instead of inheriting this idle one's clock. */
    if(el.scrollTop===cur&&tAtBottom(el)){ writeScrollInstant(el,max); glideTs=0; followMoved=false; syncJumpBottom(); return; }
    glideRAF=requestAnimationFrame(glideStep);
  }
  function kickFollow(){ if(tStick&&!glideRAF&&!workResting()){ glideTs=0; glideRAF=requestAnimationFrame(glideStep); } }   /* (not under PMConcept7's onboarding window: lane C2, armWorkTimer) */
  function followIfSticky(){ kickFollow(); }
  /* pm7-perf lane C: whether the transcript's size, its list's size or its scroll position may have changed since the
     glide last came to rest at the bottom (its observer, a scroll event, a write of ours). A patch's follow (restoreScroll)
     kicks the glide only then: with nothing moved, each kick cost a frame and a forced layout to find it was there. */
  var followMoved=true;
  function kickFollowIfMoved(){
    if(followMoved||(followTargetFn&&(!followTargetFn.active||followTargetFn.active()))) kickFollow();
  }
  /* A turn module may hold the follow for a moment: a card about to fold frees
     far more room than the answer mounting under it needs, so chasing that
     answer first would scroll down only to be clamped back up by the fold. */
  let followHoldFn=null;
  function holdFollow(fn){ followHoldFn=typeof fn==='function'?fn:null; }
  /* ...and may hold the list's height when a working card's FLIP shrinks it,
     so a reader at the bottom is not pulled down with the shrink */
  let workShrinkFn=null;
  function onWorkShrink(fn){ workShrinkFn=typeof fn==='function'?fn:null; }
  /* workFlipGrowth returns {total, el, h0, h1, instant} since F0b (b); the shrink hold reads
     the working-card total, as it did when the growth was a bare number. Comparing the object
     itself with -4 was always false, so the hold never fired and a shrinking card snapped the
     thread down mid-turn (turn-verify "the thread never jumps down mid-turn"). */
  function workFlipped(flips){
    const g=workFlipGrowth(flips), tot=typeof g==='number'?g:((g&&g.total)||0);
    if(tot<-4&&workShrinkFn){
      const tr=tEl(), top=tr?.getBoundingClientRect().top;
      /* A card wholly above the reader needs no room: the bottom clamp absorbs its shrink and keeps the visible
         tail still. Holding its old height instead moves that tail up through the FLIP, then down as room expires. */
      const visibleShrink=!tr||(flips||[]).some(f=>{
        const card=f.el.closest('.working-card');
        return card&&f.h1<f.h0&&(lastInTranscript(card)||card.getBoundingClientRect().bottom>top);
      });
      if(visibleShrink){ try{ workShrinkFn(-tot); }catch(e){} }
    }
    return g;
  }
  function stickToBottom(instant){
    tStick=true; followMoved=true;
    const el=tEl();
    if(instant&&el){ cancelGlide(); writeScrollInstant(el,el.scrollHeight); requestAnimationFrame(()=>{ const e2=tEl(); if(e2&&tStick) writeScrollInstant(e2,e2.scrollHeight); syncJumpBottom(); }); return; }
    kickFollow();
  }
  function armFollowObserver(){
    const el=tEl(), inner=el&&el.querySelector('.transcript-inner');
    if(inner===tROTarget) return;
    if(tRO){ tRO.disconnect(); tRO=null; }
    tROTarget=inner;
    if(inner){ tRO=new ResizeObserver(()=>{ followMoved=true; kickFollow(); }); tRO.observe(inner); tRO.observe(el); }
  }
  function inTranscript(t){ return !!(t&&t.closest&&t.closest('[data-scroll-key="transcript"]')); }
  const T_SCROLL_KEYS=new Set(['PageUp','PageDown','ArrowUp','ArrowDown','Home','End',' ']);
  const T_UP_KEYS=new Set(['PageUp','ArrowUp','Home']);
  document.addEventListener('wheel',e=>{ if(!inTranscript(e.target)) return; tUserInputAt=performance.now(); tInputDir=e.deltaY<0?-1:1; if(e.deltaY<0){ tStick=false; cancelGlide(); } },{passive:true,capture:true});
  document.addEventListener('touchstart',e=>{ if(!inTranscript(e.target)) return; tUserInputAt=performance.now(); tInputDir=0; tStick=false; cancelGlide(); },{passive:true,capture:true});
  document.addEventListener('keydown',e=>{
    const a=document.activeElement;
    if(a&&(a.tagName==='TEXTAREA'||a.tagName==='INPUT'||a.tagName==='SELECT'||a.isContentEditable)) return;
    if(!T_SCROLL_KEYS.has(e.key)) return;
    tUserInputAt=performance.now();
    tInputDir=T_UP_KEYS.has(e.key)?-1:1;
    if(T_UP_KEYS.has(e.key)){ tStick=false; cancelGlide(); }
  },{capture:true});
  document.addEventListener('pointerdown',e=>{
    const el=tEl(); if(!el||e.target!==el) return;
    const r=el.getBoundingClientRect();
    if(e.clientX>r.left+el.clientWidth){ tDragging=true; tUserInputAt=performance.now(); tStick=false; cancelGlide(); }
  },{capture:true});
  document.addEventListener('pointerup',()=>{ if(tDragging){ tDragging=false; tUserInputAt=performance.now(); followMoved=true; const el=tEl(); if(el) tStick=tAtBottom(el); } },{capture:true});
  function scrollTargets(scope=document){
    const out=[...scope.querySelectorAll('[data-scroll-key]')];
    for(let el=scope.nodeType===1?scope:null;el;el=el.parentElement) if(el.hasAttribute('data-scroll-key')) out.push(el);
    return [...new Set(out)];
  }
  function snapScroll(scope=document){ const out={}; scrollTargets(scope).forEach(el=>{ out[el.dataset.scrollKey]=el.scrollTop; }); return out; }
  /* A patch that removes content is laid out once at the shorter height before
     the height FLIP pins the old height back, and the browser clamps the
     transcript's scroll during that one layout -- an upward jump nobody asked
     for, which the follow logic would read as the reader leaving. With the FLIP
     installed the old height is back, so the pre-patch position is valid again:
     restore it (as our own write) and let the FLIP's shrink move the bottom. */
  function keepTopBefore(){ const el=tEl(); return el?el.scrollTop:null; }
  function keepTopAfter(pre,post){
    const el=tEl(); if(!el||pre==null) return;
    if(el.scrollTop<pre-0.5){ const max=el.scrollHeight-el.clientHeight; writeScrollInstant(el,Math.min(pre,max)); if(post) post.transcript=el.scrollTop; }
  }
  /* F0b (b), cleared by Chat WOW: the follower was hard-wired to .working-card. It now also
     serves the pmx transcript surfaces. `total` is the working-card growth exactly as before
     (the working-card path is unchanged); `el/h0/h1` is the flip with the largest height
     change inside any follow host, which restoreScroll hands to the follower.
     IMPACT A2-18: the pmx part of the host list is PM56_PMX.SURFACES (pmx-system.js), the one
     list of pmx transcript surfaces, read at call time. FOLLOW_PMX_FALLBACK is the spec's list
     (DESIGN-SPEC 4.5), used only when pmx-system.js is absent. Entries are class names
     ('pmx-run') or selectors ('.sched-card.pmx-bubble'); an unusable list falls back. */
  const FOLLOW_PMX_FALLBACK=['pmx-run','pmx-receipt','pmx-note','pmx-files','pmx-bubble'];
  let followHostsFor=null, followHostsSel='';
  function followHosts(){
    const S=window.PM56_PMX&&window.PM56_PMX.SURFACES;
    const list=Array.isArray(S)&&S.length?S:FOLLOW_PMX_FALLBACK;
    const key=list.join('|');
    if(key!==followHostsFor){
      const toSel=l=>['.working-card'].concat(l.map(x=>String(x).trim()).filter(Boolean).map(x=>/^-?[A-Za-z_][\w-]*$/.test(x)?'.'+x:x)).join(', ');
      let sel=toSel(list);
      try{ document.documentElement.matches(sel); }catch(e){ sel=toSel(FOLLOW_PMX_FALLBACK); }
      followHostsFor=key; followHostsSel=sel;
    }
    return followHostsSel;
  }
  function workFlipGrowth(flips){
    let g=0, big=null;
    /* Review cycle 1: under reduced motion no FLIP ran and flipHeights measured the instant
       changes instead (flips.instant). They name the pmx card to follow; `total` stays the
       animated working-card growth only, so the working-card path is exactly as before. */
    const instant=!!(flips&&!flips.length&&flips.instant&&flips.instant.length);
    const list=instant?flips.instant:flips;
    if(!list||!list.length) return {total:0, el:null, h0:0, h1:0};
    const hosts=followHosts();
    for(const f of list){
      const host=f.el.closest&&f.el.closest(hosts); if(!host) continue;
      if(host.classList.contains('working-card')&&!instant) g+=f.h1-f.h0;
      if(!big||Math.abs(f.h1-f.h0)>Math.abs(big.h1-big.h0)) big=f;
    }
    return {total:g, el:big?big.el:null, h0:big?big.h0:0, h1:big?big.h1:0, instant};
  }
  function transcriptAwayFromBottom(){
    const el=tEl();
    if(!el) return false;
    const max=el.scrollHeight-el.clientHeight;
    if(max<=4) return false;
    return !tAtBottom(el);
  }
  var jumpBtnNode=null;
  function syncJumpBottom(){
    const on=transcriptAwayFromBottom();
    jumpBottomVisible=on;
    /* pm7-perf lane C: kept while it stays in the page (a whole-document query each call; see tEl) */
    const btn=jumpBtnNode&&jumpBtnNode.isConnected?jumpBtnNode:(jumpBtnNode=document.querySelector('.jump-bottom'));
    if(btn) btn.classList.toggle('is-visible', on);
  }
  function onTranscriptScroll(){
    /* Stickiness: our own glide writes never change it. Arriving at the bottom
       re-engages it. Leaving the bottom disengages it when it follows real input
       or when something else moved the view UP -- a jump to a search result, a
       scrollIntoView -- which is a reader going somewhere. Browser scroll
       anchoring is switched off for the transcript (turn-stage.css): it moved the
       view up when a card above shrank, which this rule would misread. */
    const el=tEl();
    followMoved=true;
    if(el){
      const top=el.scrollTop, prev=tLastTop, ch=el.clientHeight, lastCh=tLastCh; tLastTop=top; tLastCh=ch;
      const ours=tExpectTop!=null&&Math.abs(top-tExpectTop)<=1;
      if(!ours){
        tExpectTop=null;
        const recent=tDragging||performance.now()-tUserInputAt<700;
        /* The view taller by as much as it moved up is the browser lowering scrollTop to the new maximum, not a
           reader going somewhere. When a demo run starts the composer's dock gives the transcript 20px and the
           bottom padding grows 40px in the same frame; the clamp's event is read after both, 40px from the bottom,
           and dropped the reader out of follow (hosted, reduced motion, boot run). */
        const clamped=lastCh!=null&&prev!=null&&ch>lastCh&&prev-top<=ch-lastCh+1;
        /* an upward gesture never re-engages follow in its own first frames,
           while the view is still within reach of the bottom */
        if(tAtBottom(el)){ if(!(recent&&tInputDir<0)) tStick=true; }
        else if(recent||(prev!=null&&top<prev-8&&!clamped)){ tStick=false; cancelGlide(); }
      }
    }
    syncJumpBottom();
    requestAnimationFrame(syncJumpBottom);
  }
  function armJumpBottomListener(){
    const tr=scrollKeyEl('transcript');
    if(tr===jumpScrollEl) return;
    if(jumpScrollEl) jumpScrollEl.removeEventListener('scroll', onTranscriptScroll);
    if(jumpResizeRO){ jumpResizeRO.disconnect(); jumpResizeRO=null; }
    jumpScrollEl=tr;
    if(tr){
      tr.addEventListener('scroll', onTranscriptScroll, {passive:true});
      let jumpTrail=null, jumpLast=0;
      jumpResizeRO=new ResizeObserver(()=>{
        // During a hosted resize drag the transcript box changes every frame; the jump pill may lag
        // one 100ms cadence (same rule as runChromeSync) instead of reading scroll metrics per frame.
        if(document.body && document.body.classList.contains('pm-resizing')){
          if(performance.now()-jumpLast<100){ if(!jumpTrail) jumpTrail=setTimeout(()=>{jumpTrail=null;jumpLast=performance.now();syncJumpBottom();},100); return; }
        }
        jumpLast=performance.now(); syncJumpBottom();
      });
      jumpResizeRO.observe(tr);
    }
  }
  function scrollToEnd(key,instant=false){
    if(key==='transcript'){ stickToBottom(instant); syncJumpBottom(); return; }
    scrollIntents.set(key,{to:'end',at:performance.now()});
    requestAnimationFrame(()=>{
      const el=scrollKeyEl(key);
      if(!el){ scrollIntents.delete(key); return; }
      if(instant){
        const prev=el.style.scrollBehavior; el.style.scrollBehavior='auto';
        el.scrollTop=el.scrollHeight; el.style.scrollBehavior=prev;
      } else el.scrollTop=el.scrollHeight;
      if(key==='transcript') syncJumpBottom();
      const settle=()=>{
        const cur=scrollIntents.get(key); if(!cur||cur.to!=='end') return;   // reader took over
        const e2=scrollKeyEl(key);
        if(!e2){ scrollIntents.delete(key); return; }
        /* Arrived, or out of time. 1600ms is past the longest smooth scroll
           this transcript can run; an intent that outlived its own animation
           would keep dragging the reader back to the bottom. */
        if(e2.scrollHeight-e2.clientHeight-e2.scrollTop<=2 || performance.now()-cur.at>1600){
          scrollIntents.delete(key); if(key==='transcript') syncJumpBottom(); return;
        }
        requestAnimationFrame(settle);
      };
      requestAnimationFrame(settle);
    });
  }
  function captureScroll(scope=document){
    const out={};
    scrollTargets(scope).forEach(el=>{
      const k=el.dataset.scrollKey, intent=scrollIntents.get(k);
      out[k]=(k==='transcript'&&tStick)?'follow':intent?intent.to:el.scrollTop;
    });
    /* A reader inside History needs its rows anchored, not the card's outer
       height: the live stage can regroup above them without resizing the card.
       A following reader still belongs to the bottom glide. */
    const tr=tEl();
    if(tr&&(scope===document||tr.contains(scope)||scope.contains(tr))&&!tStick&&!scrollIntents.has('transcript')){
      const vr=tr.getBoundingClientRect();
      const history=[...tr.querySelectorAll('.working-card:not(.is-done) .work-history')].find(el=>{
        const r=el.getBoundingClientRect();
        const visible=Math.min(r.bottom,vr.bottom)-Math.max(r.top,vr.top);
        /* A sliver at either edge must not move the text outside History.
           Its own entrance slide belongs to History, not to scroll custody. */
        return r.bottom>vr.top&&visible>=vr.height/2
          &&!el.getAnimations().some(a=>a.animationName==='details-open'&&(a.playState==='running'||a.pending));
      });
      if(history) out.workHistory={el:history,y:history.getBoundingClientRect().top,input:tUserInputAt};
    }
    return out;
  }
  let workHistoryAnchor=null;
  function anchorWorkHistory(pos){
    if(!pos||!pos.el.isConnected||tStick||scrollIntents.has('transcript')||pos.input!==tUserInputAt) return false;
    const el=pos.el, tr=el.closest('[data-scroll-key="transcript"]');
    if(!tr||el.closest('.working-card.is-done')
       ||el.getAnimations().some(a=>a.animationName==='details-open'&&(a.playState==='running'||a.pending))) return false;
    if(workHistoryAnchor&&workHistoryAnchor.el===el&&workHistoryAnchor.input===pos.input
       &&Math.abs(tr.scrollTop-workHistoryAnchor.scroll)<=1){
      workHistoryAnchor.at=performance.now(); return true;
    }
    const anchor=workHistoryAnchor={...pos,scroll:tr.scrollTop,at:performance.now()};
    let still=0, last=el.getBoundingClientRect().top+tr.scrollTop;
    const tick=()=>{
      if(workHistoryAnchor!==anchor) return;
      if(!el.isConnected||!tr.isConnected||el.closest('.working-card.is-done')||tStick||scrollIntents.has('transcript')||anchor.input!==tUserInputAt
         ||el.getAnimations().some(a=>a.animationName==='details-open'&&(a.playState==='running'||a.pending))
         ||Math.abs(tr.scrollTop-anchor.scroll)>1){
        workHistoryAnchor=null; return;
      }
      const r=el.getBoundingClientRect(), contentY=r.top+tr.scrollTop;
      if(Math.abs(contentY-last)>.25){ still=0; last=contentY; }else still++;
      /* Absorb layout AND the existing move FLIP in the same paint. Own writes
         keep scroll events from mistaking this correction for reader input. */
      if(Math.abs(r.top-anchor.y)>.25) writeScrollInstant(tr,tr.scrollTop+r.top-anchor.y);
      anchor.scroll=tr.scrollTop;
      const elapsed=performance.now()-anchor.at;
      if(elapsed<1100&&(elapsed<420||still<6)) requestAnimationFrame(tick);
      else workHistoryAnchor=null;
    };
    tick();
    return true;
  }
  function restoreScroll(pos,opts){
    const history=pos&&pos.workHistory, tr=history&&history.el.closest('[data-scroll-key="transcript"]');
    const keepHistory=!!(tr&&!(opts&&opts.wasFollowing)&&!history.el.closest('.working-card.is-done')
      &&history.y<=tr.getBoundingClientRect().top+1);
    if(opts&&opts.still&&!keepHistory) workHistoryAnchor=null;
    const historyAnchored=(!(opts&&opts.still)||keepHistory)&&anchorWorkHistory(history);
    requestAnimationFrame(()=>{
      scrollTargets(opts&&opts.scope||document).forEach(el=>{
        const v=pos?pos[el.dataset.scrollKey]:null;
        if(v==null) return;
        if(el.dataset.scrollKey==='transcript'&&historyAnchored&&workHistoryAnchor) return;
        if(v==='follow'){ kickFollowIfMoved(); return; }
        /* The reader moved between the patch and this frame: their position
           wins over the one captured before the patch. */
        const post=opts&&opts.post;
        if(typeof v==='number'&&post&&post[el.dataset.scrollKey]!=null&&Math.abs(el.scrollTop-post[el.dataset.scrollKey])>0.5) return;
        if(v==='end'){
          /* A commanded scroll owns this scroller. Re-aim it at the bottom --
             the patch may have grown the content out from under the animation --
             and leave scroll-behavior alone so it keeps travelling smoothly
             instead of being snapped there. */
          el.scrollTop=el.scrollHeight; return;
        }
        /* A restore re-applies a position; it is never a journey to one. Left
           smooth, the restore is itself an in-flight scroll for the NEXT render
           to misread, which is how one stale capture became permanent. */
        const prev=el.style.scrollBehavior;
        el.style.scrollBehavior='auto';
        el.scrollTop=v;
        el.style.scrollBehavior=prev;
      });
      /* T6: .working-body[data-flip] animates height over ~320ms, so a one-shot
         delta (measured while the FLIP is paused at h0) under-absorbs. Follow
         the live card height for one FLIP window and fold each frame's growth
         into scrollTop so a hovered message stays under the cursor.
         Clock-only ticks (|Δh| < 1px) must NOT start a new 420ms follower —
         that fights the user's wheel for nearly the entire 500ms tick period. */
      const startH=opts&&opts.workH;
      const grow=opts&&opts.workGrow;
      const workGrow=typeof grow==='number'?grow:((grow&&grow.total)||0);
      /* a demo tail's reveal (settleWorkGate) keeps the text above the finished card still: no follower */
      let following=!!(opts&&opts.still)||!!(historyAnchored&&workHistoryAnchor);
      /* P1: the working body's FLIP is holding it at its OLD height when this
         runs, so the live card height alone never showed the change and the
         follower never started; the FLIP's own target delta does. A reader
         who is stuck to the bottom is served by the follow glide instead. */
      if(startH!=null&&!tStick&&!following){
        const card=workCardByKey(opts&&opts.workKey);
        const hNow=card?card.getBoundingClientRect().height:startH;
        /* Reader-position anchoring (2026-10-23): the follower keeps what sits BELOW the card still. With nothing
           below it -- a live turn's card, a demo run whose later turns are held -- what a reader who scrolled up is
           reading is ABOVE the card, and folding the card's change into scrollTop moved exactly that text, by every
           subject (70px swings at 0.78px/ms, measured at a 442px column). The reader's text keeps its place and the
           card changes at its own foot instead. */
        if(Math.abs(hNow-startH)>=1||Math.abs(workGrow)>=1){
          /* OBS-1: keep still only what a reader BELOW the card's top is reading; a reader above it reads text the card's
             change does not move (the card changes at its own foot) */
          const trEl=tEl(), vr=trEl?trEl.getBoundingClientRect():null, cr=card?card.getBoundingClientRect():null;
          const readerInOrBelow=!!(vr&&cr&&cr.top<=vr.top+1);
          if(card&&!lastInTranscript(card)&&readerInOrBelow) followWorkCardHeight(startH,null,false,opts&&opts.workKey);
          following=true;
        }
      }
      /* F0b (b): a pmx surface (PM56_PMX.SURFACES) whose flip changed height. Its FLIP
         is still holding it at h0 in this frame, so the host's height now is its old height.
         Same three rules: never for a reader stuck to the bottom, never for a clock-only
         change (|dh| < 1px), and the follower only anchors what sits below the card. */
      const flipEl=grow&&typeof grow==='object'?grow.el:null;
      if(!following&&!tStick&&flipEl&&flipEl.isConnected&&Math.abs(grow.h1-grow.h0)>=1){
        const host=flipEl.closest(followHosts());
        /* Review cycle 1: under reduced motion nothing holds the card at h0, so its old height
           is its height now less the change flipHeights measured, and the follower's first
           step runs in this frame. */
        if(host&&!host.classList.contains('working-card')) followWorkCardHeight(host.getBoundingClientRect().height-(grow.instant?grow.h1-grow.h0:0), flipEl, grow.instant);
      }
      syncJumpBottom();
    });
  }
  /* true when nothing with a height follows this card's transcript item */
  function lastInTranscript(el){
    let item=el;
    while(item&&item.parentElement&&!item.parentElement.classList.contains('transcript-inner')) item=item.parentElement;
    if(!item||!item.parentElement) return false;
    for(let s=item.nextElementSibling;s;s=s.nextElementSibling) if(s.getBoundingClientRect().height>0) return false;
    return true;
  }
  function workCardByKey(key){ return key?document.querySelector(`.working-card[data-k="${CSS.escape(key)}"]`):(document.querySelector('.working-card:not(.is-done)')||document.querySelector('.working-card')); }
  function followWorkCardHeight(startH, flipEl, sync, cardKey){
    const hosts=flipEl?followHosts():null;
    /* This anchors what sits BELOW a card whose height changes, for a reader
       scrolled away. A reader stuck to the bottom is the glide's: anchoring
       there fought it, and fought the room a folding card holds for its answer
       (turn-stream.js), scrolling the thread up by the card's shrink. */
    if(startH==null||scrollIntents.has('transcript')||tStick) return;
    const tr=document.querySelector('[data-scroll-key="transcript"]');
    if(!tr) return;
    /* Absolute target from the restored scroll baseline — relative += compounds
       with Chromium scroll anchoring while .working-body FLIPs and overshoots. */
    const baseScroll=tr.scrollTop;
    const prevAnchor=tr.style.overflowAnchor;
    tr.style.overflowAnchor='none';
    let cancelled=false;
    const cancel=()=>{cancelled=true; tr.style.overflowAnchor=prevAnchor;};
    document.addEventListener('wheel',cancel,{once:true,passive:true,capture:true});
    document.addEventListener('touchstart',cancel,{once:true,passive:true,capture:true});
    const t0=performance.now();
    let lastH=startH, still=0;
    const tick=()=>{
      if(cancelled||scrollIntents.has('transcript')||!tr.isConnected){
        tr.style.overflowAnchor=prevAnchor; return;
      }
      /* F0b (b): with an element, follow the card that holds it; without, the working card. */
      const card=flipEl?(flipEl.isConnected?flipEl.closest(hosts):null):workCardByKey(cardKey);
      if(!card){ tr.style.overflowAnchor=prevAnchor; return; }
      const h=card.getBoundingClientRect().height;
      const cr=card.getBoundingClientRect(), vr=tr.getBoundingClientRect();
      if(cardKey?cr.top<=vr.top+1:cr.top<vr.bottom){
        const target=baseScroll+(h-startH);
        if(Math.abs(tr.scrollTop-target)>0.5){
          const prev=tr.style.scrollBehavior;
          tr.style.scrollBehavior='auto';
          tr.scrollTop=target;
          tr.style.scrollBehavior=prev;
        }
      }
      /* Follow until the card has been still for six frames (the FLIP and its
         guard can run to ~640ms), with a hard stop at 1100ms. */
      if(Math.abs(h-lastH)>0.25){ lastH=h; still=0; } else still++;
      const el=performance.now()-t0;
      if(el<1100 && (el<360 || still<6)) requestAnimationFrame(tick);
      else tr.style.overflowAnchor=prevAnchor;
    };
    /* Review cycle 1: `sync` (a pmx card under reduced motion, from restoreScroll's frame) runs
       the first step now. The change is already laid out and no FLIP holds it, so waiting a
       frame painted the reader's content moved by the full change for one frame. */
    if(sync) tick(); else requestAnimationFrame(tick);
  }
  // The lens is an in-flow sibling, never a positioned transcript overlay.
  function renderInlineLens(){
    const content=extReplace('contextLensInline',{},'');
    return content ? `<div class="lens-inline" data-k="lens-inline">${content}</div>` : '';
  }
  function syncInlineLens(){
    /* pm7-perf lane C: kept while it stays in the page (a whole-document query on every overlay render; see tEl) */
    const dock=lensDockNode&&lensDockNode.isConnected?lensDockNode:(lensDockNode=document.querySelector('.lens-dock'));
    if(!dock)return;
    const html=renderInlineLens();
    /* Mounting the in-flow controls moves the transcript's viewport before
       renderApp captures it. Absorb that displacement in this patch; waiting
       for the follow glide paints a full dock-height drop, then pulls it back. */
    const tr=html&&!dock.firstElementChild?tEl():null;
    const top=tr?tr.getBoundingClientRect().top:0, scroll=tr?tr.scrollTop:0;
    pmPatch(dock,html);
    dock.classList.toggle('is-open',!!dock.firstElementChild);
    if(tr&&dock.firstElementChild){
      const dy=tr.getBoundingClientRect().top-top;
      if(Math.abs(dy)>0.5) writeScrollInstant(tr,scroll+dy);
    }
  }
  let lastOverlayPayload='';
  var lensDockNode=null;
  function renderOverlays(opts){
    const root=document.getElementById('pmOverlayRoot');
    /* F0b (IMPACT A1-36): a scoped picker opened from a sheet goes with that sheet. Closing the
       sheet (x, Cancel, Save, Start) while its picker was open left the 560 px menu hanging at
       the window's left edge, anchored to nothing, and the next Escape went to it. */
    if(state.menu&&state.menu.scopedPicker&&state.menu.fromDialog&&(!state.dialog||state.dialog.type!==state.menu.fromDialog)){ state.menu=null; scopedPicker=null; }
    const parts=[];
    if(state.historyMode==='floating') parts.push(`<aside class="history-flyout" data-history-variant="${state.variants[1]}">${renderHistoryContent(true)}</aside>`);
    if(state.context.details) parts.push(renderContextDrawer());
    if(state.dialog) parts.push(renderDialog());
    if(state.menu) parts.push(renderMenu());
    syncInlineLens();
    /* Hover tips are synced after the patch so tip-only updates can avoid
       re-patching menus/drawers (which live in this same overlay root). */
    if(state.toast.length) parts.push(`<div class="toast-stack">${state.toast.slice(-3).map(t=>`<div class="toast"><strong>${esc(t.title)}</strong><span>${esc(t.detail||'')}</span></div>`).join('')}</div>`);
    const payload=parts.join('');
    /* Work ticks re-enter renderApp every 500ms. Re-patching an unchanged
       overlay root fires pointerout on hovered chrome and blinks tips. */
    const menuSig=state.menu?`${state.menu.type}|${state.menu.anchor}`:'';
    const patched=payload!==lastOverlayPayload;
    if(patched){
      lastOverlayPayload=payload;
      const held=holdMenuPlacement(root, menuSig);
      pmPatch(root,payload);
      restoreMenuPlacement(root, held);
    }
    lastMenuSig=menuSig;
    syncHoverCard();
    if(HOSTED&&patched)window.PM56_PROJECT_HISTORY?.sync();
    runAfterRender('overlay',{patched});
    /* pm7-perf lane C: a work tick that changed nothing drawn, with no menu or hover card to place, takes no frame:
       what is left (the sprouts, syncChatDock) reads only what that tick did not touch. With a menu or a card open the
       tick still re-places it, as every tick did. */
    if(patched||!(opts&&opts.still)||state.menu||state.hover) requestAnimationFrame(positionOverlays);
  }
  /* F0b (e), the model-menu fold fix (DESIGN-SPEC 10.1 e; brief C.5, D-16). The 13th model
     was never below reach: scrollIntoView brings kimi-k3-turbo into the list. What missed was
     the click. Moving onto a model row opens its effort sidecar (setSubmenu -> this render),
     and pmSyncAttrs rewrites the root menu's style from the template (height only), deleting
     the left/top positionOverlays wrote. positionOverlays runs on the next frame, so for the
     rest of this one the menu sits at its static position (x ~ 0) and a mousedown that
     arrives in that window lands on whatever is under it (the sheet), closing the menu with
     nothing picked. menus.js repairs exactly this for the sidecar lane; this is the same
     repair for the root lane: when the SAME menu is re-patched (not an open, not another
     menu reusing the node), put its last placement back at once. Nothing is measured here,
     so the sprout's measurement rules are untouched, and positionOverlays still re-places it
     on the next frame. */
  let lastMenuSig='';
  function holdMenuPlacement(root, sig){
    if(!sig||sig!==lastMenuSig) return null;
    /* the root menu and its sidecar (whose template has no style at all) */
    return ['root-menu','sidecar'].map(lane=>root.querySelector(`:scope > [data-overlay="${lane}"]`)).filter(el=>el&&el.style.left)
      .map(el=>({el, left:el.style.left, top:el.style.top, bottom:el.style.bottom,
        ox:el.style.getPropertyValue('--origin-x'), oy:el.style.getPropertyValue('--origin-y')}));
  }
  function restoreMenuPlacement(root, held){
    for(const h of held||[]){
      if(h.el.parentNode!==root) continue;
      const s=h.el.style;
      if(!s.left) s.left=h.left;
      if(!s.top&&h.top) s.top=h.top;
      if(!s.bottom&&h.bottom) s.bottom=h.bottom;
      if(h.ox&&!s.getPropertyValue('--origin-x')) s.setProperty('--origin-x',h.ox);
      if(h.oy&&!s.getPropertyValue('--origin-y')) s.setProperty('--origin-y',h.oy);
    }
  }

  /* Text hover tips stay available while a menu/drawer is open (those surfaces
     carry tip anchors). Activity hover cards still yield to an open menu. */
  function hoverCardAllowed(){
    if(!state.hover) return false;
    if(state.hover.type==='text') return true;
    if(state.hover.type==='activity') return !state.menu;
    return false;
  }
  /* D4 holds the Processes icon while its card is open; every way a card closes (pointer, focus, Escape, a click)
     ends here, so a card on Processes that gives way repaints the bar once, and a quiet thread's icon goes (A13) */
  let procHover=false;
  function syncHoverCard(){
    const nowProc=!!(state.hover&&state.hover.type==='activity'&&state.hover.domain==='processes');
    if(procHover&&!nowProc&&!(state.activity.open&&state.activity.domain==='processes')) requestAnimationFrame(()=>renderApp());
    procHover=nowProc;
    const root=document.getElementById('pmOverlayRoot');
    if(!root) return;
    let el=root.querySelector(':scope > [data-overlay="hover"]');
    if(!hoverCardAllowed()){
      if(el){ el.remove(); }
      return;
    }
    const html=renderHoverCard();
    if(!html){ if(el){ el.remove(); } return; }
    const wrap=document.createElement('div');
    wrap.innerHTML=html;
    const next=wrap.firstElementChild;
    if(!next){ if(el){ el.remove(); } return; }
    /* Remount only when the tip identity changes. Same key with updated copy
       (e.g. live Orbit disc status) patches text in place so the card does
       not blink across work ticks. */
    const idSig=(state.hover.type||'')+'|'+(state.hover.key||state.hover.domain||'');
    next.dataset.hoverSig=idSig;
    if(!el){
      root.appendChild(next);
      el=next;
    } else if(el.dataset.hoverSig!==idSig){
      el.replaceWith(next);
      el=next;
    } else {
      /* Same tip identity: refresh copy without remounting the card. A keyed patch, not innerHTML, so the nodes
         (and the neon acts and rhythms running inside them) survive the work tick. */
      pmPatchChildren(el,next);
    }
    positionHoverCard(el);
  }
  let lastPointer={x:0,y:0};
  function retainHoverAfterRender(){
    if(!state.hover||state.hover.type!=='text') return;
    const key=state.hover.key||'';
    const under=document.elementFromPoint(lastPointer.x,lastPointer.y);
    const tip=under&&under.closest&&under.closest('[data-hover-tip]');
    /* A focus-opened tip has no pointer over its anchor; it survives while
       focus stays inside the anchor. */
    const anchor=document.querySelector(`[data-hover-key="${CSS.escape(key)}"]`);
    const focused=!!(anchor&&anchor.contains(document.activeElement));
    if((tip&&(tip.dataset.hoverKey||'')===key)||focused){
      state.hover.tip=(tip&&(tip.dataset.hoverKey||'')===key?tip.dataset.hoverTip:anchor.dataset.hoverTip)||state.hover.tip;
      syncHoverCard();
      requestAnimationFrame(()=>positionHoverCard());
    } else {
      /* The hovered control may have moved or been replaced by a layout
         transition (notably pin/unpin). A text tip without the pointer over
         its matching anchor is stale and must not follow the new control. */
      state.hover=null;
      syncHoverCard();
    }
  }
  function positionHoverCard(el){
    el=el||document.querySelector('#pmOverlayRoot > [data-overlay="hover"]');
    if(!el||!hoverCardAllowed()) return;
    const anchor=state.hover.type==='text'
      ? document.querySelector(`[data-hover-key="${CSS.escape(state.hover.key||'')}"]`)
      : document.querySelector(`[data-hover-domain="${CSS.escape(state.hover.domain)}"]`);
    if(anchor&&el){
      /* The card's layout size, not its rect: an entrance that scales the card (NieR's intel unfold starts at scale
         1 .08 from the top) would place it a sliver tall above the anchor and then unfold it over the anchor. */
      const ar=anchor.getBoundingClientRect(),r={width:el.offsetWidth,height:el.offsetHeight};
      let left=clamp(ar.left+ar.width/2-r.width/2,8,window.innerWidth-r.width-8);
      let top=ar.top-r.height-8;
      if(top<8) top=ar.bottom+8;
      el.style.left=`${left}px`;
      el.style.top=`${clamp(top,8,window.innerHeight-r.height-8)}px`;
    } else if(!anchor&&el&&state.hover.type==='text'){
      state.hover=null;
      el.remove();
    }
  }
  /* F3-523 residence gate: the residence timer fires first; the tip opens only
     if the pointer also held still for the last TIP_STILL_MS. Drift past the
     deadline re-arms the still remainder instead of opening, so a pointer that
     never settles never opens a tip. */
  function tipTryOpen(){
    const p=tipPending;
    if(!p) return;
    const under=document.elementFromPoint(lastPointer.x,lastPointer.y);
    if(!p.el.isConnected||!(under&&p.el.contains(under))){ tipPending=null; return; }
    const held=performance.now()-p.stillSince;
    if(held>=TIP_STILL_MS){
      tipPending=null;
      state.hover={type:'text',tip:p.tipText,key:p.key};
      /* Tip-only: do not re-patch menus/drawers in #pmOverlayRoot. */
      syncHoverCard();
      requestAnimationFrame(()=>positionHoverCard());
    } else {
      hoverTimer=setTimeout(tipTryOpen,Math.max(0,TIP_STILL_MS-held));
    }
  }

  const PERSONA_CATALOG=[
    ['Product Manager','Product planning and coordination'], ['Architect','Architecture and trade-offs'],
    ['Implementer','Code and tests'], ['Reviewer','Independent review'],
    ['Teacher','Explanations and guidance'], ['Wonderer','Adjacent ideas and research'],
    ['Critical Advisor','Read-only second opinion']
  ];
  let scopedPicker=null;
  function pickerSelection(){ return state.menu?.scopedPicker && scopedPicker ? scopedPicker.value : state; }
  function pickerAnchor(button){
    if(!button.dataset.menuAnchor) button.dataset.menuAnchor=uid('picker');
    return button.dataset.menuAnchor;
  }
  /* A second click on the same sheet picker (model, Persona, choice) closes it.
     The trigger sits outside the menu, so the outside-click close never sees it,
     and openMenu used to reopen in place. A different anchor still switches. */
  function scopedPickerToggled(type,button){
    const a=button&&button.dataset&&button.dataset.menuAnchor;
    if(a&&state.menu&&state.menu.scopedPicker&&state.menu.type===type&&state.menu.anchor===a){closeMenu();return true;}
    return false;
  }
  function pickerExpandedAttr(anchor){
    const open=!!(state.menu&&state.menu.scopedPicker&&state.menu.anchor===anchor);
    return `aria-haspopup="listbox" aria-expanded="${open?'true':'false'}"`;
  }
  function beginScopedPicker(type,button,value,onChange){
    if(scopedPickerToggled(type,button))return;
    scopedPicker={type,value:{model:value.model||state.model,effort:value.effort||'',fast:!!value.fast,persona:value.persona||state.persona},onChange};
    state.modelSearch=''; state.modelProvider='all';
    openMenu(type,pickerAnchor(button),{scopedPicker:true});
  }
  function handleScopedPickerAction(a,btn,e){
    if(!state.menu?.scopedPicker||!scopedPicker)return false;
    if(a==='shared-choice-pick' && scopedPicker.type==='choice'){
      const session=scopedPicker, option=session.options.find(x=>String(x.value)===btn.dataset.value);
      if(option){closeMenu();session.onChange(option.value);} return true;
    }
    if(!['set-model','set-effort','toggle-fast','set-persona'].includes(a))return false;
    e.stopPropagation();
    const session=scopedPicker, value=session.value;
    if(a==='set-persona'){
      value.persona=btn.dataset.value;
      session.onChange({...value}); closeMenu(); return true;
    }
    const id=a==='set-model'?btn.dataset.value:btn.dataset.model;
    const model=D.models.find(x=>x.id===id); if(!model)return true;
    value.model=id;
    if(!model.efforts.includes(value.effort))value.effort='';
    if(!model.fast)value.fast=false;
    if(a==='set-effort')value.effort=btn.dataset.value;
    if(a==='toggle-fast')value.fast=!value.fast;
    session.onChange({...value});
    if(a==='set-model')setSubmenu('model:'+id);else renderOverlays();
    return true;
  }
  function renderSharedChoice(){
    if(!scopedPicker || scopedPicker.type!=='choice')return '';
    const q=(state.menu.query||'').toLowerCase(),session=scopedPicker;
    const options=session.options.filter(o=>(o.label+' '+(o.description||'')).toLowerCase().includes(q));
    return `<div class="menu-head"><strong>${esc(session.title)}</strong></div><div class="menu-search"><label class="input-wrap">${icon('search',12)}<input data-input="shared-choice-search" value="${esc(state.menu.query||'')}" placeholder="Find an option…"></label></div><div class="shared-choice-list">${options.map(o=>`<button type="button" class="menu-item ${String(session.current)===String(o.value)?'active':''}" data-action="shared-choice-pick" data-value="${esc(o.value)}"><span class="menu-copy"><strong class="menu-ttl">${esc(o.label)}</strong><span class="menu-sub">${esc(o.description||'')}</span></span>${String(session.current)===String(o.value)?icon('check',12):''}</button>`).join('')||'<p class="choice-empty">No matching options.</p>'}</div>`;
  }
  window.PM56_PICKERS={
    openChoice(button,title,current,options,onChange){
      if(scopedPickerToggled('choice',button))return;
      scopedPicker={type:'choice',title,current,options,onChange,value:{}};
      openMenu('choice',pickerAnchor(button),{scopedPicker:true});
    },
    openModel:(button,value,change)=>beginScopedPicker('model',button,value,change),
    openPersona:(button,value,change)=>beginScopedPicker('persona',button,value,change),
    personas:()=>PERSONA_CATALOG.map(([name,description])=>({name,description})),
    /* FO-127: the picker's maker marks, so Settings' model choices draw the same marks as this menu */
    providerMark:(provider,size=16)=>providerMark(provider,size),
    modelButton(action,anchor,modelId,extra=''){
      const m=D.models.find(x=>x.id===modelId);
      return `<button type="button" class="shared-picker-button" data-action="${esc(action)}" data-menu-anchor="${esc(anchor)}" ${pickerExpandedAttr(anchor)} ${extra}><span class="provider-mark">${m?providerMark(m.provider,16):icon('sparkles',16)}</span><span class="shared-picker-copy"><strong>${esc(m?m.name:'Default model')}</strong><small>${esc(m?D.accountNick(m.accountId,m.account):'Use the configured default')}</small></span>${icon('down',11)}</button>`;
    },
    personaButton(action,anchor,persona,extra=''){
      return `<button type="button" class="shared-picker-button" data-action="${esc(action)}" data-menu-anchor="${esc(anchor)}" ${pickerExpandedAttr(anchor)} ${extra}><span class="menu-icon">${icon('user',15)}</span><span class="shared-picker-copy"><strong>${esc(persona)}</strong></span>${icon('down',11)}</button>`;
    }
  };

  function renderMenu(){
    const m=state.menu;
    let content='';
    if(m.type==='choice')content=renderSharedChoice();
    else if(m.type==='persona') content=renderSimpleMenu('Persona',window.PM56_NIER_PERSONAS?PERSONA_CATALOG.concat(window.PM56_NIER_PERSONAS()):PERSONA_CATALOG,pickerSelection().persona,'set-persona');
    else if(m.type==='permissions') content=renderSimpleMenu('Permissions',[['Ask for approval','Pause before edits, commands, and external effects'],['Auto accept edits','Accept file edits but ask for other effects'],['Auto','Use policy-aware automatic approval'],['Full Access','Allow all permitted actions without prompting']],state.permissions,'set-permissions');
    /* Rows come from D.operational.worktrees, not from four string literals:
       the fixture covers unbound / bound-clean / bound-dirty / bound-conflict
       and a literal cannot express any of them. The description is composed
       from the STRUCTURED fields rather than from w.note, because several of
       the notes are authoring commentary aimed at whoever reads the fixture
       ("Deleting this thread must offer to keep the worktree") rather than
       copy for the person choosing a branch. */
    else if(m.type==='worktree') content=renderSimpleMenu('Worktree',
      (D.operational?.worktrees||[{id:state.worktree,stateLabel:'Current worktree'}]).map(w=>[w.id,[
        w.stateLabel||w.state,
        w.dirtyFiles?`${w.dirtyFiles} uncommitted file${w.dirtyFiles===1?'':'s'}`:'',
        w.conflicts&&w.conflicts.length?`${w.conflicts.length} conflicting file${w.conflicts.length===1?'':'s'}`:'',
        (w.ahead||w.behind)?`${w.ahead} ahead · ${w.behind} behind`:'',
        w.path||'no checkout yet'
      ].filter(Boolean).join(' · ')]),
      state.worktree,'set-worktree');
    else if(m.type==='mode') content=renderModeMenu();
    else if(m.type==='wand') content=renderWandMenu();
    else if(m.type==='model') content=renderModelMenu();
    else if(m.type==='context') content=renderContextCompactMenu();
    else if(m.type==='thread') content=renderThreadMenu(m.threadId);
    else if(m.type==='thread-search') content=renderThreadSearchMenu();
    else if(m.type==='lens') content=extReplace('contextLensMenu',{}, '');
    else if(HOSTED&&m.type==='pm56-column') content=renderColumnMenu();
    const cls=`overlay-menu ${m.type==='model'?'model-menu':''} ${['context','thread-search'].includes(m.type)?'compact':''} ${m.type==='lens'?'lens-strip':''}`;
    /* each menu is its own node (data-k): a different menu is a new sprout, the old one leaves through the sprout */
    const root=`<div class="${cls} pm-sprout" data-k="menu:${esc(m.type)}|${esc(m.anchor)}|${esc(m.compactSub||'')}" data-overlay="root-menu" data-side="${m.side||'left'}" style="${m.type==='model'?`height:${modelMenuHeight()}px`:''}">${m.compactSub?renderCompactSubmenu(m.compactSub):content}</div>`;
    const side=m.sub&&!m.compactSub?`<div class="overlay-menu sidecar pm-sprout pm-sprout-edge" data-k="sidecar" data-overlay="sidecar" data-side="${m.side||'left'}">${renderSubmenu(m.sub)}</div>`:'';
    return root+side;
  }

  function renderSimpleMenu(title,items,current,action){
    return `<div class="menu-head"><strong>${esc(title)}</strong><span class="spacer"></span><span class="chat-meta">Current · ${esc(current)}</span></div>${items.map(x=>`<button class="menu-item ${current===x[0]?'active':''}" data-action="${action}" data-value="${esc(x[0])}"><span class="menu-copy"><strong class="menu-ttl">${esc(x[0])}</strong><span class="menu-sub">${esc(x[1])}</span></span>${current===x[0]?`<span class="check">${icon('check',12)}</span>`:''}</button>`).join('')}`;
  }

  function renderModeMenu(){
    /* Six roots exactly, in the packet's order. Plan/Deep Plan/Review carry sidecars;
       Ask/Agent/Debug do not. Goal, BSD, ELI5, Crew and scheduling are ORTHOGONAL
       controls and deliberately absent here. */
    const items=[['Ask','Answer without making changes',''],['Agent','Execute the requested work',''],['Debug','Run an instrumented debugging workflow',''],['Plan','Create a read-only Plan document and To-Dos','plan'],['Deep Plan','Research through a scoped ledger, then plan','deep-plan'],['Review','Read-only review with fresh context','review']];
    return `<div class="menu-head"><strong>Mode</strong><span class="spacer"></span><span class="chat-meta">/${state.mode.toLowerCase().replace(' ','-')}</span></div>${items.map(x=>`<button class="menu-item ${state.mode===x[0]?'active':''}" data-action="set-mode" data-value="${esc(x[0])}" ${x[2]?`data-submenu="${x[2]}"`:''}><span class="menu-icon">${icon(modeIconName(x[0]),13)}</span><span class="menu-copy"><strong class="menu-ttl">${esc(x[0])}</strong><span class="menu-sub">${esc(x[1])}</span></span>${x[2]?`<span class="chevron">${icon('chevron',11)}</span>`:state.mode===x[0]?`<span class="check">${icon('check',11)}</span>`:''}</button>`).join('')}`;
  }

  function wandHead(wand){
    const S=window.PM56_SHELL, pip=S&&S.pmxPip?S.pmxPip({mood:'watch',size:22,cls:'menu-head-pip',part:'wand-menu'}):'';
    /* Pip and the wand sit side by side in the head itself: the wand's own inks are scoped to .menu-head > svg (Q15) */
    return pip+wand;
  }
  function renderWandMenu(){
    const rows=[
      ['goal','Goal Mode','Create and manage a durable goal','goal-menu',state.capabilities.goal?'On':'Off','goal'],
      /* F0b (d), D-2, E-02 (owner, 2026-09-27): the legacy Crew permission is this chat's Crew Auto override. Same
         submenu and values; the answer is Collaboration's (the Crew Auto check below reads the same flag). */
      ['crew','Crew Auto in this chat','Lets the assistant call a Crew when a job needs one','crew-menu',crewAutoHere()?'On':'Off','kind-crew'],
      /* Assistant-redesign wave: the BSD and ELI5 rows are gone from here.
         Both were superseded and both now have ONE owner that renders through
         `wandRows`, so leaving these produced two Back Seat Driver rows and two
         ELI5 rows in the same menu with different, contradictory descriptions
         ("Independent review and intervention" vs the packet's passive
         read-only advisor; "Explain selected output more simply" vs the
         independent conversation override). The submenus below are retained so
         `bsd-menu`/`eli5-menu` still resolve if a module is dropped from the
         build, and `set-eli5-cap` is still chained by assistant-features.js. */
      ['thought','Thought Stream','Control permitted reasoning visibility','thought-menu',state.capabilities.thought,'brain']
    ];
    /* W4 (PM7 build 2026-10-29): Pip holds the wand at the head of Assistant capabilities (PM56_SHELL.wandPip) */
    const wandHtml = `<div class="menu-head"><strong>Assistant capabilities</strong><span class="spacer"></span>${wandHead(icon('wand',13))}</div>${rows.map(r=>`<button class="menu-item" data-submenu="${r[3]}"><span class="menu-icon">${icon(r[5],13)}</span><span class="menu-copy"><strong class="menu-ttl">${r[1]}</strong><span class="menu-sub">${r[2]}</span></span><span class="shortcut">${esc(r[4])}</span><span class="chevron">${icon('chevron',11)}</span></button>`).join('')}${extRender('wandRows',{})}`;
    return window.PM56_POLISH ? window.PM56_POLISH.wand(wandHtml,EXT.ctx()) : wandHtml;
  }

  function isFavorite(id){ return state.favorites.includes(id); }
  /* One filter, shared by the menu and by its height. These used to be two
     hand-maintained copies that had already diverged (the height copy ignored
     the account field), and both consulted a second, redundant `modelView`
     flag that defaulted to 'favorites' while the rail drew "All configured
     providers" as the active tab -- which is why only 3 of 6 models showed.
     The rail (state.modelProvider) is now the only source of truth. */
  /* On the Project onboarding just made, the picker offers what onboarding connected (PM_ONBOARDING_RESULT's accounts
     carry Settings' provider ids; provider-login audit P13): a model whose provider has no connected account there is
     not offered. Every other Project keeps this fixture's configured models. */
  const ONB_PICKER={'claude-code':'Anthropic','anthropic-api':'Anthropic','openai-codex':'OpenAI','cursor-cli':'Cursor','qwen-coding':'Alibaba','qwen-token':'Alibaba','kimi-coding':'Moonshot','zai-coding':'z.ai'};
  function configuredModels(){
    const r=window.PM_ONBOARDING_RESULT;
    if(!r||!r.project||r.project.id!==window.PM_ACTIVE_PROJECT_ID||!Array.isArray(r.accounts)) return D.models;
    const ok=new Set(r.accounts.map(a=>ONB_PICKER[a.settings_provider_id||a.provider_entry_id]).filter(Boolean));
    return D.models.filter(m=>ok.has(m.provider));
  }
  /* FO-186 r2 (MS-052): a typed nickname finds the model it means. The map is the Settings row's own effective
     read (PM51.modelNicknames: your lines, the retired Media box's compatibility read, the 6.8 built-ins) through
     the page's one Settings access — no second store. Nicknames normalize as the row does (lowercase; spaces,
     underscores and hyphens collapse) and match whole or as a prefix. A nickname's model id maps to this picker's
     entries the way the Settings picker resolves it: a chat model id directly, else the canonical
     provider_id/model_id through Settings' ready-model list, by its provider (ONB_PICKER) and model name. A
     nickname whose model is not a configured chat model lists nothing. */
  const nickNorm=s=>String(s==null?'':s).trim().toLowerCase().replace(/[\s_-]+/g,' ');
  function modelNicknames(){ try{ return (window.PM51&&typeof PM51.modelNicknames==='function')?PM51.modelNicknames():[]; }catch(e){ return []; } }
  function nickChatModels(value){
    const v=String(value||''); if(!v) return [];
    const direct=D.models.filter(x=>x.id===v); if(direct.length) return direct;
    let ready=[]; try{ ready=(window.PM51&&PM51.readyModels)?PM51.readyModels():[]; }catch(e){}
    const c=ready.find(x=>x.value===v); if(!c) return [];
    const provider=ONB_PICKER[c.pid]||'', name=nickNorm(c.model); if(!name) return [];
    return D.models.filter(x=>(!provider||x.provider===provider)&&(nickNorm(x.name)===name||nickNorm(x.name).startsWith(name+' ')));
  }
  /* model id -> the nickname the current search matched (whole or prefix, normalized); empty when not searching */
  function modelNicknameHits(){
    const nq=nickNorm(state.modelSearch), hits={};
    if(!nq) return hits;
    const ids=new Set(configuredModels().map(x=>x.id));
    modelNicknames().forEach(n=>{
      const nn=nickNorm(n.nick);
      if(!nn||(nn!==nq&&!nn.startsWith(nq))) return;
      nickChatModels(n.model).forEach(m=>{ if(ids.has(m.id)&&!(m.id in hits)) hits[m.id]=n.nick; });
    });
    return hits;
  }
  function filteredModels(){
    const q=state.modelSearch.toLowerCase().trim();
    const hits=modelNicknameHits();
    let models=configuredModels().filter(x=>!q||`${x.name} ${x.provider} ${x.account}`.toLowerCase().includes(q)||x.id in hits);
    if(state.modelProvider==='favorites') models=models.filter(x=>isFavorite(x.id));
    else if(state.modelProvider!=='all') models=models.filter(x=>x.provider===state.modelProvider);
    return models;
  }
  function renderModelMenu(){
    const models=filteredModels();
    const providers=[...new Set(configuredModels().map(x=>x.provider))];
    /* Three inline declarations are the whole fix for "the model list cannot
       scroll". .overlay-menu.model-menu carries a definite inline height and
       overflow:hidden, but .model-layout was a block-level grid with
       height:auto, so it never stretched to that height.
         height:100%                 -- stretch to the menu's definite height.
         grid-template-rows:minmax(0,1fr) -- without this the implicit row is
           `auto`, so a long list makes the ROW 1500px tall inside a 560px box
           and .model-main's own minmax(0,1fr) is handed that 1500px instead of
           the container height. This is the declaration that actually engages
           .model-scroll's overflow:auto.
         max-height:none             -- hand the viewport clamp to
           modelMenuHeight() so the two cannot disagree.
       Measured, not assumed: verified in-browser that .model-scroll's
       scrollHeight exceeds its clientHeight and that it really scrolls. */
    return `<div class="model-layout" style="height:100%;max-height:none;grid-template-rows:minmax(0,1fr)"><div class="provider-rail"><button class="provider-button ${state.modelProvider==='favorites'?'active':''}" data-action="model-provider" data-value="favorites"${hoverAttrs('model-provider:favorites','Favorites')}>${icon('star',14)}</button><button class="provider-button ${state.modelProvider==='all'?'active':''}" data-action="model-provider" data-value="all"${hoverAttrs('model-provider:all','All configured providers')}>${icon('users',14)}</button>${providers.map(p=>`<button class="provider-button ${state.modelProvider===p?'active':''}" data-action="model-provider" data-value="${esc(p)}"${hoverAttrs('model-provider:'+p, p)}>${providerMark(p,16)}</button>`).join('')}</div><div class="model-main"><div class="menu-search"><label class="input-wrap">${icon('search',12)}<input data-input="model-search" value="${esc(state.modelSearch)}" placeholder="Search configured models…"></label></div><div class="model-scroll">${models.length?groupModels(models):`<div style="padding:18px;text-align:center;color:var(--muted);font-size:11px">${configuredModels().length?'No configured model matches this view.':'No AI is connected to this Project yet. Add one in Settings › Providers &amp; Accounts.'}</div>`}</div></div></div>`;
  }
  function effortWords(m){
    return `<span class="effort-words">${m.efforts.map((e,i)=>{
      const lit=!!pickerSelection().effort && pickerSelection().model===m.id && pickerSelection().effort===e;
      return `${i?'<span class="effort-sep"> / </span>':''}<span class="effort-word${lit?' is-lit':''}">${esc(e)}</span>`;
    }).join('')}</span>`;
  }
  function groupModels(models){
    const by={};models.forEach(m=>(by[m.provider]??=[]).push(m));
    const hits=modelNicknameHits();
    return Object.entries(by).map(([p,list])=>`<div class="menu-section-label">${esc(p)}</div>${list.map(m=>`<div class="model-row ${pickerSelection().model===m.id?'active':''}" data-action="set-model" data-value="${esc(m.id)}" data-submenu="model:${esc(m.id)}"><span class="provider-mark">${providerMark(m.provider,16)}</span><span class="model-copy"><strong class="pm56-model-name">${esc(m.name)} ${pickerSelection().model===m.id&&pickerSelection().fast&&m.fast?`<span class="nx-bolt">${icon('lightning',10,'fast-bolt')}</span>`:''}</strong><span class="model-sub"><span class="model-account">${esc(D.accountNick(m.accountId,m.account))}</span>${hits[m.id]?`<span class="effort-word model-nick">“${esc(hits[m.id])}”</span>`:''}${effortWords(m)}</span></span><button class="favorite ${isFavorite(m.id)?'active':''}" data-action="toggle-favorite" data-value="${esc(m.id)}"${hoverAttrs('model-fav:'+m.id,(isFavorite(m.id)?'Remove from':'Add to')+' favorites')}>${icon('star',12)}</button></div>`).join('')}`).join('');
  }
  /* Measured in-browser at 1440x900, not guessed: .model-row pitch is 44.03
     (min-height:44 with border-box, so its 5/6px padding is inside), a
     .menu-section-label is 22.6, the sticky search header is 47.0, and
     .model-scroll's own padding is 4+7. Provider groups are COUNTED, not
     capped at four -- the "All configured providers" view yields more than
     four groups, and that cap is what truncated the box. The viewport clamp
     lives here now, because .model-layout no longer carries its own
     max-height. */
  const MODEL_ROW_H=44, MODEL_GROUP_H=23, MODEL_HEAD_H=47, MODEL_LIST_PAD=13;
  function modelMenuHeight(){
    const models=filteredModels();
    const groups=new Set(models.map(x=>x.provider)).size;
    const content=models.length?models.length*MODEL_ROW_H+groups*MODEL_GROUP_H:64;
    /* F0b (e), DESIGN-SPEC R-27 (the C.5 fold fix): a scoped model picker, opened from a
       trigger in a sheet, takes at most the room on its trigger's larger side, less the 8 px
       margin and 3 px gap positionOverlays keeps, so it opens wholly on that side, never over
       its own trigger, with every row inside the list. The composer's model menu keeps the
       viewport clamp. Only the cap changes: the look, the sprout and the height spring are
       menus.js's and untouched. */
    let cap=Math.min(560,window.innerHeight-24);
    if(state.menu&&state.menu.type==='model'&&state.menu.scopedPicker){
      const a=document.querySelector(`[data-menu-anchor="${CSS.escape(state.menu.anchor)}"]`);
      const r=a&&a.getBoundingClientRect();
      if(r&&(r.width||r.height)) cap=Math.max(120,Math.min(cap,Math.max(r.top-11,window.innerHeight-r.bottom-11)));
    }
    return clamp(MODEL_HEAD_H+MODEL_LIST_PAD+content,Math.min(190,cap),cap);
  }

  function renderContextCompactMenu(){
    return extReplace('contextCompactMenu',{}, `<div class="menu-head"><strong>Context</strong><span class="spacer"></span><span class="meta-pill">64%</span></div><div style="padding:9px"><div class="context-big"><strong>83.9K</strong><span>of 131K tokens loaded</span></div><div class="context-bar"><i></i></div><div class="metric-grid" style="grid-template-columns:1fr 1fr;margin-top:8px"><div class="metric-card"><label>Cache hit</label><strong>78%</strong></div><div class="metric-card"><label>Available</label><strong>47.1K</strong></div></div><div class="composition-bar" style="margin-top:8px"><i></i><i></i><i></i><i></i><i></i></div><div style="display:flex;justify-content:space-between;color:var(--subtle);font-size:9px;margin-top:4px"><span>Source composition</span><span>5 source groups</span></div></div><div class="menu-divider"></div><button class="menu-item" data-action="compact-now"><span class="menu-icon">${icon('collapse',13)}</span><span class="menu-copy"><strong class="menu-ttl">Compact Now</strong><span class="menu-sub">Preview and apply a source-aware compaction</span></span></button><button class="menu-item" data-action="context-details"><span class="menu-icon">${icon('info',13)}</span><span class="menu-copy"><strong class="menu-ttl">More Details</strong><span class="menu-sub">Window, tokens, cache, composition, cost, and raw projection</span></span>${icon('chevron',11)}</button>`);
  }

  /* F0b (i): threadMenu gains a position right under Rename ({position:'after-rename'}); the
     end of the menu is {position:'end'}. A registrant that ignores `position` returns the same
     markup for both and is placed once, at the end, as before; one that answers the two
     positions differently is placed where it asked (PREFS: "Name it for me" under Rename). */
  function threadMenuParts(t,id){
    const fns=EXT._slots.threadMenu||[], after=[], end=[];
    if(!fns.length) return {after:'',end:''};
    const ca=extCtx({thread:t,id,position:'after-rename'}), ce=extCtx({thread:t,id,position:'end'});
    for(const fn of fns){
      let a='', e='';
      try{ a=fn(ca)||''; }catch(err){ console.error('PM56_EXT slot "threadMenu" threw', err); }
      try{ e=fn(ce)||''; }catch(err){ console.error('PM56_EXT slot "threadMenu" threw', err); }
      if(a===e){ if(e) end.push(e); } else { if(a) after.push(a); if(e) end.push(e); }
    }
    return {after:after.join(''), end:end.join('')};
  }
  function renderThreadMenu(id){
    const t=state.threads.find(x=>x.id===id);if(!t)return '';
    const tm=threadMenuParts(t,id);
    return `<div class="menu-head"><strong>${esc(t.title)}</strong><span class="spacer"></span><span class="chat-meta">${esc(statusLabel(t.status))}</span></div>${!t.archived?`<button class="menu-item" data-action="toggle-thread-pin" data-id="${esc(id)}"><span class="menu-icon">${icon(t.pinned?'unpin':'pin',13)}</span><span class="menu-copy"><strong class="menu-ttl">${t.pinned?'Unpin':'Pin'} thread</strong><span class="menu-sub">${t.pinned?'Move to Recent':'Keep at the top'}</span></span></button><button class="menu-item" data-action="rename-thread" data-id="${esc(id)}"><span class="menu-icon">${icon('edit',13)}</span><span class="menu-copy"><strong class="menu-ttl">Rename</strong><span class="menu-sub">Change the thread title</span></span></button>${tm.after}<button class="menu-item" data-action="fork-thread" data-id="${esc(id)}"><span class="menu-icon">${icon('fork',13)}</span><span class="menu-copy"><strong class="menu-ttl">Fork thread</strong><span class="menu-sub">Create a child branch with lineage</span></span></button><button class="menu-item" data-action="archive-thread" data-id="${esc(id)}"><span class="menu-icon">${icon('archive',13)}</span><span class="menu-copy"><strong class="menu-ttl">Archive</strong><span class="menu-sub">Hide from active groups but keep searchable</span></span></button>`:`<button class="menu-item" data-action="restore-thread" data-id="${esc(id)}"><span class="menu-icon">${icon('restore',13)}</span><span class="menu-copy"><strong class="menu-ttl">Restore thread</strong><span class="menu-sub">Return it to Recent</span></span></button><button class="menu-item" data-action="fork-thread" data-id="${esc(id)}"><span class="menu-icon">${icon('fork',13)}</span><span class="menu-copy"><strong class="menu-ttl">Fork archived thread</strong><span class="menu-sub">Create an active child branch</span></span></button>${tm.after}`}${tm.end}`;
  }

  function renderThreadSearchMenu(){
    const q=state.menu.query||'';const lq=q.toLowerCase();const results=q?state.threads.flatMap(t=>t.messages.filter(m=>!isInternalNote(m)&&`${m.body||''} ${m.title||''} ${m.detail||''}`.toLowerCase().includes(lq)).map(m=>({thread:t,msg:m}))).slice(0,12):[];
    return extReplace('threadSearchMenu',{menu:state.menu}, `<div class="menu-head"><strong>Search threads</strong><span class="spacer"></span><span class="chat-meta">Current + archived</span></div><div class="menu-search"><label class="input-wrap">${icon('search',12)}<input data-input="thread-global-search" value="${esc(q)}" placeholder="Search exact message text…"></label></div>${q?(results.length?results.map(r=>`<button class="menu-item" data-action="jump-search-result" data-thread="${esc(r.thread.id)}" data-message="${esc(r.msg.id)}"><span class="menu-icon">${icon('search',12)}</span><span class="menu-copy"><strong class="menu-ttl">${esc(r.thread.title)}</strong><span class="menu-sub">${esc((r.msg.body||r.msg.title||r.msg.detail||'').slice(0,110))}</span></span></button>`).join(''):`<div style="padding:15px;text-align:center;color:var(--muted);font-size:11px">No active or archived message matches.</div>`):`<button class="menu-item" data-action="search-current-demo"><span class="menu-icon">${icon('search',12)}</span><span class="menu-copy"><strong class="menu-ttl">Search current thread</strong><span class="menu-sub">Find and jump to exact messages without losing your draft</span></span></button><button class="menu-item" data-action="show-archived"><span class="menu-icon">${icon('archive',12)}</span><span class="menu-copy"><strong class="menu-ttl">Browse archived threads</strong><span class="menu-sub">Archived threads remain searchable and restorable</span></span></button>`}`);
  }
  function renderSubmenu(id){
    if(id.startsWith('model:')){
      const model=D.models.find(x=>x.id===id.slice(6))||selectedModel();
      return `<div class="menu-head"><strong>${esc(model.name)}</strong><span class="spacer"></span><span class="chat-meta">Effort</span></div>${model.efforts.map(e=>`<button class="effort-row ${pickerSelection().model===model.id&&pickerSelection().effort===e?'active':''}" data-action="set-effort" data-model="${esc(model.id)}" data-value="${esc(e)}"><i class="effort-dot"></i><span class="effort-lbl" style="flex:1">${esc(e)}</span>${pickerSelection().model===model.id&&pickerSelection().effort===e?icon('check',11):''}</button>`).join('')}${model.fast?`<div class="menu-divider"></div><button class="effort-row fast-row ${pickerSelection().model===model.id&&pickerSelection().fast?'active':''}" data-action="toggle-fast" data-model="${esc(model.id)}">${pickerSelection().model===model.id&&pickerSelection().fast?`<span class="nx-bolt">${icon('lightning',11,'fast-row-bolt')}</span>`:icon('lightning',11)}<span class="effort-lbl" style="flex:1">Fast mode</span>${pickerSelection().model===model.id&&pickerSelection().fast?icon('check',11):''}</button>`:''}`;
    }
    /* SIX Plan choices, exactly: Plan Quick/Standard/Thorough and Deep Plan
       Thorough/Exhaustive/BrainStorm. Not four regular depths, and no legacy
       Light/Balanced/Comprehensive labels -- the packet retires both. Deep Plan
       carries a persistent Grill Me check in a footer row; it is an auxiliary
       toggle, not a seventh strategy, and it does not read as model effort. */
    if(id==='plan'||id==='deep-plan'){
      const deep=id==='deep-plan';
      const opts=deep
        ?[['Thorough','Scoped ledger, then a Plan document · Default'],['Exhaustive','Maximum evidence and adversarial review'],['BrainStorm','Exhaustive plus independent proposals, debate and voting']]
        :[['Quick','A concise route, written straight to the document'],['Standard','The usual balance of analysis and speed · Default'],['Thorough','Careful analysis with acceptance detail']];
      const cur=deep?state.deepPlanStrategy:state.planStrategy;
      /* item 11 (Jared, 2026-10-07): Grill Me's row carries the neon kettle grill; hovering or focusing the row plays
         its act (the lid swings open, flames and a puff of smoke, the lid drops shut) through the concept hover rule */
      const grill=`<div class="menu-divider"></div><button class="menu-item ${state.grillMe?'active':''}" data-action="toggle-grill-me"><span class="menu-icon">${icon('grill',14)}</span><span class="menu-copy"><strong class="menu-ttl">Grill Me</strong><span class="menu-sub">The assistant questions you first, round by round, with a recommended answer for each decision</span></span>${state.grillMe?icon('check',11):''}</button>`;
      return `<div class="menu-head"><strong>${deep?'Deep Plan':'Plan'}</strong></div>${opts.map(o=>`<button class="menu-item ${cur===o[0]?'active':''}" data-action="set-plan-strategy" data-mode="${deep?'Deep Plan':'Plan'}" data-value="${o[0]}"><span class="menu-copy"><strong class="menu-ttl">${o[0]}</strong><span class="menu-sub">${o[1]}</span></span>${cur===o[0]?icon('check',11):''}</button>`).join('')}${deep?grill:''}`;
    }
    if(id==='review'){
      const opts=[['Single Agent','One fresh-context reviewer with the selected model and Persona'],['Multi-Pass Review','Several blind reviewers, then finding exchange · Default']];
      return `<div class="menu-head"><strong>Review</strong><span class="spacer"></span><span class="chat-meta">Read-only</span></div>${opts.map(o=>`<button class="menu-item ${state.reviewStrategy===o[0]?'active':''}" data-action="set-review-strategy" data-value="${esc(o[0])}"><span class="menu-copy"><strong class="menu-ttl">${o[0]}</strong><span class="menu-sub">${o[1]}</span></span>${state.reviewStrategy===o[0]?icon('check',11):''}</button>`).join('')}`;
    }
    if(id==='goal-menu')return renderCapabilitySub('Goal Mode',[['On','Enable natural-language, /goal, and button invocation'],['Off','Disable the visible Goal Mode capability']],state.capabilities.goal?'On':'Off','set-goal-cap');
    /* E-02 (owner, 2026-09-27): set-crew-cap answers this chat's Crew Auto (collaboration.js chains it), so the choice is
       enforced where Crew Auto decides; turning Crew Auto off in the project settings stops it being on by default. */
    if(id==='crew-menu')return renderCapabilitySub('Crew Auto in this chat',[['On','The assistant may call a Crew when a job needs one.'],['Off','No Crew starts by itself in this chat. Your Crew Auto settings are kept.']],crewAutoHere()?'On':'Off','set-crew-cap');
    if(id==='bsd-menu')return renderCapabilitySub('Back Seat Driver',[['Off','No second opinion'],['Auto','Checks at key moments'],['On','Checks after every step']],state.capabilities.bsd,'set-bsd-cap');
    if(id==='context-lens')return extReplace('contextLensMenu',{}, `<div class="menu-head"><strong>Context Lens</strong></div>${[['Auto','Use source-aware automatic selection'],['Focus','Prioritize selected current sources'],['Mute','Omit selected superseded sources'],['Subcompact','Preview a staged context reduction'],['Off','Disable Context Lens receipts']].map(o=>`<button class="menu-item ${state.capabilities.context===o[0]?'active':''}" data-action="set-context-cap" data-value="${o[0]}"><span class="menu-copy"><strong class="menu-ttl">${o[0]}</strong><span class="menu-sub">${o[1]}</span></span>${state.capabilities.context===o[0]?icon('check',11):''}</button>`).join('')}${state.capabilities.context==='Subcompact'?`<div class="menu-divider"></div><div style="padding:7px"><p style="font-size:10px;color:var(--muted);margin:0 0 7px">Preview: remove 18.4K tokens while retaining provenance.</p><div class="plan-actions"><button class="soft-button" data-action="cancel-subcompact">Cancel</button><button class="primary-button" data-action="apply-subcompact">Apply</button></div></div>`:''}`);
    if(id==='eli5-menu')return renderCapabilitySub('ELI5',[['On','Show a simpler explanation after selected responses'],['Off','Keep standard response depth']],state.capabilities.eli5?'On':'Off','set-eli5-cap');
    /* F0b (i): PREFS's Thought Stream copy (DESIGN-SPEC 8.14); the values stay Auto|Expanded. */
    if(id==='thought-menu')return renderCapabilitySub('Thought Stream',[['Auto','Opens while the AI is thinking, then folds away','While it thinks'],['Expanded','Keeps the thinking visible next to the answer','Always open']],state.capabilities.thought,'set-thought-cap')+renderThoughtLines();
    /* Assistant-redesign wave: a module that contributes a `wandRows` entry with
       its own `data-submenu` had no way to render that sidecar -- bsd.js's
       BSD row opened a real, empty sidecar with zero items. This is the missing
       extension point. It is the LAST branch, so a module can only ever render
       an id app.js does not already own. */
    return extRender('submenu',{id});
  }
  /* items: [value, description, label (defaults to value), fine line]. F0b (d, i). */
  function renderCapabilitySub(title,items,current,action){ return `<div class="menu-head"><strong>${esc(title)}</strong></div>${items.map(o=>`<button class="menu-item ${current===o[0]?'active':''}" data-action="${action}" data-value="${esc(o[0])}"><span class="menu-copy"><strong class="menu-ttl">${esc(o[2]||o[0])}</strong><span class="menu-sub">${esc(o[1])}</span>${o[3]?`<span class="menu-sub">${esc(o[3])}</span>`:''}</span>${current===o[0]?icon('check',11):''}</button>`).join('')}`; }
  /* Lines shown while thinking (DL-234): how much of the reasoning While it thinks keeps in view. The choices are
     thought-stream.js's, so the list is offered only where that module draws the thinking. */
  function renderThoughtLines(){
    const T=window.PM56_THOUGHT&&window.PM56_THOUGHT.lines; if(!T)return '';
    const cur=T.current();
    return `<div class="menu-divider"></div><div class="menu-section-label" id="tt-lines-label">Lines shown while thinking</div><div class="tt-lines-menu" role="group" aria-labelledby="tt-lines-label">${T.choices.map(n=>`<button class="menu-item tt-lines-item ${cur===n?'active':''}" data-action="set-thought-lines" data-value="${n}"><span class="menu-copy"><strong class="menu-ttl">${n} lines</strong></span>${cur===n?icon('check',11):''}</button>`).join('')}</div>`;
  }
  function renderCompactSubmenu(id){ return `<div class="menu-head"><button class="icon-button" data-action="submenu-back">${icon('left',12)}</button><strong>Back</strong></div>${renderSubmenu(id)}`; }

  function renderContextDrawer(){
    return extReplace('contextDrawer',{}, `<aside class="drawer"><div class="drawer-head"><span class="event-icon">${icon('info',13)}</span><strong>Context More Details</strong><span class="meta-pill">Curated</span><span class="spacer"></span><button class="icon-button" data-action="close-context-details">${icon('close',13)}</button></div><div class="drawer-scroll"><div class="context-hero"><div class="context-big"><strong>64%</strong><span>current window used · 83,900 / 131,000 tokens</span></div><div class="context-bar"><i></i></div></div><div class="metric-grid"><div class="metric-card"><label>Tokens loaded</label><strong>83.9K</strong></div><div class="metric-card"><label>Cache hit</label><strong>78%</strong></div><div class="metric-card"><label>Cached tokens</label><strong>65.4K</strong></div><div class="metric-card"><label>Available</label><strong>47.1K</strong></div><div class="metric-card"><label>Input this turn</label><strong>12.8K</strong></div><div class="metric-card"><label>Output this turn</label><strong>1.5K</strong></div></div><section class="context-section"><h3>Source composition</h3><div class="context-section-body"><div class="composition-bar"><i></i><i></i><i></i><i></i><i></i></div><div class="composition-key">${[['Conversation','34%','var(--accent)'],['Plans and specifications','22%','var(--accent-2)'],['Files and code','18%','var(--positive)'],['Tool and browser evidence','14%','var(--warning)'],['System and provider','12%','var(--subtle)']].map(x=>`<div><i style="background:${x[2]}"></i><span>${x[0]}</span><b style="margin-left:auto">${x[1]}</b></div>`).join('')}</div></div></section><section class="context-section"><h3>Context growth</h3><div class="context-section-body"><div class="growth-chart"><svg viewBox="0 0 420 90" preserveAspectRatio="none"><defs><linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop stop-color="var(--accent)" stop-opacity=".35"/><stop offset="1" stop-color="var(--accent)" stop-opacity="0"/></linearGradient></defs><path d="M0 82 C50 78 52 70 95 68 S150 58 185 60 238 42 275 46 325 26 360 31 400 17 420 12V90H0Z" fill="url(#cg)"/><path d="M0 82 C50 78 52 70 95 68 S150 58 185 60 238 42 275 46 325 26 360 31 400 17 420 12" fill="none" stroke="var(--accent)" stroke-width="2"/></svg></div></div></section><section class="context-section"><h3>Effective route</h3><div class="context-section-body"><div class="activity-line"><div class="copy"><strong>${esc(selectedModel().provider)} · ${esc(selectedModel().account)}</strong><span>${esc(selectedModel().name)} · ${esc(state.effort)} effort · ${state.fast?'Fast eligible route':'Standard route'}</span></div></div><div class="activity-line"><div class="copy"><strong>${esc(state.mode)} · ${esc(state.persona)}</strong><span>Worker route: ${esc(state.worktree)} · local execution server</span></div></div></div></section><section class="context-section"><h3>Cost and cache</h3><div class="context-section-body"><div class="metric-grid"><div class="metric-card"><label>API billed</label><strong>$0.084</strong></div><div class="metric-card"><label>Plan estimated</label><strong>$0.031</strong></div><div class="metric-card"><label>Combined est.</label><strong>$0.115</strong></div></div><p style="font-size:10px;color:var(--muted)">65.4K cached tokens avoided repeat input billing. Local browser context contributes 4.8K tokens.</p></div></section><section class="context-section"><h3>Compaction preview</h3><div class="context-section-body"><p style="font-size:11px;color:var(--muted)">A source-aware compaction would remove 18.4K tokens, retain all active requirements, preserve provenance, and leave 65.5K tokens loaded.</p><div class="context-actions"><button class="soft-button" data-action="compact-now">${icon('collapse',12)} Preview Compact</button><button class="soft-button" data-action="export-context">${icon('download',12)} Redacted JSON</button><button class="soft-button" data-action="raw-context">${icon('code',12)} Raw projection</button></div></div></section></div></aside>`);
  }

  function renderHoverCard(){
    const h=state.hover;
    if(h.type==='text'){
      const parts=String(h.tip||'').split('\n').filter(Boolean);
      if(!parts.length) return '';
      const one=parts.length===1;
      return `<div class="hover-card hover-tip ${one?'hover-label':''}" data-overlay="hover"><strong>${esc(parts[0])}</strong>${one?'':`<p>${esc(parts.slice(1).join(' '))}</p>`}</div>`;
    }
    if(h.type==='activity'){
      const d=activityDefs()[h.domain]; if(!d) return '';
      return extReplace('activityHoverCard',{domain:h.domain,def:d}, `<div class="hover-card" data-overlay="hover"><strong>${esc(d.label)} · ${esc(d.summary)}</strong><p>${esc(d.detail)}</p><div class="hover-stats"><span class="hover-stat">${esc(d.count)}</span></div></div>`);
    }
    return '';
  }

  function renderDialog(){
    if(state.dialog.type==='demo') return renderDemoDialog();
    if(state.dialog.type==='rename') return `<section class="dialog"><div class="drawer-head"><strong>Rename thread</strong><span class="spacer"></span><button class="icon-button" data-action="close-dialog">${icon('close',13)}</button></div><div class="dialog-body"><label class="input-wrap"><input data-input="rename-thread" value="${esc(state.dialog.value)}"></label><div class="decision-actions"><button class="soft-button" data-action="close-dialog">Cancel</button><button class="primary-button" data-action="save-thread-name">Rename</button></div></div></section>`;
    if(state.dialog.type==='compact') return `<section class="dialog" style="width:min(620px,calc(100vw - 20px))"><div class="drawer-head"><strong>Compact context</strong><span class="meta-pill">Preview</span><span class="spacer"></span><button class="icon-button" data-action="close-dialog">${icon('close',13)}</button></div><div class="dialog-body"><div class="metric-grid"><div class="metric-card"><label>Before</label><strong>83.9K</strong></div><div class="metric-card"><label>Removed</label><strong>18.4K</strong></div><div class="metric-card"><label>After</label><strong>65.5K</strong></div></div><p style="color:var(--muted)">Superseded concept sources and duplicated tool receipts will be compressed. Current requirements, active files, decisions, artifacts, and provenance remain available.</p><div class="decision-actions"><button class="soft-button" data-action="close-dialog">Cancel</button><button class="primary-button" data-action="apply-compaction">Apply compaction</button></div></div></section>`;
    /* F0b (k), DESIGN-SPEC 8.6 G-34: the legacy evidence dialog in BSD's words (noticed,
       re-checked, suggested). Same dialog type, close action and code block. */
    if(state.dialog.type==='bsd') return `<section class="dialog" style="width:min(700px,calc(100vw - 20px))"><div class="drawer-head"><strong>What Back Seat Driver noticed</strong><span class="spacer"></span><button class="icon-button" data-action="close-dialog">${icon('close',13)}</button></div><div class="dialog-body"><div class="event-card warning"><span class="event-icon">${icon('eye',14)}</span><div class="event-copy"><strong>It noticed a risky assumption</strong><p>The request would rewrite a migration that has already run. That changes history the database has recorded, and the record of how to reverse it would be lost.</p></div></div><h3>What it suggested</h3><p>It re-checked the plan against the migrations that already ran and suggested a new forward migration instead. The assistant took the suggestion: it kept the earlier migration as it was, added migration 0043, and added a check that the change can be reversed.</p><h3>What it checked</h3><div class="code-block">migrations/0042_events.sql     already applied
schema_migrations                 checksum recorded
production policy                 forward-only history
suggested path                    migration 0043, reversible</div></div></section>`;
    /* Modal slot. Built-in dialog types return above this line, so a module can only
       ever render a type app.js does not know. Needed for a real destructive confirm:
       without it a module cannot be modal at all, and loses aria-modal. */
    return extRender('dialog',{dialog:state.dialog});
  }

  /* The Demo Studio's trigger list is the ONLY trigger list. It used to live
     inside renderDemoDialog as a local, with PM56_DEMO.listTriggers() keeping a
     hand-maintained duplicate that had drifted 29 entries behind it. */
  function demoTriggerGroups(){
    return {
      /* Chat WOW: real sends in the Live turns thread -- the flight, the stream,
         a working card born from the turn mark, narration, the answer. */
      'Live turns':['Live reply','Live agent turn','Trouble mid-turn','Long agent turn'],
      'Work lifecycle':['Start complete work','Multi-orbit turn','Pause work','Step work','Complete work','Reset work','Show work history','Live subagents','Blocked subagent','Conflict mediation','Crew coordination'],
      'Every Working Animation state':D.workSteps.map(x=>`Work · ${x.label}`),
      'Questions and decisions':['Prepare questions','Open questionnaire','Long answers questionnaire','Queue questionnaire','Plan approval','Plan revision','Plan cancellation','Permission request','Permission denial','Conflict resolution','Cancel and return'],
      'Artifacts':['Mermaid artifact','Interactive dashboard','Data explorer','Architecture map','Interactive quiz','Periodic table','Flowchart','Interactive chart','Generated image','Test evidence','Document artifact','Deep Plan artifact','Artifact stale','Artifact failure'],
      'Capabilities':['BSD intervention','BSD silent check','BSD timeout','BSD unavailable','BSD quota limited','Context Focus','Context Mute','Subcompact preview','Subcompact applied','Subcompact cancelled','ELI5 receipt','Goal replanning','Goal paused','Goal blocked'],
      'Thread and message states':['Plain text conversation','Queued Message Demo','Archived threads','Cross-thread search','Long response','Message details','Edit and branch','Restore from point','Draft history','New message anchor'],
      'System states':['Browser debug','Web search','Web fetch','Bash','App control','Browser testing','Program testing','LSP analysis','MCP tool','Offline queue','Reconnect replay','Attachment upload','Unsupported attachment','Provider route change','Provider auth failure','Provider quota','No models']
    };
  }
  function allDemoTriggers(){ return Object.values(demoTriggerGroups()).flat(); }

  function renderDemoDialog(){
    const families=['Assistant body & composer','Thread history','Working Animation','Chat Activity Bar','Activity Detail','Transcript','Question & decision'];
    const optionNames=[
      ['PM7 Refined','Floating Focus','Split Command','Console Dense','Reading First','Operations Dock','Ribbon Composer','Layered Studio'],
      ['PM7 Pinned','Status Rail','Worktree Branches','Dense Operations','Grouped Recency','Preview Rows','Minimal Reading','Command History'],
      D.workingTakes.slice(),
      ['Extended PM7','Segmented Pill','Icon Dock','Domain Grid','Capsule Stack','Technical Strip','Pulse Rail','Minimal Command'],
      ['Accordion Inspector','Status Board','Goal Tree','Split Master/Detail','Agent Board','File Ledger','Live Work Feed','Overview Dashboard'],
      D.transcriptTakes.slice(),
      ['Stable Card','Morphing Composer','Anchored Sheet','Side Inspector','Step Sequence','Technical Decision','Queue Stack','Evidence Split','Ask Card']
    ];
    const triggerGroups=demoTriggerGroups();
    const g=clampDemoGeom(state.dialog.geom||lastDemoGeom||defaultDemoGeom());
    state.dialog.geom=g;
    return `<section class="dialog demo-dialog" style="left:${g.left}px;top:${g.top}px;width:${g.width}px;height:${g.height}px;transform:none"><div class="drawer-head" data-dialog-drag><span class="event-icon">${icon('sliders',13)}</span><strong>Demo Studio</strong><span class="meta-pill">${D.workingTakes.length} working takes · 7 families</span><span class="spacer"></span><button class="soft-button" data-action="reset-all">${icon('reset',12)} Reset all</button><button class="icon-button" data-action="close-dialog">${icon('close',13)}</button></div><div class="dialog-body"><section class="demo-section" style="margin-bottom:8px"><h3>Curated complete recipes and themes</h3><div class="demo-section-body" style="display:grid;grid-template-columns:1fr 1fr;gap:7px"><div class="mixer-row"><label>Recipe</label><select data-input="recipe"><option value="-1" ${state.recipe<0?'selected':''}>Custom mix</option>${D.recipes.map((r,i)=>`<option value="${i}" ${state.recipe===i?'selected':''}>${esc(r.name)}</option>`).join('')}</select></div><div class="mixer-row"><label>Theme</label><select data-input="theme">${D.themes.map(t=>`<option value="${t.id}" ${state.theme===t.id?'selected':''}>${esc(t.name)}</option>`).join('')}</select></div><p style="grid-column:1/-1;color:var(--muted);font-size:11px;margin:0">${esc(D.recipes[state.recipe]?.desc||'Custom mix')}</p></div></section>${window.PM56_NIER_STUDIO?window.PM56_NIER_STUDIO(EXT.ctx()):''}<section class="demo-section" style="margin-bottom:8px"><h3>Assistant chat</h3><div class="demo-section-body" style="display:block"><div class="mixer-row"><label>Working activity</label><select data-input="variant" data-family="2">${(()=>{const v=state.variants[2];const opts=[[1,'Orbit · Default'],[8,'Step Rail Simple']];let h=opts.map(([val,name])=>`<option value="${val}" ${v===val?'selected':''}>${name}</option>`).join('');if(v!==1&&v!==8)h+=`<option value="${v}" selected>Lab take ${v+1}</option>`;return h;})()}</select></div><p style="color:var(--muted);font-size:12px;margin:6px 0 0">Default: Orbit. Simplified: Step Rail Simple.</p><div class="mixer-row"><label>Motion voice</label><select data-input="motion-voice">${[['auto','Follow the theme'],['basic','Basic · ink'],['friendly','Friendly · hop'],['glass','Glass · depth'],['retro','Retro · type']].map(([v,n])=>`<option value="${v}" ${(state.motionVoice||'auto')===v?'selected':''}>${n}</option>`).join('')}</select></div><p style="color:var(--muted);font-size:12px;margin:6px 0 0">Every theme family moves with its own voice; pick one here to judge it on any theme.</p></div></section><section class="demo-section" style="margin-bottom:8px"><h3>Independently swappable concept families</h3><div class="demo-section-body" style="display:block">${families.map((f,i)=>`<div class="mixer-row"><label>${esc(f)}</label><select data-input="variant" data-family="${i}">${optionNames[i].map((n,j)=>`<option value="${j}" ${state.variants[i]===j?'selected':''}>${j+1}. ${esc(n)}</option>`).join('')}</select></div>`).join('')}</div></section>${window.PM56_POLISH?window.PM56_POLISH.gallery(EXT.ctx()):''}<div class="demo-grid">${Object.entries(triggerGroups).map(([name,items])=>`<section class="demo-section"><h3>${esc(name)}</h3><div class="demo-section-body">${items.map(x=>`<button class="demo-trigger" data-action="demo-trigger" data-trigger="${esc(x)}">${esc(x)}</button>`).join('')}</div></section>`).join('')}</div></div>${demoResizeHandles()}</section>`;
  }

  function positionOverlays(){
    if(state.menu){
      const anchor=document.querySelector(`[data-menu-anchor="${CSS.escape(state.menu.anchor)}"]`), root=document.querySelector('[data-overlay="root-menu"]');
      if(anchor&&root){
        if(state.menu.type==='lens'){
          const header=document.querySelector('.chat-header');
          const tr=document.querySelector('.transcript')||header;
          const hr=(header||anchor).getBoundingClientRect();
          const trr=tr.getBoundingClientRect();
          const w=Math.min(300, window.innerWidth-16);
          const left=clamp(anchor.getBoundingClientRect().right-w, 8, window.innerWidth-w-8);
          const top=clamp(hr.bottom+4, 8, window.innerHeight-8);
          root.style.left=`${left}px`; root.style.top=`${top}px`; root.style.width=`${w}px`;
          root.style.maxWidth='none';
          root.style.setProperty('--origin-x', `${clamp(anchor.getBoundingClientRect().left+anchor.offsetWidth/2-left, 18, w-18)}px`);
          root.style.setProperty('--origin-y','0px');
        } else {
        const ar=anchor.getBoundingClientRect(), gap=3;
        const rootW=root.offsetWidth, rootH=root.offsetHeight;
        let left=state.menu.side==='right'?ar.right-rootW:ar.left;
        if(state.menu.type==='model'||state.menu.type==='context'||state.menu.type==='thread-search') left=ar.right-rootW;
        /* F0b (e): a scoped model picker (opened from a sheet's trigger) grows from its
           trigger's left edge, as in the reference prototype, so it lies over the sheet
           instead of hanging off its left side. The composer's model menu keeps its right edge. */
        if(state.menu.type==='model'&&state.menu.scopedPicker) left=ar.left;
        left=clamp(left,8,window.innerWidth-rootW-8);
        const below=window.innerHeight-ar.bottom-8, above=ar.top-8;
        let top=below>=rootH+gap?ar.bottom+gap:Math.max(8,ar.top-rootH-gap);
        top=clamp(top,8,window.innerHeight-rootH-8);
        /* the model picker that opened above its trigger keeps its bottom edge while its list filters (its height springs
           from the top), from its first placement until the window's height changes */
        const pin=state.menu.type==='model'&&state.menu.pinBottom&&state.menu.pinBottom.vh===window.innerHeight?state.menu.pinBottom:null;
        if(!pin&&state.menu.type==='model'&&top<ar.top) state.menu.pinBottom={vh:window.innerHeight,px:Math.round(window.innerHeight-top-rootH)};
        root.style.left=`${left}px`;
        if(state.menu.pinBottom&&state.menu.type==='model'&&state.menu.pinBottom.vh===window.innerHeight){ root.style.top='auto'; root.style.bottom=`${state.menu.pinBottom.px}px`; }
        else { root.style.top=`${top}px`; root.style.bottom=''; }
        root.style.setProperty('--origin-x',`${clamp(ar.left+ar.width/2-left,18,rootW-18)}px`);root.style.setProperty('--origin-y',top>ar.bottom?'0px':'100%');
        const side=document.querySelector('[data-overlay="sidecar"]');
        if(side){
          const sideW=side.offsetWidth, sideH=side.offsetHeight;
          const rootRight=left+rootW;
          let sl=state.menu.side==='right'?rootRight+gap:left-sideW-gap;
          sl=clamp(sl,8,window.innerWidth-sideW-8);
          const overlap=sl<rootRight && sl+sideW>left;
          if(overlap){
            sl=state.menu.side==='right'
              ? Math.min(window.innerWidth-sideW-8, rootRight+gap)
              : Math.max(8, left-sideW-gap);
          }
          const row=document.querySelector(`.overlay-menu[data-overlay="root-menu"] [data-submenu="${CSS.escape(state.menu.sub||'')}"]`);
          const rowR=row&&row.getBoundingClientRect();
          /* a root still sprouting is scaled about its corner: the row's bottom is read where the root will stand */
          let rowBottom=rowR&&rowR.bottom;
          if(rowR){ const cs=getComputedStyle(root), m=new DOMMatrixReadOnly(cs.transform==='none'?undefined:cs.transform);
            if(m.d&&!m.isIdentity){ const oy=root.offsetTop+parseFloat(cs.transformOrigin.split(' ')[1]); rowBottom=oy+(rowR.bottom-m.f-oy)/m.d; } }
          let st=rowR?rowBottom-sideH:top;
          st=clamp(st,8,window.innerHeight-sideH-8);
          side.style.left=`${sl}px`;side.style.top=`${st}px`;
          side.style.setProperty('--origin-x', state.menu.side==='right'?'0%':'100%');
          side.style.setProperty('--origin-y','28%');
        }
        }
      }
    }
    sproutOverlays();
    if(state.hover){
      positionHoverCard();
    }
    syncChatDock();
  }
  function openMenu(type,anchor,extra={}){
    if(!extra.scopedPicker) scopedPicker=null;
    const anchorEl=document.querySelector(`[data-menu-anchor="${CSS.escape(anchor)}"]`);
    const rect=anchorEl?.getBoundingClientRect();
    const side=rect&&rect.left<window.innerWidth*.53?'right':'left';
    state.menu={type,anchor,side,sub:null,compactSub:null,query:'',...extra};state.hover=null;
    /* F0b (IMPACT A1-36): remember the sheet a scoped picker was opened from (see renderOverlays). */
    if(extra.scopedPicker&&state.dialog&&anchorEl&&anchorEl.closest('#pmOverlayRoot .dialog')) state.menu.fromDialog=state.dialog.type;
    renderOverlays();
    if(type==='lens'){
      requestAnimationFrame(()=>{ syncChatDock(); requestAnimationFrame(syncChatDock); });
    }
  }
  function toggleMenu(type,anchor,extra={}){
    if(state.menu&&state.menu.type===type&&state.menu.anchor===anchor){ closeMenu(); return; }
    openMenu(type,anchor,extra);
  }
  function closeMenu(){
    const anchor=state.menu?.scopedPicker?state.menu.anchor:null;
    state.menu=null;scopedPicker=null;renderOverlays();
    /* F0b (IMPACT A1-36): the queued return to the picker's trigger runs only when nothing took
       focus in the meantime (focus fell to <body>, or is still in a menu). It used to pull focus
       off a field the reader clicked to close the picker, and off a new sheet's hero or a
       sheet's focus return (DESIGN-SPEC 6.7) when the pick closed or swapped the sheet. */
    if(anchor)requestAnimationFrame(()=>{
      const a=document.activeElement;
      if(a&&a!==document.body&&!a.closest('.overlay-menu')) return;
      document.querySelector(`[data-menu-anchor="${CSS.escape(anchor)}"]`)?.focus({preventScroll:true});
    });
  }
  function setSubmenu(id){
    if(!state.menu)return;
    clearTimeout(submenuTimer);
    if(!id){ state.menu.sub=null; state.menu.compactSub=null; renderOverlays(); return; }
    if(isPhone()){state.menu.compactSub=id;state.menu.sub=null;} else {state.menu.sub=id;state.menu.compactSub=null;}
    renderOverlays();
  }
  function toast(title,detail=''){
    const t={id:uid('toast'),title,detail};state.toast.push(t);renderOverlays();setTimeout(()=>{state.toast=state.toast.filter(x=>x.id!==t.id);renderOverlays();},2800);
  }
  function openEditor(id,o){
    // Artifact aliases and plan tabs address one plan, never two copies.
    const planId=window.PM56_PLANS?.editorPlanId(id);
    if(planId){const existing=state.editorTabs.find(t=>window.PM56_PLANS?.editorPlanId(t)===planId);id=existing||'plan:'+planId;}
    if(HOSTED){ hostedOpen(id,o); return; }
    state.editorRevealed=true;if(!state.editorTabs.includes(id))state.editorTabs.push(id);state.activeEditor=id;renderApp();
  }
  function closeEditor(id){ if(HOSTED){ hostedClose(id); return; } const i=state.editorTabs.indexOf(id);if(state.editorTabs.length===1)state.editorRevealed=false;state.editorTabs=state.editorTabs.filter(x=>x!==id);if(state.activeEditor===id)state.activeEditor=state.editorTabs[Math.max(0,i-1)]||state.editorTabs[0]||null;renderApp(); }
  /* The thread arrives as one piece: a short crossfade of the whole list rather than each item's own entrance.
     It starts from 40% opacity, not 0: the old list is gone the instant the new one mounts, and fading up from
     nothing read as a blink to an empty pane (filmed). Same 180ms in every voice; the voice picks the path.
     One at a time: a restart from Demo Studio switches to its thread and cuts it in the same task. */
  let arriveAnim=null;
  function arriveAsOne(){
    const inner=document.querySelector('.transcript-inner');
    if(!inner||!inner.animate||(window.PM56_MOTION&&window.PM56_MOTION.reduced())) return;
    const v=motionVoice(), glass=v==='glass';
    const from={opacity:.4,transform:'translateY(4px)'}, to={opacity:1,transform:'none'};
    if(glass){ from.filter='blur(3px)'; to.filter='blur(0px)'; }
    const easing=v==='retro'?'steps(3, jump-start)':v==='friendly'?'cubic-bezier(.34,1.3,.64,1)':'cubic-bezier(.2,.8,.2,1)';
    if(arriveAnim){ try{ arriveAnim.cancel(); }catch(e){} }
    arriveAnim=inner.animate([from,to],{duration:180,easing});
    /* the turn spine is its own layer beside the list; it arrives with it */
    const spine=document.querySelector('.transcript .tx-spine-layer');
    if(spine&&spine.animate) spine.animate([{opacity:from.opacity},{opacity:1}],{duration:180,easing});
  }
  /* Round 3 (A): the primary run restarts in a thread whose later turns were on screen (armWorkGate g.cut). The
     transcript rewinds to the moment the work starts, as a thread switch would: no room is kept for what left
     (turn-stream cut), the reader is put on the card, now the last item, in this frame, and the list arrives as one
     piece. Before this, holdShrink floored the old height (1,222 px): the view sat on the empty floor for 741-920 ms,
     then followed it down 473-1,200 px. */
  function rewindTranscript(){
    finishEntrances();
    try{ const S=window.PM56_STREAM; if(S&&S.cut) S.cut(); }catch(e){}
    stickToBottom(true);
    arriveAsOne();
  }
  function switchThread(id){
    const t=state.threads.find(x=>x.id===id);if(!t)return;
    const prev=activeThread(); if(prev) state.drafts[prev.id]=state.composer;
    /* A turn still being written in the thread we leave finishes in the
       background: owners land their end state now, so returning shows it done. */
    if(prev&&prev.id!==id) notifyTurnOwners('cancel',prev.id);
    state.selectedThread=id;t.unread=0;state.composer=state.drafts[id]||'';state.menu=null;state.hover=null;state.decision=null;decisionExit=null;
    /* Activity Detail is per thread unless pinned (G1 B): pinned it stays and shows the new thread (a row picked in the
       old thread does not carry over); unpinned it closes, and the column gives its width back in the same render */
    if(state.activity.open&&prev&&prev.id!==id){ if(state.activity.pinned) state.activity.selected=null; else state.activity.open=false; }
    /* Leaving the thread abandons its work sequence; abandoning it without
       stopping the clock is the leak described above. state.work.running is
       cleared with it so the two never disagree -- a card that says "running"
       with no timer behind it is the next bug report. */
    stopWorkTimer(true); state.work.running=false;
    for(const k in state.works) state.works[k].running=false;
    /* the run stops here, so a held demo tail comes back with the rest of the thread */
    state.workGate=null;
    /* a room held under the thread we leave is not carried into the next one (turn-stream cut) */
    try{ const S=window.PM56_STREAM; if(S&&S.cut) S.cut(); }catch(e){}
    renderApp(false);scrollTranscriptToEnd(true);finishEntrances();
    arriveAsOne();
    /* The Multi Orbit demo thread plays its turn on entry: the first scripted
       run spawns just after the switch settles, and the chain does the rest. */
    if(id==='orbit-run'&&!state.works.orbitA){ setTimeout(()=>{ if(state.selectedThread==='orbit-run'&&!state.works.orbitA) startWorkingRec('orbitA'); },350); }
    if(id==='queue-demo'){
      setTimeout(()=>{
        if(state.selectedThread!=='queue-demo') return;
        if(!state.works.queueA || state.works.queueA.completed) startWorkingRec('queueA');
        state.sendQueue['queue-demo']=[
          {id:'q-demo-1', text:'After this run, add the concurrent-write-load check to the todo list.'},
          {id:'q-demo-2', text:'Then open the PR once the 42 tests are green.'}
        ];
        renderApp();
      },350);
    }
  }
  function mutateThread(id,fn){const t=state.threads.find(x=>x.id===id);if(t)fn(t);renderApp();}
  /* T1. The scroll-to-bottom appendMessage has always done, given a name so
     handleSend() can use the SAME mechanism rather than a second copy of it.
     handleSend pushed the user's turn onto the thread and rendered without it,
     so a sent message landed 2787px below the fold and stayed there --
     inView:false for 3s and elementFromPoint over its box returning null. */
  function scrollTranscriptToEnd(instant=false){ scrollToEnd('transcript',instant); }
  /* Chat WOW M1: an append follows the reader only when they are already at the
     bottom. A reader who scrolled up to read is never dragged back down by a
     receipt landing; the jump-to-latest control tells them something arrived. */
  function appendMessage(msg,thread=activeThread()){
    const TX=window.PM56_TX;
    if(TX?.isActive()){TX.append(thread,'messages',msg);TX.set(thread,'updated','now');TX.defer(()=>{renderApp();followIfSticky();});return msg;}
    thread.messages.push(msg);thread.updated='now';renderApp();followIfSticky();return msg;
  }

  /* ---- turn owners (Chat WOW M1) -------------------------------------
     "Busy" used to mean runningRecs() alone, so anything else that holds the
     assistant's turn -- a streaming reply, a scripted live turn -- could not
     make a send queue, show Stop, or hold the queue flush. Owners register
     {busy(tid), stop(tid), cancel(tid), reset()} and every busy test goes
     through turnBusy(). */
  const turnOwners=[];
  function registerTurnOwner(o){ if(o&&!turnOwners.includes(o)) turnOwners.push(o); return o; }
  function ownersBusy(tid){ for(const o of turnOwners){ try{ if(o.busy&&o.busy(tid)) return true; }catch(e){ console.error('PM56 turn owner busy() threw',e); } } return false; }
  function turnBusy(tid=state.selectedThread){ return runningRecs().length>0 || ownersBusy(tid); }
  function notifyTurnOwners(kind,tid){ for(const o of turnOwners){ try{ if(o[kind]) o[kind](tid); }catch(e){ console.error(`PM56 turn owner ${kind}() threw`,e); } } }
  /* Work-complete hooks may HOLD a chain's next run (return true) until they
     call releaseNextRun(recId) -- a revealed reply streaming under a finished
     card must finish before the next card mounts beneath it. */
  const workCompleteHooks=[];
  const heldNextRuns={};
  function onWorkComplete(fn){ workCompleteHooks.push(fn); }
  function releaseNextRun(recId){ const go=heldNextRuns[recId]; if(go){ delete heldNextRuns[recId]; go(); } }

  function startWorking(reset=false,rec=state.work){
    /* a run that starts from its beginning: a restart, Play on a finished or reset card, the boot autostart */
    const fresh=reset||rec.completed||!rec.started;
    if(reset||rec.completed){
      if(rec===state.work){ state.work={step:0,running:false,expanded:false,started:true,completed:false,elapsed:0,openPhase:null}; rec=state.work; }
      else { rec.step=0; rec.clock=0; rec.elapsed=0; rec.completed=false; rec.openPhase=null; delete rec.supersededBy; }
    }
    /* the primary run starting in a preloaded thread holds the fixture's later turns until it completes. Only a
       run that starts from its beginning arms it: a resume after a pause, a step or an inspect (each ends the gate,
       Round 3 C) keeps the thread as the reader left it instead of cutting its later turns away again */
    if(rec===state.work&&fresh) armWorkGate();
    rec.started=true;rec.running=true;renderApp();
    armWorkTimer();
  }
  function runningRecs(){
    const out=[]; if(state.work.running) out.push(state.work);
    for(const k in state.works){ if(state.works[k].running) out.push(state.works[k]); }
    return out;
  }
  /* The ONE place that installs the work interval (same leak contract as
     before: every path that abandons a run either pauses its record or lets
     this tick observe "nothing running" and stop itself). One 500ms tick
     advances EVERY running record: the primary keeps its historic
     one-step-per-2s cadence through the clock->step derivation, scripted
     records follow their own instance timelines, and rows land one at a
     time because renderers gate them on the half-second clock. */
  function armWorkTimer(){
    clearInterval(workTimer);
    if(workResting()){ workTimer=null; return; }   /* (pm7-perf lane C2, below: armed when the window has gone) */
    /* 500ms of MOTION time: a film tool that slows the clock slows the tick too. */
    workTimer=setInterval(workTick,window.PM56_CLOCK?window.PM56_CLOCK.ms(500):500);
  }
  window.addEventListener('pm56-clock-scale',()=>{ if(workTimer) armWorkTimer(); });
  /* pm7-perf lane C2: while PMConcept7's onboarding window is open over the app (PM56_HOST.onRest, 00-host.js) the
     work clock stands still: no tick, so no card or status-bar patch, and no follow glide (kickFollow). The clock
     advances by ticks, so when the window has gone it carries on from where it stopped, and a run that would have
     ended meanwhile ends then. A chain's next run waits too: its delay counts only the time the window is not open
     (seqArm). Under the window the run went on: its tick twice a second, glide and room frames 96-145 a second. */
  function workResting(){ return !!(HOSTED&&HOST.resting&&HOST.resting()); }
  /* A chain's next run (onRecComplete) is armed here. seqDue is when it falls due; at the opening it is put aside in
     seqPark with what is left of its delay, and armed again with that at the close; armed while the window is open, it
     is put aside whole. seqTimer keeps its id meanwhile, so the chain still counts as pending (maybeFlushQueue) and a
     reset or a thread switch (seqTimer=null) still ends it. Lane C3 (R1 review of lane C2): the delay used to be put
     aside only when it fell due under the window, so a visit that ended before then was not counted at all (1200 ms
     armed, the window open from +200 to +800 ms: the next run started at +1200 instead of +1800). */
  var seqDue=null, seqPark=null;
  function seqArm(fn,ms){ seqTimer=setTimeout(fn,ms); seqDue={fn,id:seqTimer,at:performance.now()+ms}; if(workResting()) seqRest(); }
  function seqRest(){
    const d=seqDue; seqDue=null;
    if(d&&seqTimer===d.id){ clearTimeout(seqTimer); seqPark={fn:d.fn,id:seqTimer,left:Math.max(0,d.at-performance.now())}; }
  }
  if(HOSTED&&HOST.onRest) HOST.onRest(on=>{
    if(on){ clearInterval(workTimer); workTimer=null; cancelGlide(); seqRest(); return; }
    if(runningRecs().length) armWorkTimer();
    const p=seqPark; seqPark=null;
    if(p&&seqTimer===p.id) seqArm(p.fn,p.left);
    followMoved=true; kickFollow();
  });
  function workTick(){
    // Hosted: a shell/Home resize drag owns the frame budget. The demo clock advances a fixed step
    // per tick, so skipping ticks while body.pm-resizing simply pauses the timeline mid-drag; the
    // next tick after release resumes it (no jump, no catch-up render storm).
    if(document.body && document.body.classList.contains('pm-resizing')) return;
    const live=runningRecs();
    if(!live.length){ stopWorkTimer(); return; }
    let transition=false;
    for(const rec of live){
      const list=workInstancesFor(rec);
      rec.clock=workClock(rec)+0.5;
      rec.elapsed=Math.floor(rec.clock);
      rec.step=workLiveIndex(rec);
      if(rec.clock>=workRunEnd(list)-1e-6){
        rec.clock=workRunEnd(list); rec.step=list.length-1;
        rec.completed=true; rec.running=false;
        onRecComplete(rec);
        transition=true;
      }
    }
    /* Chat WOW M1: a tick that only advanced clocks re-renders just the live
       cards (and the status bar's elapsed time). Completion, reveals and anything
       the light path cannot find fall back to the full render. */
    if(transition||!lightTick(live)) renderApp();
    if(!runningRecs().length){ stopWorkTimer(); maybeFlushQueue(); }
  }
  const STAMP_KEEP=['data-role','data-msg-type','data-family','data-turn','data-turn-pos'];
  /* pm7-perf lane C: a tick whose card would come out exactly as it is patches nothing. renderGen counts every render
     of the app and every scoped patch; when nothing rendered since the last light tick, a card whose markup is the
     string that tick patched it with is already that markup, and patchScope's measuring, scroll custody, hooks and
     frames would only find so (about one tick in four of the classic run changes nothing drawn; each such patch also
     stripped and re-set Pip's data-pip-run). The status bar likewise. lightTickGen is renderGen as the last light tick
     left it, or -1 when something else rendered during that tick (a hook): what that render drew is not known here. */
  var renderGen=0, appRenderGen=0, lightTickGen=-1, statusBarHtml=null, statusBarNode=null, statusBarGen=-1;
  const lightTickHtml=new WeakMap();
  function lightTick(live){
    const tr=tEl(), t=activeThread(), inner=tr&&tr.querySelector('.transcript-inner');
    if(!t||!inner) return false;
    const recs=new Set(live), covered=new Set(), clean=renderGen===lightTickGen, gen0=renderGen;
    let changed=false, own=0;
    for(const m of t.messages){
      if(m.type!=='working'||!messageVisible(m)) continue;
      const rec=workRecFor(m); if(!rec||!recs.has(rec)) continue;
      const raw=renderMessage(m,t); if(!raw) return false;
      let html=stampItem(raw,[['data-k',m.id?'msg:'+m.id:null]]);
      const key=(STAMP_HEAD.exec(html)||[])[3]; const km=key&&/\sdata-k="([^"]+)"/.exec(key);
      if(!km) return false;
      const node=inner.querySelector(`:scope > [data-k="${CSS.escape(km[1])}"]`);
      if(!node) return false;
      html=stampItem(html,STAMP_KEEP.map(a=>[a,node.getAttribute(a)]));
      if(clean&&lightTickHtml.get(node)===html){ covered.add(rec); continue; }
      if(!patchScope(node,html)) return false;
      lightTickHtml.set(node,html); changed=true; own++;
      covered.add(rec);
    }
    for(const r of live) if(!covered.has(r)) return false;
    /* only renderApp makes the status bar (never hosted): looked up once per app render */
    if(statusBarGen!==appRenderGen){ statusBarGen=appRenderGen; statusBarNode=document.querySelector('.status-bar'); statusBarHtml=null; }
    const sb=statusBarNode&&statusBarNode.isConnected?statusBarNode:null;
    if(sb){
      const sbHtml=renderStatusBar();
      if(sbHtml!==statusBarHtml){ statusBarHtml=sbHtml; const tpl=document.createElement('template'); tpl.innerHTML=sbHtml; if(tpl.content.firstElementChild) pmPatchNode(sb,tpl.content.firstElementChild); changed=true; }
    }
    /* nothing drawn changed: the overlays are re-patched only if their own markup changed, and keep their places */
    renderOverlays(changed?null:{still:true});
    /* every tick, changed or not: for a reader who is not following it is also what shows the pill as a card's FLIP grows */
    syncJumpBottom();
    lightTickGen=renderGen===gen0+own?renderGen:-1;
    return true;
  }
  function stopWorkTimer(killSequence){ clearInterval(workTimer); workTimer=null; if(killSequence){ clearTimeout(seqTimer); seqTimer=null; for(const k in heldNextRuns) delete heldNextRuns[k]; } }
  /* Sequencer. A finished scripted run reveals its gated messages (the
     renderChat filter reads `completed`), then either spawns the next run in
     the chain -- compacting this card via supersededBy -- or, as the turn's
     last burst, compacts itself after a beat. The timeout survives the tick
     stopping (stopWorkTimer() without the kill flag keeps it); only
     switchThread/reset/globalReset kill the chain. */
  function onRecComplete(rec){
    let hold=false;
    for(const fn of workCompleteHooks){ try{ if(fn(rec)===true) hold=true; }catch(e){ console.error('PM56 workComplete hook threw',e); } }
    const def=rec.runId&&D.workRuns&&D.workRuns[rec.runId];
    if(!def) return;                 // a PRIMARY record completing must not scroll the reader
    followIfSticky();
    /* (the pending successor delay is cleared here, as ever; what the rest hook holds of it goes too, or a visit to the
       onboarding window would arm the cleared delay again: seqRest and the close know it only by seqTimer's id, which
       stays) */
    clearTimeout(seqTimer); seqDue=null; seqPark=null;
    /* A finished card compacts when its successor enters the thread (startWorkingRec
       sets supersededBy at spawn time) or when the turn's answer starts streaming
       (turn-stream.js). */
    if(def.next&&D.workRuns[def.next.run]){
      const nid=def.next.run, pid=rec.id||rec.runId, delay=def.next.delayMs||1200;
      /* (its delay counts only the time PMConcept7's onboarding window is not open: seqArm, by armWorkTimer's rest hook) */
      const go=()=>{ clearTimeout(seqTimer); seqArm(()=>{ seqTimer=null; startWorkingRec(nid,pid); },delay); };
      if(hold) heldNextRuns[pid]=go; else go();
    }
  }
  /* recId separates the RECORD from the fixture RUN it plays, so a scripted
     live turn can replay a run without colliding with the fixture thread's
     record of the same run. Fixture chains keep recId === runId. */
  function startWorkingRec(runId,prevId,opts){
    if(!(D.workRuns&&D.workRuns[runId])) return;
    const recId=(opts&&opts.recId)||runId;
    state.works[recId]={step:0,running:true,expanded:false,started:true,completed:false,elapsed:0,openPhase:null,clock:0,runId,id:recId};
    if(prevId&&state.works[prevId]){ state.works[prevId].supersededBy=recId; state.works[prevId].expanded=false; }
    armWorkTimer(); renderApp(); followIfSticky();
    return state.works[recId];
  }
  function chainRootOf(runId){
    let cur=runId, guard=0;
    while(guard++<12){
      const prev=Object.keys(D.workRuns||{}).find(k=>D.workRuns[k].next&&D.workRuns[k].next.run===cur);
      if(!prev) return cur;
      cur=prev;
    }
    return runId;
  }
  function resetChain(runId){
    clearTimeout(seqTimer); seqTimer=null;
    const root=chainRootOf(runId);
    let cur=root, guard=0;
    while(cur&&guard++<12){ delete state.works[cur]; const d=D.workRuns[cur]; cur=d&&d.next&&d.next.run; }
    state.workTerminal={};
    startWorkingRec(root);
  }
  /* Scrub a record to a subject index. A scripted record keeps its clock
     (parked on the subject's start second, or the run end when completed);
     the primary DROPS its clock so the historic step-writers -- demo
     triggers, PM56_DEMO.setWorkStep, whole-object assignments -- stay exact
     through the clock->step*2 fallback. Scrubbing a scripted run to its end
     fires the sequencer exactly like a natural completion. */
  function scrubTo(rec,idx){
    const was=rec.completed;
    const list=workInstancesFor(rec);
    idx=clamp(Number(idx)||0,0,list.length-1);
    rec.step=idx; rec.completed=idx===list.length-1;
    if(rec.runId){ rec.clock=rec.completed?workRunEnd(list):list[idx].startAt; rec.elapsed=Math.floor(rec.clock); }
    else delete rec.clock;
    if(rec.runId&&rec.completed&&!was) onRecComplete(rec);
  }
  /* Round 3 (C): pausing the primary run from inside it (Pause, Step, a step's inspect or scrub, an Orbit jump,
     setWorkStep) ends its demo turn as Stop does: the held turns come back (settleWorkGate, the still reveal), so a
     paused thread is never left cut off (3 items for good, int 10). A later Play resumes without re-arming. */
  function endGateOnPause(rec){ if(rec===state.work&&state.workGate) state.workGate.ended=true; }
  function pauseWorking(rec=state.work){ rec.running=false; endGateOnPause(rec); if(!runningRecs().length) stopWorkTimer(); renderApp(); }
  function stepWorking(rec=state.work){ rec.running=false; rec.started=true; endGateOnPause(rec); scrubTo(rec,rec.step+1); if(!rec.runId) rec.elapsed+=3; if(!runningRecs().length) stopWorkTimer(); renderApp(); }
  function completeWorking(rec=state.work){ rec.running=false; rec.started=true; scrubTo(rec,1e9); if(!rec.runId) rec.elapsed=Math.max(rec.elapsed,134); rec.expanded=false; rec.openPhase=null; if(!runningRecs().length) stopWorkTimer(); renderApp(); if(!runningRecs().length) maybeFlushQueue(); }
  function restartRec(rec){ rec.step=0; rec.clock=0; rec.elapsed=0; rec.completed=false; rec.running=true; rec.started=true; rec.openPhase=null; delete rec.supersededBy; state.workTerminal={}; armWorkTimer(); renderApp(); }
  function resetWorking(rec=state.work){ if(rec.runId){ if(rec.id&&rec.id!==rec.runId){ restartRec(rec); return; } resetChain(rec.runId); return; } state.work=clone(DEFAULT.work); state.workTerminal={}; if(state.workGate) state.workGate.ended=true; /* as Stop: the turn is over */ if(!runningRecs().length) stopWorkTimer(); renderApp(); }

  function globalReset(){
    notifyTurnOwners('reset');
    stopWorkTimer(true);if(window.PM56_CTX&&window.PM56_CTX.reset)window.PM56_CTX.reset();safeStorage.del('pm56-prefs');D.models=clone(FIXTURE0.models);D.artifacts=clone(FIXTURE0.artifacts);{ const keepReply=state.replyMode; state=clone(DEFAULT); if(keepReply) state.replyMode=keepReply; /* a harness's reply mode survives Reset all */ }state.threads=clone(D.threads);state.questions=clone(D.questions);if(state.demoAutoStart){ armWorkGate(); /* Round 3 (A): Reset all is a rewind whatever was on screen */ if(state.workGate) state.workGate.cut=true; }renderApp(false);toast('Concept reset','All recipes, components, panels, threads, answers, artifacts, and working states returned to stock.');setTimeout(()=>{if(state.demoAutoStart)startWorking(true);},900);
  }

  function applyRecipe(i){i=Number(i);if(i<0){state.recipe=-1;renderApp();return;}const r=D.recipes[i];if(!r)return;state.recipe=i;state.variants=[...r.choices];renderApp();}
  function addReceipt(type,title,detail){appendMessage({id:uid(type),role:'system',type,title,detail,time:new Date().toISOString()});}

  /* Used by every path that empties the composer while it may still hold focus. */
  function clearComposerField(){
    const el=document.querySelector('textarea[data-input="composer"]');
    if(el && el.value!=='') el.value='';
  }
  function handleSend(){
    /* Send/Stop one-shots (send-stop.js): a click with nothing to send, or with the queue full, sputters; a send
       or a queue launches the plane; a send a pre-send validator refuses shakes and flashes. */
    const SS=window.PM56_SENDSTOP;
    const raw=state.composer.trim();if(!raw){SS?.sputter();syncSendStop();return;}
    if(turnBusy()){
      const q=queueOf();
      if(q.length>=2){ SS?.sputter();syncSendStop(); toast('Queue full','Send, edit, or cancel a queued message before adding another.'); return; }
      SS?.launch('queue');
      q.push({id:uid('q'), text:raw});
      state.composer='';
      clearComposerField();   /* enqueue empties the field too; same focus reason */
      renderApp();
      return;
    }
    SS?.launch('send');
    const out=deliverSend(raw);
    if(out&&out.admitted===false&&/^validator/.test(out.reason||'')){SS?.fail();syncSendStop();}
  }
  function maybeFlushQueue(){
    if(turnBusy() || seqTimer) return;
    const q=queueOf();
    if(!q.length) return;
    const next=q.shift();
    const outcome=deliverSend(next.text);
    /* B20-R3-F3: a held automatic flush keeps its queue entry unless the held
       input is already visible again (restored to the composer by the hold
       path). Flush runs only at work completion, so a restored entry waits
       for manual dispatch instead of retry-looping. Refs and destination are
       untouched: only the queue slot is preserved. */
    if(outcome && outcome.admitted!==true && outcome.restoreQueue===true){ q.unshift(next); renderApp(); }
  }
  function stopCurrentWork(){
    notifyTurnOwners('stop',state.selectedThread);
    stopWorkTimer(true);
    if(state.work.running) state.work.running=false;
    for(const k in state.works) if(state.works[k].running) state.works[k].running=false;
    /* Stop ends the turn: a demo run's held turns come back (settleWorkGate) */
    if(state.workGate) state.workGate.ended=true;
    renderApp();
  }
  function deliverSend(raw){
    const t=activeThread();
    /* PRE-SEND CLAIM (MODAL-012). A feature module may HOLD a submission
       before it is admitted to the thread -- a BrainStorm asked for in prose
       must reach its configuration modal, not the provider. A hook returning
       true owns the text and is responsible for restoring it if the user
       cancels; every hook that returns anything else leaves the ordinary send
       path exactly as it was. Registered through the shared composer runtime
       so no module has to reopen this function. */
    const RTc = (window.PM56_RUNTIME||{}).composer;
    const beforeSendCount=t.messages.length;
    /* B20-R02: unconditional validators run before ANY effect-claiming hook.
       A validator (e.g. browser-reference currentness) must see every
       submission — including /goal, Plan-revision and targeted/deferred sends
       that funnel here — before an earlier hook can admit it. A validator that
       throws fails closed: nothing is admitted and the draft is preserved. */
    if(RTc && RTc.preSendValidators && RTc.preSendValidators.length){
      for(let i=0;i<RTc.preSendValidators.length;i++){
        let claimed=false,decision=null;
        try{ decision=RTc.preSendValidators[i](extCtx(),t,raw);claimed=decision===true||decision?.claimed===true; }
        catch(err){ console.error('PM56 preSendValidator threw', err);
          try{ const vc=extCtx(); vc.toast('Send held — validation error','A pre-send check failed before anything was admitted. Nothing was sent and your draft is intact.'); vc.addReceipt('send-held','Send held — validation error','A pre-send validator threw (see console). No message, Goal, Plan revision or composer change occurred.'); }catch(e2){}
          renderApp();return {admitted:false,restoreQueue:true,reason:'validator_exception'}; }
        if(claimed){
          let admittedMsg=null;
          if(!decision?.preserveComposer){state.composer='';clearComposerField();
            admittedMsg=t.messages.slice(beforeSendCount).find(m=>m.role==='user'&&!m.isolatedSubmission&&String(m.body||'').trim()===raw);
            if(admittedMsg) RTc.commitAccepted?.(extCtx(),t,admittedMsg);
          }
          renderApp();
          /* B20-R3-F3: report the hold so deferred dispatch can keep the queue
             entry when the held input is visible nowhere else. A validator that
             visibly restored the text (stale refs land back in the composer)
             opts out via textPreserved; anything else fails safe to restore. */
          return {admitted:!!admittedMsg,restoreQueue:!admittedMsg&&decision?.textPreserved!==true,reason:'validator_hold'};
        }
      }
    }
    if(RTc && RTc.preSendHooks && RTc.preSendHooks.length){
      for(let i=0;i<RTc.preSendHooks.length;i++){
        let claimed=false,decision=null;
        try{ decision=RTc.preSendHooks[i](extCtx(),t,raw);claimed=decision===true||decision?.claimed===true; }
        catch(err){ console.error('PM56 preSendHook threw', err); }
        if(claimed){
          let admittedMsg=null;
          if(!decision?.preserveComposer){state.composer='';clearComposerField();
            admittedMsg=t.messages.slice(beforeSendCount).find(m=>m.role==='user'&&!m.isolatedSubmission&&String(m.body||'').trim()===raw);
            if(admittedMsg) RTc.commitAccepted?.(extCtx(),t,admittedMsg);
          }
          renderApp();
          /* A refusing hook can preserve an empty composer after a queued send.
             Keep that entry unless its text is already back in the composer;
             hooks that take ownership (MODAL-012) still consume the entry. */
          return {admitted:!!admittedMsg,restoreQueue:decision?.preserveComposer===true&&state.composer.trim()!==raw,reason:'hook_claim'};
        }
      }
    }
    state.draftHistory[t.id]??=[];state.draftHistory[t.id].push(raw);state.composer='';
    /* pmSyncAttrs deliberately will not write .value while the element is
       focused, so it cannot fight the caret mid-keystroke. Send is focused too,
       but it is a deliberate clear rather than a render racing the typist, so it
       clears the live field itself. Without this the message was sent and the
       text stayed visible in the box. */
    clearComposerField();
    const explanationPreference=window.PM56_ELI5?.resolve(t.id);
    const admittedMessage={id:uid('user'),role:'user',type:'text',body:raw,time:new Date().toISOString()};
    if(explanationPreference?.ok)admittedMessage.explanationPreference=clone(explanationPreference);
    t.messages.push(admittedMessage);
    /* Chat WOW: the composer text flies into this bubble (turn-stream.js). */
    window.PM56_STREAM?.sent(admittedMessage,t);
    const low=raw.toLowerCase();
    if(RTc && RTc.destination && (RTc.destination.kind==='plan-revision'||window.PM56_ROOM?.owns(RTc.destination.refId))){
      /* Plan revisions are normally claimed atomically by their pre-send owner. */
    }
    else if(low.startsWith('/goal')||/create|start|set/.test(low)&&low.includes('goal')){state.capabilities.goal=true;stampActivityCap('goal',true);revealActivityDomain('goal');addReceipt('goal-receipt','Goal Mode started','A durable goal artifact was created. View, edit, pause, resume, stop, clear, and inspect evidence in Activity Detail.');openEditor('goal-artifact');}
    else if(low.startsWith('/deep-plan')||low.includes('deep plan')){state.mode='Deep Plan';state.decision={type:'plan',mode:'review'};t.messages.push({id:uid('plan'),role:'system',type:'plan-card',artifactId:'plan-query',deep:true});openEditor('plan-query');}
    else if(low.startsWith('/plan')||/make|create|write/.test(low)&&low.includes('plan')){state.mode='Plan';state.decision={type:'plan',mode:'review'};t.messages.push({id:uid('plan'),role:'system',type:'plan-card',artifactId:'plan-query'});openEditor('plan-query');}
    else if(low.startsWith('/ask')){state.mode='Ask';t.messages.push({id:uid('assistant'),role:'assistant',type:'text',body:'Ask mode is active. I will answer and explain without making changes.',time:new Date().toISOString()});}
    else if(low.startsWith('/debug')||low.includes('debug')){state.mode='Debug';const wid=uid('run');t.messages.push({id:uid('work'),role:'system',type:'working',title:'Debugging',workId:wid});state.works[wid]={step:0,running:true,expanded:false,started:true,completed:false,elapsed:0,openPhase:null,clock:0};armWorkTimer();}
    else if(low.startsWith('/compact')){state.dialog={type:'compact'};}
    else if(low.startsWith('/todo')){state.activity={...state.activity,open:true,domain:'todo'};}
    else if(low.startsWith('/web')){const wid=uid('run');t.messages.push({id:uid('work'),role:'system',type:'working',title:'Web research',workId:wid});state.works[wid]={step:3,running:false,expanded:false,started:true,completed:false,elapsed:6,openPhase:null};}
    else{
      const example=window.PM56_ELI5_DEMOS?.reply(t,raw,explanationPreference,admittedMessage.id);
      /* Chat WOW: an ordinary reply streams in (turn-stream.js) unless a recorded
         example answers it, or a harness asked for instant replies. */
      const streamed=!example&&state.replyMode!=='instant'&&window.PM56_STREAM?.reply(extCtx(),t,raw,{explanationPreference,sourceId:admittedMessage.id});
      if(!streamed) t.messages.push(example||{id:uid('assistant'),role:'assistant',type:'text',body:explanationPreference?.effective
        ?'This example adds a reply to the conversation. You can try the message buttons and panels without changing your files.'
        :'I added this as a normal conversational turn so you can evaluate the reading rhythm, message actions, wide response layout, and persistent More Details surface.',time:new Date().toISOString(),explanationPreference:clone(explanationPreference||null)});
    }
    const finalMessage=t.messages[t.messages.length-1];
    /* A streaming placeholder is empty: the boundary is recorded when it finishes. */
    if(finalMessage?.role==='assistant'&&!finalMessage.streaming) window.PM56_AUTO_MEMORY?.boundary(t,finalMessage);
    RTc?.commitAccepted?.(extCtx(),t,admittedMessage);
    renderApp();
    scrollTranscriptToEnd();
    return {admitted:true,restoreQueue:false,reason:'sent'};
  }

  /* 15e: nineteen Demo Studio triggers used to funnel through one
     thread-switch map with no further branch, so they collapsed to nine
     distinguishable demos -- "BSD intervention", "BSD silent check" and "BSD
     timeout" all just selected the BSD thread and stopped. Every entry here
     lands on a state you can tell apart on screen. */
  const DEMO_EFFECTS={
    'Live subagents':()=>{switchThread('subagents');state.work={step:7,running:true,expanded:false,started:true,completed:false,elapsed:47,openPhase:null};state.activity={...state.activity,open:true,domain:'subagents'};renderApp();armWorkTimer();},
    'Blocked subagent':()=>{switchThread('subagents');state.work={step:7,running:false,expanded:true,started:true,completed:false,elapsed:96,openPhase:null};state.activity={...state.activity,open:true,domain:'subagents'};renderApp();addReceipt('blocked','Schema Reviewer blocked','Production schema modification requires explicit approval. The other agents continued.');},

    /* F0b (k): BSD receipts say noticed / re-checked / suggested; never intervened or blocked. */
    'BSD intervention':()=>{switchThread('bsd');addReceipt('bsd-advice','Back Seat Driver suggested a safer path','It noticed that rewriting a migration that already ran would lose the record of how to reverse it, re-checked, and suggested a new forward migration instead.');openDialog({type:'bsd'});},
    'BSD silent check':()=>{switchThread('bsd');addReceipt('bsd-evaluating','Back Seat Driver checked silently','The turn was reviewed and found materially sound, so nothing interrupted the primary agent.');},
    'BSD timeout':()=>{switchThread('bsd');addReceipt('tool-error','Back Seat Driver timed out','Advisor couldn\'t check this step (took too long). Your main work continues, and no note was recorded.');},

    'Context Focus':()=>{switchThread('context');state.capabilities.context='Focus';addReceipt('context-focus','Context Lens · Focus','Current files and final references prioritized; six superseded sources dropped in rank.');},
    'Context Mute':()=>{switchThread('context');state.capabilities.context='Mute';addReceipt('context-mute','Context Lens · Mute','Four superseded sources omitted from the active projection and still rehydratable.');},
    'Subcompact preview':()=>{switchThread('context');state.capabilities.context='Subcompact';openDialog({type:'compact'});},

    'Offline queue':()=>{switchThread('offline');addReceipt('offline','Offline · three turns queued','The execution host is unreachable. Sends are queued locally and nothing was lost.');},
    'Reconnect replay':()=>{switchThread('offline');addReceipt('reconnected','Reconnected · queue replayed','Three queued turns replayed in order; no command executed twice.');},

    'Attachment upload':()=>{switchThread('attachments');addReceipt('attachment','design-reference.png attached','Registered as an artifact and available to the model for this turn.');},
    'Unsupported attachment':()=>{switchThread('attachments');addReceipt('attachment-error','schema.dmp could not be attached','The selected model has no route for that type. The file stays available to tools.');},

    'Provider route change':()=>{switchThread('route');addReceipt('route-change','Route changed · Anthropic to Moonshot','The configured fallback account took the turn. Effort and persona were preserved.');},
    'Provider quota':()=>{switchThread('route');addReceipt('model-unavailable','Quota exhausted on the Anthropic work account','It resets in 3h 12m. The remaining accounts are still routable.');},

    'Provider auth failure':()=>{switchThread('no-models');addReceipt('model-unavailable','Authentication failed · z.ai','The stored credential was rejected. Re-authenticate to restore that provider.');},
    'No models':()=>{switchThread('no-models');addReceipt('model-unavailable','No configured model is reachable','Every account is unauthenticated, quota-limited, or offline.');openMenu('model','model');},

    'Open questionnaire':()=>{switchThread('questions');state.questionIndex=0;state.decision={type:'question'};renderApp();},
    /* Item 5 (2026-10-09): the deployment questionnaire written long (D.longQuestions), to judge the Ask Card's fit. */
    'Long answers questionnaire':()=>{switchThread('questions');state.questions=clone(D.longQuestions);state.questionIndex=0;state.decision={type:'question'};renderApp();},
    'Queue questionnaire':()=>{switchThread('questions');state.decision=null;state.questionQueue+=1;addReceipt('question-receipt','Questionnaire queued','It waits in the transcript and can be resumed without losing the draft.');},
    'Cancel and return':()=>{switchThread('questions');state.decision=null;addReceipt('question-receipt','Questionnaire cancelled','The explicit cancellation is recorded. Existing answers remain in thread history.');},

    'Plan approval':()=>{state.decision={type:'plan',mode:'review'};renderApp();},
    'Plan cancellation':()=>{state.decision=null;state.planStatus='cancelled';addReceipt('goal-receipt','Plan cancelled','The durable plan card stays in the transcript with View, Revise and Build.');},

    'Permission request':()=>{state.decision={type:'permission'};renderApp();},
    'Permission denial':()=>{state.decision=null;addReceipt('permission','Permission denied','The checkpoint remains available; no command was replayed.');},

    'Conflict mediation':()=>{state.decision={type:'conflict'};renderApp();},
    'Conflict resolution':()=>{state.decision=null;addReceipt('route-change','Parent mediation resolved','Composite indexes approved as the reversible first step; materialized views deferred.');},

    'Browser testing':()=>{switchThread('debug');state.work={step:10,running:false,expanded:true,started:true,completed:false,elapsed:52,openPhase:null};renderApp();},
    'Program testing':()=>{switchThread('debug');state.work={step:11,running:false,expanded:true,started:true,completed:false,elapsed:64,openPhase:null};renderApp();addReceipt('agent-work','Program test suite','42 unit and integration tests passed against the candidate index.');}
  };

  function runDemoTrigger(name){
    state.dialog=null;
    if(name.startsWith('Work · ')){
      const label=name.slice(7);const idx=D.workSteps.findIndex(x=>x.label===label);
      switchThread('query');state.work={step:Math.max(0,idx),running:false,expanded:true,started:true,completed:idx===D.workSteps.length-1,elapsed:Math.max(4,idx*11)};renderApp();return;
    }
    if(DEMO_EFFECTS[name]){DEMO_EFFECTS[name]();return;}
    const LIVE={'Live reply':'Walk me through the steps for the rollout.','Live agent turn':"Add the composite index and prove it's faster.",'Trouble mid-turn':'Fix the rollback path and apply it to staging.','Long agent turn':'Apply the tenant-first pattern across the module.'};
    if(LIVE[name]){
      /* a real send: the text is typed into the composer and Send is pressed, so
         the flight, the queue and the Stop button all behave as they would */
      switchThread('live-turn'); state.mode='Agent'; state.composer=LIVE[name]; renderApp();
      setTimeout(()=>{ const b=document.querySelector('[data-action="send"]'); if(b) b.click(); },240);
      return;
    }
    /* What is left here is genuinely one-thread-per-trigger; everything that
       shared a destination moved into DEMO_EFFECTS above. */
    const threadMap={'Crew coordination':'crew','Browser debug':'debug','New message anchor':'new-message','Artifact failure':'artifact-error','Goal replanning':'goal-replan'};
    if(threadMap[name])switchThread(threadMap[name]);
    if(name==='Start complete work'){switchThread('query');startWorking(true);return;}
    if(name==='Multi-orbit turn'){stopWorkTimer(true);delete state.works.orbitA;delete state.works.orbitB;switchThread('orbit-run');return;}
    if(name==='Queued Message Demo'){stopWorkTimer(true);delete state.works.queueA;switchThread('queue-demo');return;}
    if(name==='Pause work'){pauseWorking();return;}
    if(name==='Step work'){stepWorking();return;}
    if(name==='Complete work'){completeWorking();return;}
    if(name==='Reset work'){resetWorking();return;}
    if(name==='Show work history'){state.work.expanded=true;renderApp();return;}
    if(name==='Prepare questions'){state.decision={type:'question-preparing'};renderApp();setTimeout(()=>{if(state.decision?.type==='question-preparing'){state.decision={type:'question'};renderApp();}},1200);return;}
    if(name==='Plan revision'){state.decision={type:'plan',mode:'revise',feedback:''};renderApp();return;}
    const artifactMap={'Mermaid artifact':'mermaid-runtime','Interactive dashboard':'dashboard-query','Data explorer':'data-explorer','Architecture map':'architecture-map','Interactive quiz':'quiz-indexes','Periodic table':'periodic-capabilities','Flowchart':'flow-plan','Interactive chart':'chart-cost','Generated image':'generated-image','Test evidence':'test-evidence','Document artifact':'report-query','Deep Plan artifact':'plan-query','Artifact stale':'report-query'};
    if(artifactMap[name]){switchThread('visuals');openEditor(artifactMap[name]);return;}
    if(name==='ELI5 receipt'){state.capabilities.eli5=true;addReceipt('context-focus','ELI5 explanation','In simple terms: the new index lets the database jump directly to the right tenant and newest rows instead of checking almost everything.');return;}
    if(name==='Subcompact applied'){state.context.compacted=true;addReceipt('context-subcompact','Subcompact applied','18.4K tokens removed while active requirements and provenance remain available.');return;}
    if(name==='Subcompact cancelled'){addReceipt('context-subcompact','Subcompact cancelled','The preview was discarded and the active context was not changed.');return;}
    if(name==='Goal paused'||name==='Goal blocked'){switchThread('goal-replan');addReceipt('goal-receipt',name,name==='Goal blocked'?'Exact blocker: migration policy requires explicit approval.':'The current goal is paused and remains resumable.');return;}
    if(['BSD unavailable','BSD quota limited'].includes(name)){switchThread('bsd');addReceipt('bsd-advice',name,name==='BSD unavailable'?'Advisor couldn\'t check this step (the advisor model isn\'t available). Your main work continues.':'Advisor couldn\'t check this step (usage limit reached). Your main work continues.');return;}
    if(name==='Plain text conversation'){switchThread('plain');return;}
    if(name==='Archived threads'){state.historyMode=isNarrow()?'floating':'pinned';state.historySearch='Archived';renderApp();return;}
    if(name==='Cross-thread search'){openMenu('thread-search','thread-search',{query:'context'});return;}
    if(name==='Long response'){switchThread('plain');state.messageExpanded={};renderApp();return;}
    if(name==='Message details'){switchThread('plain');const msg=activeThread().messages.find(x=>x.role==='assistant');if(msg)state.messageDetails[msg.id]=true;renderApp();return;}
    if(name==='Edit and branch'){toast('Edit and branch','The selected user message would open in a new child branch with lineage.');return;}
    if(name==='Restore from point'){toast('Restore from point','A restorable checkpoint would create a new branch without mutating history.');return;}
    if(name==='Draft history'){switchThread('plain');state.composer='An unfinished per-thread draft restored from history.';state.draftHistory.plain=['First draft','A clearer second draft','An unfinished per-thread draft restored from history.'];renderApp();return;}
    const stepMap={'Web search':3,'Web fetch':4,'Browser debug':5,'Bash':6,'App control':9,'LSP analysis':11,'MCP tool':7};
    if(stepMap[name]!=null){switchThread('debug');state.work={step:stepMap[name],running:false,expanded:true,started:true,completed:false,elapsed:52};renderApp();return;}
    renderApp();
  }

  // Demo actions share the module chains with real gallery controls. Their origin
  // is explicit; callers pass values rather than creating a hidden DOM control.
  function runDemoAction(action, data, button, event){
    const values=Object.fromEntries(Object.entries(data||{}).map(([k,v])=>[k,String(v)]));
    values.action=action;
    const control=button||{dataset:values};
    if(action!=='reset-all') window.PM56_RECPLAY?.stopAll('another example');
    if(extRun(action,control,event,{demo:true})) return true;
    if(action==='reset-all'){globalReset();return true;}
    if(action==='demo-trigger'){runDemoTrigger(values.trigger||'');return true;}
    return extRunAfter(action,control,event,{demo:true});
  }

  /* F0b: the clicked menu row's rect, written on #pmOverlayRoot BEFORE any action runs
     closeMenu() (DESIGN-SPEC 4.5 origin, brief D.5). A sheet opened from the wand grows from
     that row; pmx-system.css reads --pmx-from-x/-y (the row's centre) and -w/-h. This also
     covers keyboard activation, which fires no pointerdown. Only #pmOverlayRoot is written. */
  function captureMenuOrigin(btn){
    if(!btn||!btn.closest('#pmOverlayRoot .overlay-menu')) return;
    const r=btn.getBoundingClientRect(), o=document.getElementById('pmOverlayRoot');
    if(!o||!r.width) return;
    o.style.setProperty('--pmx-from-x',`${Math.round(r.left+r.width/2)}px`);
    o.style.setProperty('--pmx-from-y',`${Math.round(r.top+r.height/2)}px`);
    o.style.setProperty('--pmx-from-w',`${Math.round(r.width)}px`);
    o.style.setProperty('--pmx-from-h',`${Math.round(r.height)}px`);
  }
  /* W4 (PM7 build 2026-10-29): a sheet's main button is acknowledged before its work runs. Starting something (a Crew,
     a schedule, a review) re-renders the chat and lays the whole page out again, about half a second before the next
     frame, and nothing repaints meanwhile (measured on Start Crew: a 575 ms click task, 212 ms of it the layout that
     snapScroll's first read forces, then 100-300 ms frames). ACD-475 wants a press acknowledged within 100 ms. So the
     press is recorded at once (a second press while it waits is dropped, so there is no double-commit window, UIW-025;
     keyboard and pointer reach this one path alike), the acknowledgement paints in the next frame (the button's
     pressed state, Pip's cheer and hop: pip.js, composited), and the press's own action runs in the task after that
     paint, with the same button and event: nothing is replayed or synthesised. A sheet closed meanwhile (Esc, Cancel)
     commits nothing. */
  let pendingCommit=null;
  function holdForAck(e,btn,a){
    if(!btn.matches('.pmx-sheet .pmx-primary, .pmx-sheet .pmx-foot .primary-button')) return false;
    const sheet=btn.closest('.pmx-sheet');
    if(!sheet||sheet.classList.contains('pmx-ghost')||btn.disabled||btn.getAttribute('aria-disabled')==='true') return false;
    if(pendingCommit) return true;
    const dialog=state.dialog;
    pendingCommit={e,btn,a};
    sheet.setAttribute('data-pmx-committing','1');
    requestAnimationFrame(()=>setTimeout(()=>{
      const p=pendingCommit; pendingCommit=null;
      if(sheet.isConnected) sheet.removeAttribute('data-pmx-committing');
      if(!p||state.dialog!==dialog||!btn.isConnected||btn.disabled) return;
      onAppClick(p.e,true);
    },0));
    return true;
  }
  function onAppClick(e,acked){
    if(HOSTED&&!HOST.inChat(e.target)) return;
    const btn=e.target.closest('[data-action]');
    const sub=e.target.closest('[data-submenu]');
    captureMenuOrigin(btn);
    if(sub&&state.menu&&!btn){ e.stopPropagation(); setSubmenu(sub.dataset.submenu); return; }
    if(!btn){if(state.menu&&!e.target.closest('.overlay-menu,.lens-dock'))closeMenu();return;}
    const a=btn.dataset.action;
    if(!acked&&holdForAck(e,btn,a)) return;
    if(btn.closest('.demo-dialog')&&(btn.classList.contains('demo-trigger')||a==='reset-all')){runDemoAction(a,btn.dataset,btn,e);return;}
    /* Stop (send-stop.js): the second click of a double-click on Send lands on the Stop it became, so a click with
       detail > 1 is never a stop (a time window would also swallow a fast deliberate stop); a stop-run click is the
       one "stopped" signal (a turn, goal or plan that ends any other way has "finished"). Before the module actions,
       so goals.js's chained stop-run never sees the double-click either. */
    if(a==='stop-run'){if(e.detail>1)return;window.PM56_SENDSTOP?.halt();}
    if(a==='send'&&e.detail>1&&!state.composer.trim())return;   /* the rest of a double-click on Stop: no sputter */
    if(a==='return-to-chat'){state.editorRevealed=false;renderApp();return;}
    if(HOSTED&&hostedColumnAction(a,btn,e)) return;
    if(handleScopedPickerAction(a,btn,e)) return;
    const preview=btn.closest('.ab-card');
    if(preview && ['open-activity','todo-show-item','open-agent','open-crew','open-change','open-artifact','collab-open-panel','collab-open-participant'].includes(a)){
      if(!['open-activity','todo-show-item'].includes(a)){
        const run=btn.dataset.run&&window.PM56_COLLAB?.run(btn.dataset.run);
        const domain=run?run.kind:a==='open-change'?'changes':a==='open-artifact'?'artifacts':a==='open-crew'?'crew':'subagents';
        let id=btn.dataset.id||btn.dataset.path||btn.dataset.run||btn.dataset.participant;
        if(a==='open-change'){const file=D.changes.find(c=>c.path===btn.dataset.path);id=file?.id||file?.path||id;}
        state.activity.open=true;state.activity.domain=domain;state.activity.scope='focus';
        state.activity.selected={domain,id};
        if(!state.activity.expanded.includes(domain))state.activity.expanded.push(domain);
        state.hover=null;renderApp();
        requestAnimationFrame(()=>document.querySelector('.activity-panel .pmap-detail,.activity-panel .collab-activity-body')?.scrollIntoView({block:'nearest'}));
        return;
      }
    }
    /* the domain Activity Detail shows before a module's open-activity hook moves it (activity-panel.js focuses the
       clicked domain first): its own icon again closes it */
    const activityShown=a==='open-activity'&&state.activity.open&&state.activity.scope==='focus'?state.activity.domain:null;
    /* Feature modules first, so a module can add an action or override one. */
    if(extRun(a,btn,e))return;
    if(a==='open-menu'){e.stopPropagation();const type=btn.dataset.menu,anchor=btn.dataset.menuAnchor;toggleMenu(type,anchor);return;}
    if(a==='context-menu'){e.stopPropagation();toggleMenu('context','context-ring');return;}
    if(a==='thread-menu'){e.stopPropagation();toggleMenu('thread',`thread-${btn.dataset.id}`,{threadId:btn.dataset.id});return;}
    if(a==='thread-search'){e.stopPropagation();toggleMenu('thread-search','thread-search');return;}
    if(a==='open-demo'){openDemoDialog();return;}
    if(a==='close-dialog'){if(state.dialog?.type==='demo'&&state.dialog.geom)lastDemoGeom={...state.dialog.geom};state.dialog=null;renderOverlays();return;}
    if(a==='reset-all'){globalReset();return;}
    if(a==='toggle-history'){const m=state.historyMode;state.historyMode = m==='floating' ? 'closed' : m==='pinned' ? (isNarrow()?'floating':'closed') : (isNarrow()?'floating':'pinned');renderApp();savePrefs();return;}
    if(a==='unpin-history'){state.historyMode='floating';renderApp();savePrefs();return;}
    if(a==='pin-history'){state.historyMode='pinned';renderApp();savePrefs();return;}
    if(a==='close-history'){state.historyMode='closed';renderApp();savePrefs();return;}
    if(a==='toggle-history-section'){
      const key=btn.dataset.section;
      if(!key) return;
      state.historySections=state.historySections||{pinned:true,recent:true,archived:false};
      state.historySections[key]=state.historySections[key]===false;
      renderApp();
      return;
    }
    if(HOSTED&&a==='project-chat-new-menu'){window.PM56_PROJECT_CHAT?.newMenu(btn);return;}
    if(HOSTED&&(a==='new-thread'||a==='select-thread'))window.PM56_PROJECT_CHAT?.close();
    if(a==='new-thread'){const id=uid('thread');state.threads.unshift({id,title:'New chat',status:'idle',pinned:false,archived:false,updated:'now',unread:0,model:selectedModel().name,summary:'New assistant conversation',messages:[]});if(window.PM56_CTX&&window.PM56_CTX.seedThread)window.PM56_CTX.seedThread(id);switchThread(id);return;}
    if(a==='select-thread'){if(e.target.closest('.thread-more'))return;switchThread(btn.dataset.id);return;}
    if(a==='toggle-thread-pin'){mutateThread(btn.dataset.id,t=>t.pinned=!t.pinned);state.menu=null;return;}
    if(a==='archive-thread'){mutateThread(btn.dataset.id,t=>{t.archived=true;t.pinned=false});state.menu=null;return;}
    if(a==='restore-thread'){mutateThread(btn.dataset.id,t=>{t.archived=false;t.updated='now'});state.menu=null;return;}
    if(a==='rename-thread'){const t=state.threads.find(x=>x.id===btn.dataset.id);state.dialog={type:'rename',threadId:t.id,value:t.title};state.menu=null;renderOverlays();return;}
    if(a==='save-thread-name'){const t=state.threads.find(x=>x.id===state.dialog.threadId);if(t)t.title=state.dialog.value.trim()||t.title;state.dialog=null;renderApp();return;}
    if(a==='fork-thread'){const src=state.threads.find(x=>x.id===btn.dataset.id);const id=uid('fork');const cloned=clone(src);cloned.messages=(cloned.messages||[]).filter(m=>!isInternalNote(m));state.threads.unshift({...cloned,id,title:`${src.title} · Fork`,pinned:false,archived:false,updated:'now',summary:`Forked from ${src.title}`});if(window.PM56_CTX&&window.PM56_CTX.seedThread)window.PM56_CTX.seedThread(id,src.id,'fork');state.menu=null;switchThread(id);toast('Thread forked',`Created a child branch from ${src.title}.`);return;}
    if(a==='select-editor'){if(e.target.closest('[data-action="close-editor"]'))return;state.activeEditor=btn.dataset.id;renderApp();return;}
    if(a==='close-editor'){e.stopPropagation();closeEditor(btn.dataset.id);return;}
    if(a==='open-artifact'){decisionExit=null;state.decision=null;openEditor(btn.dataset.id);return;}
    if(a==='open-agent'){openEditor(`thread-${btn.dataset.id}`);return;}
    if(a==='open-change'){openEditor(`file:${btn.dataset.path}`);return;}
    if(a==='open-work-doc'){openEditor(btn.dataset.id);return;}
    if(a==='toggle-message'){state.messageExpanded[btn.dataset.id]=!state.messageExpanded[btn.dataset.id];renderApp();return;}
    if(a==='message-details'){state.messageDetails[btn.dataset.id]=!state.messageDetails[btn.dataset.id];btn.blur();renderApp();return;}
    if(a==='copy-message'){const msg=activeThread().messages.find(x=>x.id===btn.dataset.id);const copiedId=btn.dataset.id;btn.blur();copyText(msg?(msg.body||msg.title||msg.detail||''):'','Message copied','The visible message text was copied without thread mutation.').then(ok=>{if(!ok)return;state.copyFlashId=copiedId;renderApp();if(copyFlashTimer)clearTimeout(copyFlashTimer);copyFlashTimer=setTimeout(()=>{state.copyFlashId=null;copyFlashTimer=null;renderApp();},1200);});return;}
    if(a==='edit-message'){toast('Edit and branch','A new child branch would open with the user message editable.');return;}
    if(a==='work-terminal-open'){
      const cardUi=btn.dataset.cardUi;
      const stepUid=btn.dataset.step;
      const rowIndex=Number(btn.dataset.row);
      const cur=state.workTerminal[cardUi];
      if(cur && cur.stepUid===stepUid && Number(cur.rowIndex)===rowIndex) delete state.workTerminal[cardUi];
      else state.workTerminal[cardUi]={stepUid, rowIndex};
      renderApp();
      return;
    }
    if(a==='work-terminal-close'){delete state.workTerminal[btn.dataset.cardUi];renderApp();return;}
    if(a==='work-demo-menu'){ const id=btn.dataset.cardUi; state.workDemoOpen=state.workDemoOpen||{}; state.workDemoOpen[id]=!state.workDemoOpen[id]; renderApp(); return; }
    if(['start-working','pause-working','step-working','complete-working','reset-working','toggle-work-history','inspect-work-step','toggle-work-phase'].includes(a)){
      /* Card-scoped work controls: a button inside a working card resolves
         that card's record through data-card (a workId or 'primary'); the
         ambient Demo Studio buttons carry no card and fall through to the
         primary, exactly as before. */
      const cardEl=btn.closest('[data-card]');
      const wid=cardEl?cardEl.dataset.card:'primary';
      const rec=(wid&&wid!=='primary'&&state.works[wid])||state.work;
      if(a==='start-working'){startWorking(false,rec);return;}
      if(a==='pause-working'){pauseWorking(rec);return;}
      if(a==='step-working'){stepWorking(rec);return;}
      if(a==='complete-working'){completeWorking(rec);return;}
      if(a==='reset-working'){resetWorking(rec);return;}
      if(a==='toggle-work-history'){const closing=!!rec.expanded;rec.expanded=!rec.expanded;renderApp();if(closing)letRoomGo(rec);return;}
      if(a==='inspect-work-step'){rec.running=false;endGateOnPause(rec);scrubTo(rec,Number(btn.dataset.value));if(!runningRecs().length)stopWorkTimer();renderApp();return;}
      if(a==='toggle-work-phase'){const k=btn.dataset.value, was=rec.openPhase;rec.openPhase=(rec.openPhase===k?null:k);renderApp();if(was!=null&&rec.openPhase==null)letRoomGo(rec);return;}
    }
    if(a==='open-activity'){
      if(!activityDefs()[btn.dataset.domain])return;
      const fromPreview=!!btn.closest('.ab-card');
      /* its own icon in the Activity bar again closes it (G1) */
      if(!fromPreview&&btn.closest('.activity-bar')&&activityShown===btn.dataset.domain){state.activity.open=false;state.hover=null;renderApp();focusActivityBarDomain(btn.dataset.domain);return;}
      state.activity.open=true;state.activity.domain=btn.dataset.domain;state.activity.scope='focus';if(!state.activity.expanded.includes(btn.dataset.domain))state.activity.expanded.push(btn.dataset.domain);state.hover=null;renderActivityCover();
      /* covering the messages, or opened from a hover card, focus goes into the panel; Escape brings it back to the icon */
      if(fromPreview||!activityDocked())focusActivityControl('.activity-panel [data-action="close-activity"]');
      return;
    }
    if(a==='focus-activity'){if(!activityDefs()[btn.dataset.domain])return;state.activity.domain=btn.dataset.domain;if(!state.activity.expanded.includes(btn.dataset.domain))state.activity.expanded.push(btn.dataset.domain);renderApp();return;}
    if(a==='toggle-activity-section'){const id=btn.dataset.domain;state.activity.expanded=state.activity.expanded.includes(id)?state.activity.expanded.filter(x=>x!==id):[...state.activity.expanded,id];renderApp();return;}
    if(a==='toggle-activity-filter'){state.activity.filterVisible=!state.activity.filterVisible;renderApp();return;}
    if(a==='toggle-activity-pin'){state.activity.pinned=!state.activity.pinned;renderApp();focusActivityControl('.activity-panel [data-action="toggle-activity-pin"]');return;}
    if(a==='close-activity'){const domain=state.activity.domain;state.activity.open=false;renderApp();focusActivityBarDomain(domain);return;}
    if(a==='context-details'){state.context.details=true;state.menu=null;renderApp();return;}
    if(a==='close-context-details'){state.context.details=false;renderOverlays();return;}
    if(a==='compact-now'){state.menu=null;state.dialog={type:'compact'};renderOverlays();return;}
    if(a==='apply-compaction'||a==='apply-subcompact'){state.context.compacted=true;state.capabilities.context='Auto';state.dialog=null;state.menu=null;addReceipt('context-subcompact','Context compacted','18.4K tokens removed · active requirements and provenance retained.');return;}
    if(a==='cancel-subcompact'){state.capabilities.context='Auto';state.menu.sub='context-lens';renderOverlays();return;}
    if(a==='export-context'){exportContextJson();return;}
    if(a==='raw-context'){toast('Raw projection opened','A redacted source-by-source projection would open in the editor.');return;}
    if(a==='set-persona'){state.persona=btn.dataset.value;closeMenu();renderApp();return;}
    if(a==='set-permissions'){state.permissions=btn.dataset.value;closeMenu();renderApp();return;}
    if(a==='set-worktree'){state.worktree=btn.dataset.value;closeMenu();renderApp();return;}
    if(a==='set-mode'){state.mode=btn.dataset.value;const sub={'Plan':'plan','Deep Plan':'deep-plan','Review':'review'}[state.mode];if(!sub){closeMenu();renderApp();}else{setSubmenu(sub);}return;}
    if(a==='set-thoroughness'){state.mode=btn.dataset.mode;state.thoroughness=btn.dataset.value;closeMenu();renderApp();return;}
    if(a==='set-plan-strategy'){state.mode=btn.dataset.mode;if(state.mode==='Deep Plan')state.deepPlanStrategy=btn.dataset.value;else state.planStrategy=btn.dataset.value;state.thoroughness=btn.dataset.value;closeMenu();renderApp();return;}
    /* Grill Me is a persistent check: it stays open so the user can see the tick land,
       exactly like the Fast-mode auxiliary row it visually matches. */
    if(a==='toggle-grill-me'){state.grillMe=!state.grillMe;renderOverlays();return;}
    if(a==='set-review-strategy'){state.mode='Review';state.reviewStrategy=btn.dataset.value;closeMenu();renderApp();return;}
    if(a==='model-provider'){state.modelProvider=btn.dataset.value;renderOverlays();return;}
    if(a==='set-model'){state.model=btn.dataset.value;const model=selectedModel();if(state.effort && !model.efforts.includes(state.effort))state.effort='';setSubmenu(`model:${model.id}`);renderApp();return;}
    if(a==='toggle-favorite'){e.stopPropagation();const id=btn.dataset.value;state.favorites=isFavorite(id)?state.favorites.filter(x=>x!==id):[...state.favorites,id];renderOverlays();return;}
    if(a==='set-effort'){state.model=btn.dataset.model;state.effort=btn.dataset.value;renderApp();renderOverlays();savePrefs();return;}
    if(a==='toggle-fast'){state.model=btn.dataset.model;state.fast=!state.fast;renderApp();renderOverlays();savePrefs();return;}
    if(a==='submenu-back'){state.menu.compactSub=null;state.menu.sub=null;renderOverlays();return;}
    if(a==='set-goal-cap'){state.capabilities.goal=btn.dataset.value==='On';stampActivityCap('goal',state.capabilities.goal);if(state.capabilities.goal)revealActivityDomain('goal');closeMenu();renderApp();savePrefs();return;}
    /* F0b (j), IMPACT A5-06: the legacy switch enforces nothing ("Preview: shown, not enforced
       yet"), so turning it on opens nothing: no Activity Detail, on invented or real Crews. */
    if(a==='set-crew-cap'){state.capabilities.crew=btn.dataset.value==='On';stampActivityCap('crew',state.capabilities.crew);closeMenu();renderApp();savePrefs();return;}
    if(a==='set-bsd-cap'){state.capabilities.bsd=btn.dataset.value;closeMenu();renderApp();savePrefs();return;}
    if(a==='set-context-cap'){state.capabilities.context=btn.dataset.value;if(btn.dataset.value==='Subcompact'){state.menu.sub='context-lens';renderOverlays();}else{closeMenu();addReceipt(btn.dataset.value==='Focus'?'context-focus':'context-mute',`Context Lens · ${btn.dataset.value}`,btn.dataset.value==='Focus'?'Current files and final references prioritized.':'Selected superseded sources omitted from the active projection.');}return;}
    if(a==='set-eli5-cap'){state.capabilities.eli5=btn.dataset.value==='On';closeMenu();renderApp();return;}
    if(a==='set-thought-cap'){state.capabilities.thought=btn.dataset.value;closeMenu();renderApp();return;}
    if(a==='set-thought-lines'){state.capabilities.thoughtLines=Number(btn.dataset.value);closeMenu();renderApp();return;}
    if(a==='open-questionnaire'){decisionExit=null;state.decision={type:'question'};renderApp();return;}
    if(a==='prev-question'){state.questionIndex=Math.max(0,state.questionIndex-1);renderApp();return;}
    if(a==='next-question'){const q=state.questions[state.questionIndex];if(q.required&&!questionFilled(q)){toast('Answer required','Complete this question or use Skip to return later.');return;}state.questionIndex=Math.min(state.questions.length-1,state.questionIndex+1);renderApp();return;}
    if(a==='answer-choice'){const q=state.questions[state.questionIndex];q.answer=btn.dataset.value;q.other='';renderApp();return;}
    if(a==='answer-multi'){const q=state.questions[state.questionIndex];q.answer=Array.isArray(q.answer)?q.answer:[];q.answer=q.answer.includes(btn.dataset.value)?q.answer.filter(x=>x!==btn.dataset.value):[...q.answer,btn.dataset.value];renderApp();return;}
    if(a==='skip-question'){state.questionIndex=Math.min(state.questions.length-1,state.questionIndex+1);toast('Question skipped','It remains queued and can be answered later.');renderApp();return;}
    if(a==='close-decision'){closeDecision();return;}
    if(a==='cancel-questionnaire'){closeDecision(false);addReceipt('question-receipt','Questionnaire cancelled','The explicit cancellation is recorded. Existing answers remain in thread history.');return;}
    if(a==='submit-questionnaire'){const missing=state.questions.find(q=>q.required&&!questionFilled(q));if(missing){toast('Required answers remain',missing.prompt);return;}decisionExit=null;state.decision={type:'question-submitting'};renderApp();setTimeout(()=>{closeDecision(false);state.questionQueue=Math.max(0,state.questionQueue-1);addReceipt('question-receipt','Questionnaire submitted','5 answers attached to the deployment planning context.');},950);return;}
    if(a==='revise-plan'){decisionExit=null;state.decision={type:'plan',mode:'revise',feedback:''};renderApp();return;}
    if(a==='build-plan'){decisionExit=null;state.decision={type:'plan',mode:'review'};renderApp();return;}
    if(a==='cancel-plan'){state.planStatus='cancelled';toast('Plan decision closed','The durable plan card remains in the transcript with View, Revise, and Build.');closeDecision();return;}
    if(a==='submit-plan-revision'){state.planRevision++;decisionExit=null;state.decision={type:'plan',mode:'review'};toast('Plan revision created',`Revision ${state.planRevision} is open in the editor and ready for review.`);openEditor('plan-query');return;}
    if(a==='approve-plan'){closeDecision(false);state.planStatus='building';state.mode='Agent';addReceipt('goal-receipt','Plan approved · Build started','The assistant switched from planning to execution and preserved the Plan artifact.');startWorking(true);return;}
    if(a==='open-permission'){decisionExit=null;state.decision={type:'permission'};renderApp();return;}
    if(a==='deny-permission'){closeDecision(false);addReceipt('permission','Permission denied','The checkpoint remains available; no action was replayed.');return;}
    if(a==='approve-permission'){closeDecision(false);scrubTo(state.work,5);startWorking();return;}
    if(a==='resolve-conflict'){closeDecision(false);addReceipt('route-change','Parent mediation resolved',btn.dataset.value==='indexes'?'Composite indexes approved as the reversible first step.':btn.dataset.value==='views'?'Materialized-view follow-up selected.':'Explicit schema-policy override recorded.');return;}
    if(a==='trigger-work-recovery'){decisionExit=null;state.decision={type:'permission'};renderApp();return;}
    if(a==='open-goal'){openEditor('goal-artifact');return;}
    if(a==='edit-goal'){toast('Goal edited','A material edit created Revision 5 and moved the Goal into Replanning.');addReceipt('goal-receipt','Goal replanning','Revision 5 · material scope change detected.');return;}
    /* The four goal-lifecycle verbs stay honest stubs until there is a goal
       model to act on. They are dispatched through PM56_EXT like everything
       else, so the Wave 2 Goals agent takes them over from goals.js with
       PM56_EXT.action('pause-goal', ...) -- no edit to this file. */
    if(a==='pause-goal'||a==='resume-goal'||a==='stop-goal'||a==='clear-goal'){toast(`Goal ${a.replace('-goal','')}`,'Not simulated yet: this concept has no goal model to act on.');return;}
    if(a==='open-bsd-details'){state.dialog={type:'bsd'};renderOverlays();return;}
    if(a==='dismiss-event'){const id=btn.dataset.id;const th=state.threads.find(x=>x.messages.some(m=>m.id===id));if(!th){toast('Nothing to dismiss','That receipt is no longer in any transcript.');return;}th.messages=th.messages.filter(m=>m.id!==id);renderApp();toast('Receipt dismissed','Removed from this transcript; the underlying event stays in thread history.');return;}
    if(a==='restore-draft'){const list=state.draftHistory[state.selectedThread]||[];if(!list.length){toast('No earlier draft','Nothing has been sent from this thread yet.');return;}state.composer=list[list.length-1];state.drafts[state.selectedThread]=state.composer;renderApp();toast('Draft restored',`Restored the most recent of ${list.length} saved drafts.`);return;}
    if(a==='attach'){addReceipt('attachment','Uploading design-reference.png','82% · image preview and artifact registration in progress.');return;}
    if(a==='send'){handleSend();return;}
    if(a==='scroll-to-bottom'){scrollTranscriptToEnd();return;}
    if(a==='stop-run'){stopCurrentWork();return;}
    if(a==='queue-edit'){
      const q=queueOf(); const i=q.findIndex(x=>x.id===btn.dataset.id); if(i<0)return;
      const [entry]=q.splice(i,1); state.composer=entry.text; renderApp(); return;
    }
    if(a==='queue-send-now'){
      const q=queueOf(); const i=q.findIndex(x=>x.id===btn.dataset.id); if(i<0)return;
      const [entry]=q.splice(i,1);
      /* Send now steers (DL-108, ACD-219): the reply being written keeps what
         it has written and the steered message is delivered now. It is not a
         Stop, so the rest of the queue does not advance. */
      if(ownersBusy(state.selectedThread)) notifyTurnOwners('steer',state.selectedThread);
      const outcome=deliverSend(entry.text);
      /* B20-R3-F3: a veto or validator exception keeps the queue entry in its
         slot unless the held input is already visible again (restored to the
         composer by the hold path). Never overwrites another draft and never
         touches refs, destination or entry identity. */
      if(outcome && outcome.admitted!==true && outcome.restoreQueue===true){ q.splice(Math.min(i,q.length),0,entry); renderApp(); }
      return;
    }
    if(a==='demo-trigger'){runDemoTrigger(btn.dataset.trigger);return;}
    if(a==='jump-search-result'){state.menu=null;switchThread(btn.dataset.thread);setTimeout(()=>{const el=document.querySelector(`[data-message-id="${CSS.escape(btn.dataset.message)}"]`);el?.scrollIntoView({block:'center',behavior:'smooth'});},50);return;}
    if(a==='show-archived'){state.historySearch='';state.historyMode=isNarrow()?'floating':'pinned';state.menu=null;renderApp();requestAnimationFrame(()=>{const hs=document.querySelector('[data-scroll-key="history"]');if(hs)hs.scrollTop=hs.scrollHeight;});return;}
    if(a==='search-current-demo'){state.menu.query='query';renderOverlays();return;}
    if(a==='toggle-mermaid-source'){state.artifactState.mermaidSource=!state.artifactState.mermaidSource;renderApp();return;}
    if(a==='copy-mermaid'){copyText(MERMAID_SOURCE,'Mermaid source copied','The source artifact remains independently editable.');return;}
    if(a==='chart-metric'){state.artifactState.chartMetric=btn.dataset.value;renderApp();return;}
    if(a==='data-filter'){state.artifactState.dataFilter=btn.dataset.value;renderApp();return;}
    if(a==='quiz-answer'){state.artifactState.quizAnswer=Number(btn.dataset.value);renderApp();return;}
    if(a==='periodic-cell'){toast(btn.dataset.value,'Capability details would open in a linked inspector.');return;}
    if(a==='retry-artifact'){state.artifactState.retrying=true;toast('Renderer retrying','Source fallback remains available during recovery.');setTimeout(()=>{const art=D.artifacts.find(x=>x.id===btn.dataset.id);if(art)art.status='ready';state.artifactState.retrying=false;renderApp();},900);return;}
    /* Nothing built in matched: give late-registered module handlers a turn. */
    if(extRunAfter(a,btn,e))return;
  }
  document.addEventListener('click',e=>onAppClick(e,false));

  document.addEventListener('input',e=>{
    const k=e.target.dataset.input;if(!k)return;
    if(k==='composer'){const had=!!state.composer.trim();state.composer=e.target.value;state.drafts[state.selectedThread]=state.composer;if(!had&&state.composer.trim())window.PM56_SENDSTOP?.ignite();syncSendStop();return;}
        if(k==='history-search'){state.historySearch=e.target.value;renderApp();return;}
        if(k==='shared-choice-search'&&state.menu?.type==='choice'){state.menu.query=e.target.value;renderOverlays();return;}
    if(k==='model-search'){state.modelSearch=e.target.value;renderOverlays();return;}
        if(k==='thread-global-search'){state.menu.query=e.target.value;renderOverlays();return;}
    if(k==='rename-thread'){state.dialog.value=e.target.value;return;}
    if(k==='question-text'){state.questions[state.questionIndex].answer=e.target.value;return;}
    if(k==='question-other'){const q=state.questions[state.questionIndex];if(!q)return;q.other=e.target.value;if(q.type==='choice')q.answer='';if(q.type==='text')q.answer=e.target.value;return;}
    if(k==='plan-feedback'){state.decision.feedback=e.target.value;return;}
  });

  document.addEventListener('change',e=>{
    const k=e.target.dataset.input;if(!k)return;
    if(k==='recipe'){applyRecipe(e.target.value);openDemoDialog();return;}
    if(k==='theme'){applyTheme(e.target.value);savePrefs();return;}
    if(k==='variant'){const f=Number(e.target.dataset.family);state.variants[f]=clamp(Number(e.target.value),0,familyMax(f));state.recipe=-1;renderApp();return;}
    if(k==='motion-voice'){state.motionVoice=e.target.value;renderApp();return;}
  });

  document.addEventListener('keydown',e=>{
    if((e.metaKey||e.ctrlKey)&&e.key==='Enter'&&document.activeElement?.matches('[data-input="composer"]')){e.preventDefault();handleSend();}
    if(e.key==='Escape'){
      if(state.menu){closeMenu();return;}
      if(state.dialog){if(state.dialog.type==='collab-configure'){EXT._actions['collab-modal-cancel'](EXT.ctx(),null,e);return;}if(window.PM56_CTX&&window.PM56_CTX.cancelPreview&&window.PM56_CTX.cancelPreview(state.dialog,'escape'))return;{/* F0b: Escape runs a pmx sheet's own cancel (its x), like the scrim (DESIGN-SPEC 6.7, 4.6). */const x=document.querySelector('#pmOverlayRoot .pmx-sheet .pmx-close');if(x){x.click();return;}}if(state.dialog.type==='demo'&&state.dialog.geom)lastDemoGeom={...state.dialog.geom};state.dialog=null;renderOverlays();return;}
      if(state.context.details){state.context.details=false;renderOverlays();return;}
      if(state.hover){state.hover=null;syncHoverCard();return;}
      if(state.activity.open){const domain=state.activity.domain;state.activity.open=false;renderApp();focusActivityBarDomain(domain);return;}
      if(state.historyMode==='floating'&&document.body.dataset.phDrawer!=='pinned'){state.historyMode='closed';renderApp();return;}
      if(state.decision||decisionExit){closeDecision();}
    }
  });

  document.addEventListener('pointermove',e=>{
    lastPointer={x:e.clientX,y:e.clientY};
    /* Leaving the 5px still circle restarts the stationary timer, never residence. */
    if(tipPending){
      const dx=e.clientX-tipPending.x,dy=e.clientY-tipPending.y;
      if(dx*dx+dy*dy>TIP_STILL_PX*TIP_STILL_PX){ tipPending.stillSince=performance.now();tipPending.x=e.clientX;tipPending.y=e.clientY; }
    }
    if(state.hover?.type==='text'){
      const anchor=e.target.closest?.('[data-hover-tip]');
      if(!anchor||(anchor.dataset.hoverKey||'')!==(state.hover.key||'')){
        /* A direct anchor-to-anchor move arms the new anchor's dwell in pointerover before this move arrives;
           that residence timer belongs to the new anchor, so only the stale open tip is dropped here. */
        if(!(anchor&&tipPending&&(anchor.dataset.hoverKey||'')===tipPending.key)) clearTimeout(hoverTimer);
        state.hover=null;syncHoverCard();
      }
    }
  },{passive:true});
  document.addEventListener('pointerover',e=>{
    /* Plain-text hover tips first so they still work inside open menus and
       drawers (those surfaces live under state.menu / overlay root). Tips wait
       for deliberate intent (F3-523): 1600ms of residence plus a still pointer. */
    const tip=HOSTED?null:e.target.closest('[data-hover-tip]');   /* hosted: PMConcept7's hover controller owns text tags */
    if(tip){
      const key=tip.dataset.hoverKey||'';
      /* A press on this anchor dismissed its tip; keep it shut until pointerout. */
      if(key===tipSuppressKey){ clearTimeout(hoverTimer); tipPending=null; return; }
      if(state.hover && state.hover.type==='text' && state.hover.key===key) return;
      /* Crossing between an anchor's children must not restart residence. */
      if(tipPending && tipPending.key===key) return;
      clearTimeout(hoverTimer);
      const now=performance.now();
      tipPending={key,tipText:tip.dataset.hoverTip||'',el:tip,stillSince:now,x:e.clientX,y:e.clientY};
      hoverTimer=setTimeout(tipTryOpen,TIP_RESIDE_MS);
      return;
    }
    if(state.menu){
      if(e.target.closest('[data-overlay="sidecar"]')) return;
      const sub=e.target.closest('[data-submenu]');
      if(sub){clearTimeout(submenuTimer);setSubmenu(sub.dataset.submenu);return;}
      const item=e.target.closest('[data-overlay="root-menu"] .menu-item, [data-overlay="root-menu"] .model-row');
      if(item && !item.hasAttribute('data-submenu') && (state.menu.sub||state.menu.compactSub)){
        setSubmenu(null);
      }
      return;
    }
    const act=e.target.closest('[data-hover-domain]');
    if(act){
      const domain=act.dataset.hoverDomain;
      if(state.hover && state.hover.type==='activity'){
        clearTimeout(hoverTimer);
        if(state.hover.domain!==domain){ state.hover={type:'activity',domain}; syncHoverCard(); requestAnimationFrame(()=>positionHoverCard()); }
        return;
      }
      clearTimeout(hoverTimer);
      hoverTimer=setTimeout(()=>{ state.hover={type:'activity',domain}; syncHoverCard(); requestAnimationFrame(()=>positionHoverCard()); },ACT_PREVIEW_MS);
      return;
    }
  });
  document.addEventListener('pointerout',e=>{
    /* pmPatch during work ticks disconnects the old node and fires pointerout.
       Ignore those — the replacement node is still under the cursor. */
    if(!e.target||!e.target.isConnected) return;
    const act=e.target.closest('[data-hover-domain],[data-hover-tip]');
    if(act&&!act.contains(e.relatedTarget)){
      clearTimeout(hoverTimer);
      tipPending=null;
      if(act.hasAttribute('data-hover-tip') && (act.dataset.hoverKey||'')===tipSuppressKey) tipSuppressKey=null;
      hoverTimer=setTimeout(()=>{
        if(!document.querySelector('.hover-card:hover')){
          state.hover=null;
          syncHoverCard();
        }
      },TIP_CLOSE_MS);
    }
  });
  /* Keyboard focus opens a text tip after 1000ms of continuous focus (F3-523).
     Activity-bar domain buttons keep their own immediate focus preview in
     activity-bar.js, so focus there is left entirely alone. */
  document.addEventListener('focusin',e=>{
    if(!e.target||!e.target.closest||e.target.closest('[data-hover-domain]')) return;
    if(HOSTED) return;   /* PMConcept7's hover controller owns text tags */
    const tip=e.target.closest('[data-hover-tip]');
    clearTimeout(hoverTimer);
    tipPending=null;
    if(!tip) return;
    const key=tip.dataset.hoverKey||'';
    if(key===tipSuppressKey) return;
    if(state.hover&&state.hover.type==='text'&&state.hover.key===key) return;
    const tipText=tip.dataset.hoverTip||'';
    hoverTimer=setTimeout(()=>{
      if(!tip.isConnected||!tip.contains(document.activeElement)) return;
      state.hover={type:'text',tip:tipText,key};
      syncHoverCard();
      requestAnimationFrame(()=>positionHoverCard());
    },TIP_FOCUS_MS);
  });
  document.addEventListener('focusout',e=>{
    if(!e.target||!e.target.closest||e.target.closest('[data-hover-domain]')) return;
    const tip=e.target.closest('[data-hover-tip]');
    if(!tip) return;
    clearTimeout(hoverTimer);
    tipPending=null;
    const key=tip.dataset.hoverKey||'';
    if(state.hover&&state.hover.type==='text'&&state.hover.key===key){
      hoverTimer=setTimeout(()=>{ state.hover=null; syncHoverCard(); },TIP_CLOSE_MS);
    }
  });

  document.addEventListener('pointerdown',e=>{
    /* Send/Stop (send-stop.js): a pressed chip drops its tip, a pending one too, so no tip re-renders over the hero */
    if(e.target.closest('.sendstop')){clearTimeout(hoverTimer);if(state.hover){state.hover=null;syncHoverCard();}}
    const ta=e.target.closest('[data-hover-tip]');
    if(ta){clearTimeout(hoverTimer); tipPending=null; tipSuppressKey=ta.dataset.hoverKey||''; if(state.hover?.type==='text'){state.hover=null;syncHoverCard();}}
    const actBtn=e.target.closest('[data-action="open-activity"]');
    /* A preview footer must survive through click. Removing its overlay on
       pointerdown disconnects the button before click can dispatch. Bar
       triggers are in the patched app tree and can still dismiss eagerly. */
    if(actBtn&&!actBtn.closest('.ab-card')){
      clearTimeout(hoverTimer);
      if(window.PM56_AB&&window.PM56_AB.dismissActivityHover)window.PM56_AB.dismissActivityHover();
      /* with nothing open there is nothing to take down (SW-01: every first Activity press re-rendered the overlays) */
      if(state.hover){ state.hover=null; renderOverlays(); }
    }
    const resizeHandle=e.target.closest('[data-dialog-resize]');
    if(resizeHandle&&state.dialog?.type==='demo'){
      e.preventDefault();
      const g=state.dialog.geom||defaultDemoGeom();
      const el=document.querySelector('.demo-dialog');
      resizeHandle.setPointerCapture?.(e.pointerId);
      dragState={kind:'demo-resize',dir:resizeHandle.dataset.dialogResize,startX:e.clientX,startY:e.clientY,orig:{...g},el,handle:resizeHandle};
      el?.classList.add('resizing');resizeHandle.classList.add('dragging');
      return;
    }
    const dragBar=e.target.closest('[data-dialog-drag]');
    if(dragBar&&state.dialog?.type==='demo'&&!e.target.closest('button,select,input,a,[data-action]')){
      e.preventDefault();
      const g=state.dialog.geom||defaultDemoGeom();
      const el=document.querySelector('.demo-dialog');
      dragBar.setPointerCapture?.(e.pointerId);
      dragState={kind:'demo-move',startX:e.clientX,startY:e.clientY,orig:{...g},el};
      el?.classList.add('dragging');
      return;
    }
    const handle=e.target.closest('[data-resize]');if(!handle)return;
    e.preventDefault();handle.setPointerCapture?.(e.pointerId);dragState={kind:handle.dataset.resize,startX:e.clientX,editor:state.editorWidth,history:state.historyWidth,activity:state.activityWidth};handle.classList.add('dragging');
  });
  document.addEventListener('pointermove',e=>{
    if(!dragState)return;
    if(dragState.kind==='demo-move'){
      const g=clampDemoGeom({...dragState.orig,left:dragState.orig.left+(e.clientX-dragState.startX),top:dragState.orig.top+(e.clientY-dragState.startY)});
      state.dialog.geom=g;applyDemoGeomStyles(dragState.el,g);return;
    }
    if(dragState.kind==='demo-resize'){
      const dx=e.clientX-dragState.startX, dy=e.clientY-dragState.startY, o=dragState.orig, dir=dragState.dir;
      let left=o.left, top=o.top, width=o.width, height=o.height;
      if(dir.includes('e')) width=o.width+dx;
      if(dir.includes('s')) height=o.height+dy;
      if(dir.includes('w')){width=o.width-dx;left=o.left+dx;}
      if(dir.includes('n')){height=o.height-dy;top=o.top+dy;}
      const g=clampDemoGeom({left,top,width,height});
      // When clamping width/height from n/w edges, keep the opposite edge anchored.
      if(dir.includes('w')&&g.width!==width) g.left=o.left+o.width-g.width;
      if(dir.includes('n')&&g.height!==height) g.top=o.top+o.height-g.height;
      const final=clampDemoGeom(g);
      state.dialog.geom=final;applyDemoGeomStyles(dragState.el,final);return;
    }
    const dx=e.clientX-dragState.startX;
    if(dragState.kind==='editor')state.editorWidth=clamp(dragState.editor+(dx/window.innerWidth)*100,25,72);
    if(dragState.kind==='history')state.historyWidth=clamp(dragState.history+dx,170,360);
    if(dragState.kind==='activity')state.activityWidth=clamp(dragState.activity+dx,240,480);
    document.documentElement.style.setProperty('--editor-w',`${state.editorWidth}%`);document.documentElement.style.setProperty('--history-w',`${state.historyWidth}px`);document.documentElement.style.setProperty('--activity-w',`${state.activityWidth}px`);
    if(dragState.kind==='activity') fitActivityTabs();
  });
  document.addEventListener('pointerup',()=>{
    if(!dragState)return;
    if(dragState.kind==='demo-move'||dragState.kind==='demo-resize'){
      dragState.el?.classList.remove('dragging','resizing');
      dragState.handle?.classList.remove('dragging');
      if(state.dialog?.geom)lastDemoGeom={...state.dialog.geom};
      dragState=null;return;
    }
    const settledKind=dragState.kind;
    document.querySelectorAll('.dragging').forEach(x=>x.classList.remove('dragging'));dragState=null;savePrefs();
    if(settledKind==='editor'&&state.activity.open)renderApp();
    /* the column holds while the panel's edge drags; on release it takes the new width, and the messages theirs back */
    else if(settledKind==='activity') renderApp();
  });

  window.addEventListener('resize',()=>{
    // Settle the host ladder before deciding against its inner column width.
    if(HOSTED&&window.PMW?.narrow?.update) PMW.narrow.update();
    const nextPhone=isPhone();
    const phoneChanged=nextPhone!==phoneLayout;
    phoneLayout=nextPhone;
    const nextActivityPin=activityDocked();
    const activityPinChanged=nextActivityPin!==activityDockLayout;
    activityDockLayout=nextActivityPin;
    if(state.dialog?.type==='demo'&&state.dialog.geom){
      state.dialog.geom=clampDemoGeom(state.dialog.geom);lastDemoGeom={...state.dialog.geom};
      applyDemoGeomStyles(document.querySelector('.demo-dialog'),state.dialog.geom);
    }
    if(state.menu||state.hover)renderOverlays();
    const full=phoneChanged||(isNarrow()&&state.historyMode==='pinned');
    if(full||(activityPinChanged&&!moveActivityPanel(nextActivityPin)))renderApp();
    else { syncJumpBottom(); if(!activityPinChanged) fitActivityTabs(); }
  });

  // Public deterministic concept API used by the Demo Studio and automated inspection.
  let demoArrival=null;   /* lab-only: the candidate arrivePrepare chose */
  window.PM56_DEMO={
    getState:()=>clone(state),
    reset:globalReset,
    setTheme:(id)=>applyTheme(id),
    setRecipe:(i)=>applyRecipe(i),
    setVariant:(family,option)=>{const f=Number(family);state.variants[f]=clamp(Number(option),0,familyMax(f));state.recipe=-1;renderApp();},
    selectThread:switchThread,
    pinActivity:(on=true)=>{state.activity.pinned=!!on;renderApp();},
    /* pick (optional): a row to open with it, by id or by { title } (the work panel's owner link names a subagent by
       its title; A5) */
    openActivity:(domain,pick)=>{if(!activityDefs()[domain])return false;state.activity.open=true;state.activity.domain=domain;state.activity.scope='focus';
      if(pick){const sc=activityScope(state.selectedThread),list=(domain==='subagents'?sc.subagents:domain==='processes'?sc.processes:null)||[];
        const hit=typeof pick==='string'?list.find(x=>x.id===pick):list.find(x=>(x.name||x.title)===pick.title);if(hit)state.activity.selected={domain,id:hit.id};}
      renderApp();return true;},
    openContext:()=>{state.context.details=true;renderOverlays();},
    openQuestionnaire:()=>{decisionExit=null;state.decision={type:'question'};renderApp();},
    openPlan:()=>{decisionExit=null;state.decision={type:'plan',mode:'review'};renderApp();},
    openPermission:()=>{decisionExit=null;state.decision={type:'permission'};renderApp();},
    startWorking:()=>startWorking(true),pauseWorking,stepWorking,completeWorking,resetWorking,
    /* Test hooks (Chat WOW): advance every running record by one tick now, and
       choose how new assistant replies arrive ('stream' default, 'instant' for
       harnesses that send twice in quick succession). */
    tickOnce:()=>workTick(),
    setVoice:(v)=>{ state.motionVoice=['basic','friendly','glass','retro'].includes(v)?v:'auto'; renderApp(); },
    setReplyMode:(mode)=>{ state.replyMode=mode==='instant'?'instant':'stream'; },
    setWorkStep:(i)=>{state.work.started=true;state.work.running=false;endGateOnPause(state.work);scrubTo(state.work,Number(i));if(!runningRecs().length)stopWorkTimer();renderApp();},
    trigger:runDemoTrigger,
    listTriggers:allDemoTriggers,
    /* Lab-only (film tool): replay one existing item of a transcript family as
       a live arrival in the current thread, so its family entrance can be
       filmed. arriveSource names a thread that has such an item. */
    /* Some owners key their card by a record, so a clone renders as the same
       card; arrivePrepare tries each candidate and keeps the first whose clone
       renders as a new item (then removes that trial clone). */
    arrivePrepare:(fam)=>{
      const count=()=>document.querySelectorAll('.transcript-inner > *').length;
      for(const th of state.threads){
        const cands=th.messages.filter(m=>messageVisible(m)&&familyOf(m)===fam);
        if(!cands.length) continue;
        switchThread(th.id);
        for(const src of cands){
          const n0=count(), m=clone(src); m.id=uid('arrive'); th.messages.push(m); renderApp();
          const ok=count()>n0; th.messages.pop(); renderApp();
          if(ok){ demoArrival={fam,thread:th.id,src:src.id}; return th.id; }
        }
      }
      demoArrival=null; return null;
    },
    arrive:(fam)=>{ const t=activeThread(); const a=demoArrival&&demoArrival.fam===fam&&demoArrival.thread===t.id?demoArrival:null;
      const src=t&&t.messages.find(m=>a?m.id===a.src:(messageVisible(m)&&familyOf(m)===fam)); if(!src) return null;
      const m=clone(src); m.id=uid('arrive'); t.messages.push(m); renderApp(); stickToBottom(); return m.id; },
    openArtifact:openEditor,
    snapshot:()=>({theme:state.theme,recipe:state.recipe,variants:[...state.variants],thread:state.selectedThread,work:{...state.work},works:clone(state.works),decision:state.decision?.type||null,activity:clone(state.activity)})
  };


  /* ---- Hosted in PMConcept7 (window.PM56_HOST, pm7-port/js/00-host.js). The lab's editor pane is the page's Home
     panels: openEditor(id) opens or reveals one Home tab whose body the chat draws (renderEditorBodyFor), closeEditor
     closes it, and the panels' 'activate' and 'close' events keep state.editorTabs / activeEditor / editorRevealed
     true to what is on screen, so the run cards ("Deciding in the panel beside the chat") and every module that reads
     them see the panels. A demo seed that writes state.editorTabs directly is followed after its render. ---- */
  let hostedTabs=new Set();       /* chat ids open as Home tabs */
  let hostedSyncing=false;
  /* the ids the chat opened, so a reload gives back the chat's body to its own restored tabs and never to the
     panels' (a file the panels opened stays the panels' editor) */
  const HOSTED_TABS_KEY='pm56-hosted-tabs';
  function hostedSaveTabs(){ safeStorage.set(HOSTED_TABS_KEY, JSON.stringify([...hostedTabs])); }
  function hostedSavedTabs(){ try { const v=JSON.parse(safeStorage.get(HOSTED_TABS_KEY)||'[]'); return Array.isArray(v)?v.map(String):[]; } catch(e){ return []; } }
  function hostedOpen(id,o){
    o=o||{};
    let ev=o.event||(typeof window.event!=='undefined'?window.event:null);
    if(!(ev&&ev.type&&/click|key|pointer|mouse/.test(ev.type))) ev=null;
    const by=o.by||'user';
    const background=o.background!=null?!!o.background:(/^agent:/.test(by)||!!(ev&&(ev.ctrlKey||ev.metaKey)));
    if(!state.editorTabs.includes(id)) state.editorTabs.push(id);
    hostedTabs.add(id); hostedSaveTabs();
    hostedSyncing=true;
    let res=null;
    try { res=HOST.openTab(id,{label:editorTabLabel(id),by,background,event:ev,mode:o.mode,line:o.line,where:o.where}); }
    finally { hostedSyncing=false; }
    /* Home folds some ids into one tab (collab-run:X opens crew-work:X): the chat tracks the id Home gave, before it
       reconciles, so that tab counts as the chat's */
    const tabId=typeof res==='string'?res:(res&&typeof res.tabId==='string'?res.tabId:null);
    if(tabId&&tabId!==id){
      hostedTabs.delete(id); hostedTabs.add(tabId); hostedSaveTabs();
      state.editorTabs=state.editorTabs.map(x=>x===id?tabId:x).filter((x,i,all)=>all.indexOf(x)===i);
      if(state.activeEditor===id) state.activeEditor=tabId;
    }
    hostedReconcile();
    renderApp();
  }
  function hostedForget(id){
    hostedTabs.delete(id); hostedSaveTabs();
    const i=state.editorTabs.indexOf(id);
    if(i>=0) state.editorTabs.splice(i,1);
    hostedReconcile();
  }
  /* state.activeEditor and state.editorRevealed follow what the panels show: the focused panel's active tab when it is
     a chat tab, else the chat tab that was active and is still the active tab of some panel, else the first such; a
     chat tab that is open but behind another tab is not revealed (pmx run cards key "Deciding in the panel beside the
     chat" on it), nor one whose panel is collapsed, behind a maximized panel or the narrow switcher, nor any while
     another page is in front of Home (PM56_HOST.tabShown). Returns whether anything changed. */
  function hostedReconcile(){
    const H=window.PM_HOME; if(!H||!H.active) return false;
    let a=null, visible=[];
    try { a=H.active(); } catch(e){}
    try { visible=(H.panels?H.panels():[]).map(p=>p.active).filter(t=>t&&hostedTabs.has(t)&&HOST.tabShown(t)); } catch(e){}
    const act=a&&visible.includes(a.tabId)?a.tabId:(visible.includes(state.activeEditor)?state.activeEditor:(visible[0]||null));
    const rev=visible.length>0;
    const changed=state.activeEditor!==act||state.editorRevealed!==rev;
    state.activeEditor=act; state.editorRevealed=rev;
    return changed;
  }
  function hostedClose(id){
    hostedSyncing=true;
    let closed=false;
    try { closed=HOST.closeTab(id); } finally { hostedSyncing=false; }
    if(!closed||!HOST.isOpen(id)){ hostedForget(id); renderApp(); }
  }
  /* after each render: tabs a seed dropped from state.editorTabs close, ids a seed added open in the background,
     and the open chat tab bodies repaint */
  function hostedSyncTabs(){
    if(hostedSyncing) return;
    hostedSyncing=true;
    try {
      let changed=false;
      for(const id of [...hostedTabs]){ if(!state.editorTabs.includes(id)){ hostedTabs.delete(id); changed=true; if(HOST.isOpen(id)) HOST.closeTab(id); } }
      for(const id of state.editorTabs){ if(!hostedTabs.has(id)){ hostedTabs.add(id); changed=true; if(!HOST.isOpen(id)) HOST.openTab(id,{label:editorTabLabel(id),background:id!==state.activeEditor,by:'user'}); } }
      if(changed) hostedSaveTabs();
    } catch(err){ console.error('[pm56] tab sync failed',err); }
    finally { hostedSyncing=false; }
    HOST.repaintTabs();
  }
  function hostedPaintBody(el,id){
    if(!el) return;
    pmPatch(el,renderEditorBodyFor(id));
    runAfterRender('editor',{editorId:id,el});
  }
  /* the port's own ids (context:<thread>, attachment:<thread>|<message>|<attachment>, pm7-port/js/64 and 65) only
     the chat opens */
  const HOSTED_OWN=/^(context|attachment):/;
  function chatOwnsId(id){
    if(!id) return false;
    if(hostedTabs.has(id)||state.editorTabs.includes(id)) return true;
    if(HOSTED_OWN.test(id)) return true;
    if(window.PM56_PLANS?.editorPlanId(id)) return true;
    if(D.artifacts.some(a=>a.id===id)||D.subagents.some(a=>`thread-${a.id}`===id)) return true;
    if(/^(file|search|link|mcp|app|work-record|teach|memory|revert|debug|lens-source|lens-effective|wonderer|wonder-source|deep-discovery|collab-run|crew-work|review|room|brainstorm|review-evidence|brainstorm-evidence|artifact-revision):/.test(id)) return extReplace('editorTabLabel',{editorId:id},'')!==''||editorTabLabel(id)!=='Untitled'||/^(file|search|link|mcp|app):/.test(id);
    return false;
  }
  function hostedModalOpen(){ return !!(state.menu||state.dialog||state.context.details||document.querySelector('#pmOverlayRoot .pmx-sheet')); }
  function hostedDismissOutside(e){
    if(state.menu&&!(e.target&&e.target.closest&&e.target.closest('.overlay-menu,.lens-dock'))) closeMenu();
  }
  if(HOSTED){
    /* PMConcept7's hover controller owns text tags; the activity previews stay the chat's own popovers */
    EXT.slot('afterRender',()=>{ document.querySelectorAll('#pmRoot [data-hover-domain]:not([data-pm-hover-visual-suppressed])').forEach(el=>el.setAttribute('data-pm-hover-visual-suppressed','true')); });
    HOST.bind({
      paintBody:hostedPaintBody, label:editorTabLabel, isArtifact:id=>D.artifacts.some(a=>a.id===id),
      modalOpen:hostedModalOpen, dismissOutside:hostedDismissOutside, state:()=>state, render:()=>renderApp()
    });
    HOST.onTheme(()=>{ state.theme=HOST.theme(); renderApp(); });
    const wire=()=>{
      const H=window.PM_HOME;
      if(!H||!H.on) return;
      /* tabs restored from the saved layout: the chat draws the ones it knows */
      const mine=new Set(hostedSavedTabs());
      /* the surfaces lane routes some ids to the panels' own kinds (file: to the editor, link: to the browser): those
         tabs are the chat's to track but not to draw */
      const chatBody=id=>{ const S=window.PM56_SURFACES; try { const r=S&&S.route&&S.route(id); return !(r&&r.body&&r.body!=='chat'); } catch(e){ return true; } };
      try { (H.tabs?H.tabs():[]).forEach(t=>{ if((mine.has(t.tabId)||HOSTED_OWN.test(t.tabId))&&chatOwnsId(t.tabId)){ hostedTabs.add(t.tabId); if(!state.editorTabs.includes(t.tabId)) state.editorTabs.push(t.tabId); if(chatBody(t.tabId)) HOST.adopt(t.tabId); } }); } catch(err){ console.error('[pm56] restoring chat tabs failed',err); }
      hostedReconcile();
      H.on('close',e=>{ if(hostedSyncing||!e) return; if(hostedTabs.has(e.tabId)){ hostedForget(e.tabId); renderApp(); } else if(hostedReconcile()) renderApp(); });
      /* any activation counts: a file or terminal taking a panel's front hides the chat tab behind it; so do the
         panels' repaints (a collapse, a maximize or the narrow switcher lands there) and the page in front */
      const follow=()=>{ if(hostedSyncing) return; if(hostedReconcile()) renderApp(); };
      ['activate','open','focus','layout','paint','narrow','maximize'].forEach(ev=>H.on(ev,follow));
      HOST.onPage(follow);
      /* the chat column's surface (CONTRACT 6.1): History, compose, reveal and the pinned History's width */
      claimSurface();
      renderApp();
    };
    if(window.PM_HOME&&PM_HOME.ready) PM_HOME.ready(()=>setTimeout(wire,0)); else setTimeout(wire,0);
  }
  let hostedSurface=null;
  function claimSurface(){
    const SC=window.PMW&&PMW.chatCol;
    if(!SC||(hostedSurface&&SC.surface===hostedSurface)) return;
    hostedSurface={
      drawsHistory:()=>HOST.drawsHistory(),
      shown:()=>HOST.shown(),
      compose:text=>hostedCompose(text),
      reveal:o=>hostedReveal(o),
      historyWidth:mw=>HOST.historyWidth?HOST.historyWidth(mw):null,
      /* what an open Activity Detail adds to the column (PM56_HOST.reserveActivity) */
      activityWidth:()=>HOST.activityWidth?HOST.activityWidth():0
    };
    SC.surface=hostedSurface;
    /* the column measures again with this surface: a History pinned at boot widens it now */
    try { if(PMW.narrow&&PMW.narrow.schedule) PMW.narrow.schedule(); } catch(err){}
  }
  /* the chat's own header menu (CONTRACT 6.1): History beside the messages, D4's keep-open row, Pop out / Dock back */
  function renderColumnMenu(){
    const SC=window.PMW&&PMW.chatCol;
    const row=(action,label,sub,on,glyph,attrs)=>`<button class="menu-item ${on?'active':''}" data-action="${action}"${attrs||''} role="menuitemcheckbox" aria-checked="${on?'true':'false'}"><span class="menu-icon">${icon(glyph,13)}</span><span class="menu-copy"><strong class="menu-ttl">${esc(label)}</strong>${sub?`<span class="menu-sub">${esc(sub)}</span>`:''}</span>${on?icon('check',11):''}</button>`;
    let out=`<div class="menu-head"><strong>Chat</strong></div>`;
    out+=row('pm56-history-pin','Keep History open','Beside the messages instead of a flyout',HOST.historyPinned(),'history',' data-ui-action-id="ui.chat_column.pin_history"');
    if(SC&&SC.keepOpenRow){ const k=SC.keepOpenRow(); out+=row('pm56-keep-open',k.label,k.sub,!!k.checked,'pin',' data-ui-action-id="'+esc(k.action||'ui.chat_column.keep_open')+'"'); }
    if(SC&&SC.isFloating){ const fl=SC.isFloating(); out+=`<button class="menu-item" data-action="pm56-pop"><span class="menu-icon">${icon(fl?'collapse':'expand',13)}</span><span class="menu-copy"><strong class="menu-ttl">${fl?'Dock back':'Pop out window'}</strong><span class="menu-sub">${fl?'Back to the right side':'The only way to move the chat'}</span></span></button>`; }
    return out;
  }
  function hostedColumnAction(a,btn,e){
    const SC=window.PMW&&PMW.chatCol;
    if(a==='pm56-column-menu'){ e.stopPropagation(); toggleMenu('pm56-column','pm56-column'); return true; }
    if(a==='pm56-history-pin'){ closeMenu(); HOST.setHistoryPinned(!HOST.historyPinned()); return true; }
    if(a==='pm56-keep-open'){ closeMenu(); try{ SC&&SC.keepOpenRow&&SC.keepOpenRow().run(); }catch(err){ console.error(err); } return true; }
    if(a==='pm56-pop'){ closeMenu(); try{ if(SC.isFloating()) SC.dockBack(); else SC.popOut(); }catch(err){ console.error(err); } return true; }
    return false;
  }
  /* Work projection changes the work islands, not the conversation or shell.
     A layout change still belongs to renderApp (including the host ladder). */
  function renderWorkSurfaces(){
    const wasOpen=state.activity.open;
    syncActivityDomain();
    const stage=document.querySelector('#pmRoot .chat-stage');
    if(!HOSTED||!stage||state.activity.open!==wasOpen||activityDocked()!==activityDockLayout||state.editorRevealed||state.dialog){ renderApp(); return false; }
    const patch=(sel,html,parent)=>{
      const live=document.querySelector('#pmRoot '+sel);
      const tpl=document.createElement('template'); tpl.innerHTML=html;
      const src=tpl.content.firstElementChild;
      if(live&&src) pmPatchNode(live,src);
      else if(live) live.remove();
      else if(src&&parent) parent.appendChild(src);
      return live||src;
    };
    patch('.chat-header',renderChatHeader(activeThread()));
    patch('.chat-float',renderChatFloat(),stage);
    // composerBelow includes the work dock provider (needs/live/scheduled).
    // Refresh it in this same commit so dockCheck never repairs stale rows
    // by requesting a later full conversation render.
    patch('.composer',renderComposer());
    if(state.activity.open){
      const panel=document.querySelector('#pmRoot .activity-panel');
      if(!panel){renderApp();return false;}
      const scroll=panel.querySelector('[data-scroll-key="activity"]');
      const before=scroll?scroll.scrollTop:null;
      patch('.activity-panel',renderActivityPanel(activityDockLayout?'dock':'cover'));
      if(before!=null) restoreScroll({activity:before},{post:{activity:scroll.scrollTop}});
    }
    // This transcript card reads the work projection; ordinary messages do not.
    for(const live of document.querySelectorAll('#pmRoot [data-msg-type="live-agents"]')){
      const tpl=document.createElement('template');tpl.innerHTML=renderLiveAgentsCard();
      const src=tpl.content.firstElementChild;
      for(const a of live.attributes) if(a.name!=='class') src.setAttribute(a.name,a.value);
      patchScope(live,src.outerHTML);
    }
    syncHoverCard(); fitActivityTabs();
    runAfterRender('scope',{scope:stage,flips:[]});
    return true;
  }

  /* The work projection (W6, DR-078): a change repaints the chat (the bar's Processes icon, its hover card, Activity
     Detail). The core's 1 s tick only moves times and output tails, so unless this thread's counts changed it patches
     those in place instead of rendering the chat each second; the core rests while hidden or dragging. */
  if(HOSTED&&window.PM_WORK&&typeof window.PM_WORK.on==='function'){
    let workQueued=false, workSig='';
    /* while the Processes view or card shows, a progress step is a change too: its rows draw progress (A6) */
    const showingProcs=()=>(state.activity.open&&state.activity.domain==='processes')||!!(state.hover&&state.hover.type==='activity'&&state.hover.domain==='processes');
    const progSig=()=>{ const W=window.PM_WORK; return W.items({thread:state.selectedThread,kind:['process','scheduled']}).map(p=>p.progress&&W.isLive(p)?p.id+':'+p.progress.done:'').join(','); };
    /* the thread's child agents by state: its Subagents domain is a filter of the projection (F3-2), so a state that
       leaves the counts alone (working to retrying) still repaints it */
    const agentSig=()=>window.PM_WORK.items({thread:state.selectedThread,kind:'agent'}).map(a=>a.id+':'+a.state).join(',');
    const sig=()=>{ const t=window.PM_WORK.thread?window.PM_WORK.thread(state.selectedThread):null; return t?JSON.stringify(t.counts)+'|'+(t.processes?1:0)+'|'+t.key+'|'+agentSig()+(showingProcs()?'|'+progSig():''):''; };
    window.PM_WORK.on('change',why=>{
      const now=sig();
      if(why==='tick'&&now===workSig){ patchWorkTicks(); return; }
      workSig=now;
      if(workQueued) return;
      workQueued=true;
      requestAnimationFrame(()=>{ workQueued=false; renderWorkSurfaces(); });
    });
  }
  /* time, progress and output tails in place: the platform panel's one patcher, over the chat and its overlays */
  function patchWorkTicks(){
    const UI=window.PM7_WORK_UI;
    if(!UI||!UI.patchTicks) return;
    UI.patchTicks(document.getElementById('pmRoot'));
    UI.patchTicks(document.getElementById('pmOverlayRoot'));
  }
  /* the column resizes without a window resize (its divider, the narrow ladder, a pop out): the same re-render rules */
  if(HOSTED&&typeof ResizeObserver==='function'&&HOST.frame()){
    let lastNarrow=isNarrow(), frameTrailT=null;
    new ResizeObserver(()=>{
      // ResizeObserver runs after layout, before paint. Resolve dock/cover here;
      // another rAF would let the narrowed, still-docked panel paint first.
      const n=isNarrow(), p=activityDocked();
      /* a narrow flip changes what renderApp draws only while History is pinned (its historyPinned is pinned and not
         narrow), the rule the window's resize handler already keeps; with History closed or floating the re-render wrote
         the same chat, in the first frame after a window shrink (FO-92), so that flip is only noted */
      if(n!==lastNarrow&&state.historyMode!=='pinned') lastNarrow=n;
      /* renderApp keeps activityDockLayout, so a column it already widened for Activity Detail is not drawn twice */
      if(n!==lastNarrow||p!==activityDockLayout){ const moved=n===lastNarrow&&moveActivityPanel(p); lastNarrow=n; if(moved) syncJumpBottom(); else renderApp(); }
      else if(document.body && document.body.classList.contains('pm-resizing')){
        // Mid-drag the frame resizes every frame; fitActivityTabs toggles a class and reads rects each
        // time (forced layouts). Tab fit and the jump pill may lag one cadence; a trailing pass lands
        // on release. Narrow/pin flips above still re-render immediately.
        if(!frameTrailT) frameTrailT=setTimeout(function tick(){ frameTrailT=null;
          if(document.body && document.body.classList.contains('pm-resizing')){ frameTrailT=setTimeout(tick,100); return; }
          syncJumpBottom(); fitActivityTabs();
        },100);
      }
      else { syncJumpBottom(); fitActivityTabs(); }
      if(state.menu||state.hover) renderOverlays();
    }).observe(HOST.frame());
  }
  function hostedCompose(text){
    text=String(text==null?'':text);
    const tt=text.trim();
    const cur=state.composer||'';
    if(tt) state.composer=!cur.trim()?text:(cur.replace(/\s+$/,'').slice(-tt.length)===tt?cur:cur.replace(/\s+$/,'')+'\n'+text);
    state.drafts[state.selectedThread]=state.composer;
    renderApp();
    requestAnimationFrame(()=>{ const el=document.querySelector('#pmRoot [data-input="composer"]'); if(el){ try{ el.focus({preventScroll:true}); el.setSelectionRange(el.value.length,el.value.length); }catch(e){} } });
    syncSendStop();
    return {ok:true,surface:'chat56'};
  }
  function hostedReveal(o){
    o=o||{};
    let thread=null;
    if(o.thread!=null){ const k=String(o.thread).toLowerCase(); const t=state.threads.find(x=>x.id===o.thread||String(x.title||'').toLowerCase()===k); if(t){ thread=t.id; if(state.selectedThread!==t.id) switchThread(t.id); } }
    let found=false;
    if(o.messageId){
      /* a message held behind a playing demo run (armWorkGate) is asked for by name: show the whole thread */
      if(state.workGate&&state.workGate.ids.includes(String(o.messageId))){ state.workGate=null; renderApp(); }
      const el=document.querySelector(`#pmRoot [data-message-id="${CSS.escape(String(o.messageId))}"]`);
      if(el){ found=true; el.scrollIntoView({block:'center',behavior:'smooth'}); el.classList.add('pm56-revealed'); setTimeout(()=>el.classList.remove('pm56-revealed'),1600); }
      else toast('That message is not in this demo');
    }
    return {ok:true,found,thread:thread||state.selectedThread};
  }

  // Initial full render and a real, one-shot working sequence so the first open is not static.
  /* the run below starts 250ms from now; holding its later turns from the first frame keeps them from showing and
     then vanishing when it starts */
  if(state.demoAutoStart&&!state.work.started&&state.selectedThread==='query') armWorkGate();
  if(HOSTED)window.PM56_PROJECT_CHAT?.attach();
  renderApp(false);
  scrollTranscriptToEnd(true);
  finishEntrances();
  setTimeout(()=>{if(state.demoAutoStart&&!state.work.started&&state.selectedThread==='query')startWorking(true);},250);
  if(HOSTED){
    /* the chat's handle for the port's own scripts (pm7-port/js/50-99) and PMConcept7's Demo Studio and tests */
    const families=()=>{
      const names=['Assistant body & composer','Thread history','Working Animation','Chat Activity Bar','Activity Detail','Transcript','Question & decision'];
      const opts=[
        ['PM7 Refined','Floating Focus','Split Command','Console Dense','Reading First','Operations Dock','Ribbon Composer','Layered Studio'],
        ['PM7 Pinned','Status Rail','Worktree Branches','Dense Operations','Grouped Recency','Preview Rows','Minimal Reading','Command History'],
        D.workingTakes.slice(),
        ['Extended PM7','Segmented Pill','Icon Dock','Domain Grid','Capsule Stack','Technical Strip','Pulse Rail','Minimal Command'],
        ['Accordion Inspector','Status Board','Goal Tree','Split Master/Detail','Agent Board','File Ledger','Live Work Feed','Overview Dashboard'],
        D.transcriptTakes.slice(),
        ['Stable Card','Morphing Composer','Anchored Sheet','Side Inspector','Step Sequence','Technical Decision','Queue Stack','Evidence Split','Ask Card']
      ];
      return names.map((name,i)=>({name,family:i,options:opts[i].slice(),current:state.variants[i],set:'PM56_DEMO.setVariant('+i+', optionIndex)'}));
    };
    const APP={
      ctx:(extra)=>EXT.ctx(extra),
      act:(name,data,opts)=>{
        const btn=document.createElement('button'); btn.dataset.action=name;
        Object.entries(data||{}).forEach(([k,v])=>{ btn.dataset[k]=String(v); });
        (HOST.overlay()||document.body).appendChild(btn); btn.hidden=true;
        try { btn.click(); } finally { btn.remove(); }
        return true;
      },
      render:()=>renderApp(), renderOverlays:()=>renderOverlays(), savePrefs:()=>savePrefs(),
      openEditor:(id,o)=>openEditor(id,o), closeEditor:(id)=>closeEditor(id),
      editorTabLabel:(id)=>editorTabLabel(id), renderEditorBodyFor:(id)=>renderEditorBodyFor(id),
      demoAction:(action,data)=>runDemoAction(action,data),
      demoTriggerGroups:()=>demoTriggerGroups(), demoFamilies:families,
      activeThread:()=>activeThread(), switchThread:(id)=>switchThread(id), compose:hostedCompose, reveal:hostedReveal,
      closeMenu:()=>closeMenu(), openMenu:(t,a,x)=>openMenu(t,a,x), toast:(t,d)=>toast(t,d),
      tabs:()=>[...hostedTabs], ownsId:chatOwnsId
    };
    Object.defineProperty(APP,'state',{get:()=>state,enumerable:true});
    window.PM56_APP=APP;
    window.PM56_PORT=Object.assign(window.PM56_PORT||{},{
      ready:true,
      open:(id,o)=>{ o=o||{}; const agent=/^agent:/.test(o.by||''); openEditor(id,{by:o.by||'user',background:o.background!=null?!!o.background:agent}); return id; },
      close:(id)=>closeEditor(id)
    });
    HOST.endLoad();
    try { window.dispatchEvent(new CustomEvent('pm56:ready',{detail:{app:APP}})); } catch(e) {}
  }
})();


/* === PM56 FINAL RUNTIME DIAGNOSTICS === */
(() => {
  const runtime = {
    errors: [],
    rejections: [],
    startedAt: Date.now(),
    get ready() { return Boolean(window.__PM56_BOOT_OK || document.body?.dataset?.pm56Ready === 'true'); },
    snapshot() {
      const q = (s) => document.querySelector(s);
      const qa = (s) => [...document.querySelectorAll(s)];
      return {
        ready: this.ready,
        title: document.title,
        bodyText: (document.body?.innerText || '').length,
        threads: qa('.thread-row, .thread-item').length,
        messages: qa('.message, [data-message-id]').length,
        /* These three used to name .activity-domain / .activity-chip /
           .popup-menu / .menu-panel -- class names no renderer has ever
           emitted -- so all three were structurally incapable of being
           non-zero, and any harness reading them saw three permanent zeros as
           measurements. They now point at what renderActivityBar,
           renderMenu and the artifact renderers actually produce. */
        // The live strip only: the hidden fit sizer holds two more copies of every item.
        activityDomains: qa('.activity-wrap > .activity-bar > .activity-item[data-hover-domain]').length,
        artifacts: qa('[data-artifact-id]').length,
        menus: qa('.overlay-menu').length,
        decisionVisible: Boolean(q('.decision-host:not([hidden])')?.textContent?.trim()),
        errors: [...this.errors],
        rejections: [...this.rejections]
      };
    }
  };
  window.PM56_RUNTIME = runtime;
  window.addEventListener('error', (event) => {
    runtime.errors.push({ message: String(event.message || event.error || 'error'), source: event.filename || '', line: event.lineno || 0 });
  });
  window.addEventListener('unhandledrejection', (event) => {
    runtime.rejections.push(String(event.reason?.stack || event.reason || 'unhandled rejection'));
  });
  const markReady = () => {
    const populated = document.body && document.body.innerText.length > 500;
    if (populated) {
      document.body.dataset.pm56Ready = 'true';
      window.__PM56_BOOT_OK = true;
    }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => setTimeout(markReady, 0), { once: true });
  else setTimeout(markReady, 0);
  setTimeout(markReady, 250);
  setTimeout(markReady, 1000);
})();
