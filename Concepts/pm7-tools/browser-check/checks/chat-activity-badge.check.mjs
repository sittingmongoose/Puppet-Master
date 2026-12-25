// FO-120. Real Orbit renderer and existing work fixtures, on Home and the chat's own page, normal and opaque.
// Tool stopping bar: a reproduced real false pass or product bug stops; other tool issues go to TOOL-ISSUES.md.
// --set chat=<5.6 Pro build> --set phase=structure|motion|compare|selftest (default structure)
// motion: record on Windows/Nas1 at 60 fps; all work glyphs, status rhythms and density tiers. No Mac motion claims.
// compare: --set base=<pre-fix PM7 build>, short before/after working/complete/waiting film for Jared.
import { LOOKS } from '../browser-check.config.mjs';
import { pathToFileURL } from 'node:url';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { encodePng } from '../../../onboarding/opus-5.5/tools/pm7_parity_png.mjs';

const CARD = '.working-card[data-card="primary"]';
const STAGE = CARD + ' .orbit-stage';
const SYMBOL = STAGE + ' .orbit-node-symbol';
const STATES = ['working','complete','waiting','failed','failed-running','paused','cancelled'];
const statusFor = s => s==='complete'?'complete':s==='waiting'?'waiting':null;
const AWAKE = 'pm-still=off';
const NUMBER_BITS = 20, NUMBER_CELL = 12;
const CONTROL_TONES = [100, 130], CONTROL_SIZE = 8, CONTROL_EDGE = 2;
let framesNumbered = 0;
const list = (s, fallback) => s ? String(s).split(',') : fallback;
const url = p => (/^[a-z][a-z0-9+.-]*:/i.test(p) ? p : pathToFileURL(p).href) + '?o55=off&' + AWAKE + '&fo120=' + Date.now();

async function open(t, page, surface, override) {
  await t.viewport(1920, 1080);
  let f;
  if (page === 'home' && !override) f = await t.app.open({ sandbox: surface === 'sandbox', query: AWAKE });
  else {
    const u = url(override || String(t.args.chat));
    if (surface === 'sandbox') await t.openInSandbox(u); else await t.goto(u);
    f = t.root === t.page ? t.page.mainFrame() : t.root;
  }
  await f.waitForFunction(() => window.__PM56_BOOT_OK && window.PM56_EXT?.ctx && window.PM56_DEMO);
  const holdsAfter = await f.evaluate(() => String(window.PM_STILL?.after));
  await t.check('the page never holds its own loops', ['undefined', 'Infinity'].includes(holdsAfter), `it holds them after ${holdsAfter} ms without input`);
  await f.evaluate(() => {
    PM56_DEMO.selectThread('query'); PM56_DEMO.pauseWorking(); PM56_DEMO.setVariant(2, 1);
    if (window.PMW?.chatCol) { PMW.chatCol.show(); PMW.chatCol.setWidth(760); }
    window.__fo120 = { savedSteps: PM56_EXT.ctx().D.workSteps.map(s => ({ ...s })) };
  });
  return f;
}

async function look(t, f, name) {
  if (await f.evaluate(() => !!window.PM_THEME)) await t.app.look(name);
  else await f.evaluate(name => PM56_DEMO.setTheme(name), name);
  const result = await f.evaluate(() => ({ theme: document.body.dataset.theme || document.documentElement.dataset.theme,
    nier: document.documentElement.dataset.o55Nier === 'on' }));
  await t.check('look ' + name, result.nier === name.startsWith('nier-') && result.theme === (name.startsWith('nier-') ? name.replace('nier-', 'basic-') : name), JSON.stringify(result));
}

// Use the normal app render path. Hold its demo clock, leaving CSS/GPU animations running. liveB supplies the
// real failed migration and waiting-for-approval steps. Cancelled uses the renderer's admitted statusOf contract.
async function state(f, name, index = 6, dense = 0) {
  return f.evaluate(([name, index, dense]) => {
    const c = PM56_EXT.ctx(), base = window.__fo120.savedSteps;
    // Dedicated cloned real inputs avoid mutating the shared data's other consumers or cached timelines.
    let steps = base.map((s, i) => ({ ...s, uid: 'fo120:' + i, startAt: i * 2, dur: 2, rows: [] }));
    if (dense) {
      while (steps.length < dense) { const i = steps.length; steps.push({ ...steps[i % base.length], uid: 'fo120:' + i, startAt: i * 2 }); }
      index = dense - 1;
    }
    if (name === 'complete') index = steps.length - 1;
    if (name === 'complete') {
      // A real failed migration followed by successful later work: completed history keeps its work glyph still.
      const raw=c.D.workRuns.liveB.steps.find(s=>s.status==='failed');
      steps[6]={...steps[6],...base.find(s=>s.id===raw.ref),...raw,uid:'fo120:6',startAt:12,rows:raw.rows||[]};
    }
    let clock = index * 2 + .4;
    if (name === 'waiting' || name.startsWith('failed')) {
      steps=c.D.workRuns.liveB.steps.map((s,i)=>({...base.find(b=>b.id===s.ref),...s,uid:'liveB:'+i,rows:s.rows||[]}));
      index=steps.findIndex(s=>s.status===(name==='waiting'?'waiting':'failed'));
      const step=steps[index];clock=step.startAt+(name==='waiting'?step.statusAt:step.dur+.1);
    }
    if (name === 'cancelled') steps[index].status = 'cancelled', steps[index].statusAt = 0;
    const rec = { step: index, clock, running: name === 'working'||name==='failed-running', started: true, completed: name === 'complete',
      elapsed: 12, openPhase: index, expanded: false, ownerProjection: true, steps };
    c.state.work = rec;
    c.renderApp();
    const card = document.querySelector('.working-card[data-card="primary"]');
    card?.scrollIntoView({ block: 'center', inline: 'nearest' });
    const node = card?.querySelector('.orbit-node.live') || card?.querySelector('.orbit-node.focus');
    window.__fo120.nodeKey = node?.getAttribute('data-k');
    return { nodes: card?.querySelectorAll('.orbit-node').length || 0, key: window.__fo120.nodeKey,
      kind: steps[index].kind, icon: steps[index].icon,
      expectedGlyph:c.icon(steps[index].icon,22).match(/data-nx="([^"]+)"/)?.[1] };
  }, [name, index, dense]);
}

async function inspect(t, f, tag, expected) {
  const r = await f.evaluate(stageSel => {
    const s = document.querySelector(stageSel), core = s?.querySelector('.orbit-core'), face = core?.querySelector('.orbit-core-face');
    const nodes = [...(s?.querySelectorAll('.orbit-node') || [])];
    const chosen = nodes.find(n => n.getAttribute('data-k') === window.__fo120.nodeKey);
    const glyph = chosen?.querySelector('.orbit-node-symbol');
    const box = e => { const q = e.getBoundingClientRect(); return { x:q.x, y:q.y, width:q.width, height:q.height }; };
    const parts = [...(glyph?.querySelectorAll('.nx-p') || [])];
    return { core: !!core, inner: core?.querySelectorAll('.orbit-core-icon, .nx-st, svg.nx').length,
      pip: !!face?.querySelector('.pmx-pip-mk'), centered: face && Math.abs((box(face).x + box(face).width / 2) - (box(core).x + box(core).width / 2)) < 1,
      nodes: nodes.length, symbols: nodes.filter(n => n.querySelectorAll('.orbit-node-symbol svg').length === 1).length,
      chosen: !!glyph, status: glyph?.querySelector('.nx-st')?.className || '', glyph: (glyph?.querySelector('svg')||chosen?.querySelector(':scope > svg'))?.dataset.nx,
      parts: parts.map(p => ({ name:getComputedStyle(p).animationName, duration:getComputedStyle(p).animationDuration, play:getComputedStyle(p).animationPlayState })),
      history: nodes.filter(n=>n.classList.contains('done')&&n.classList.contains('failed')).map(n=>({
        glyph:n.querySelector('.orbit-node-symbol svg, :scope > svg')?.dataset.nx,
        loops:n.getAnimations({subtree:true}).filter(a=>a.playState==='running'&&a.effect.getComputedTiming().iterations===Infinity).map(a=>a.animationName),
      })),
      box: glyph && box(glyph), node: chosen && box(chosen), label: core && box(core.querySelector('strong')),
      animations: s ? s.getAnimations({subtree:true}).map(a => ({name:a.animationName, state:a.playState,
        target:a.effect.target?.classList?.value || '', type:a.constructor.name, property:a.transitionProperty, timing:a.effect.getComputedTiming()})) : [] };
  }, STAGE);
  await t.check(tag + ': Pip alone, centred; no inner glyph', r.core && r.pip && r.inner === 0 && r.centered, JSON.stringify(r));
  await t.check(tag + ': every outer node has one painted-symbol host', r.nodes > 0 && r.symbols === r.nodes && r.chosen, JSON.stringify(r));
  if (expected) await t.check(tag + ': outer status ' + expected, r.status.includes('nx-st-' + expected), r.status);
  if(expected==='complete')await t.check(tag+': completed fixture includes its failed history',r.history.length===1,JSON.stringify(r.history));
  if(r.history.length)await t.check(tag+': failed history retains its static work glyph',r.history.every(h=>h.glyph==='terminal'&&h.loops.length===0),JSON.stringify(r.history));
  return r;
}

async function settled(f) {
  // Render/host mirroring can queue another finite transition after the first batch finishes. Require three
  // quiet compositor frames, rather than assuming one snapshot contains every transition of this render.
  await f.evaluate(async sel=>{
    const deadline=performance.now()+10000;let quiet=0;
    while(performance.now()<deadline){
      await new Promise(resolve=>requestAnimationFrame(resolve));
      const stage=document.querySelector(sel);
      if(!stage)throw new Error('activity badge missing while waiting for its entry');
      const pending=stage.getAnimations({subtree:true}).filter(a=>a.playState!=='finished'&&a.effect&&Number.isFinite(a.effect.getComputedTiming().endTime));
      if(!pending.length){if(++quiet===3)return;}else quiet=0;
    }
    throw new Error('activity badge finite transitions did not settle within 10 seconds');
  },STAGE);
}

async function reducedEntry(t,f,tag) {
  const moving=await f.evaluate(sel=>[...document.querySelectorAll(sel+' .orbit-node-symbol')].flatMap(e=>e.getAnimations({subtree:true})
    .filter(a=>a.playState!=='finished'&&a.effect&&Number(a.effect.getComputedTiming().duration)>1)
    .map(a=>({name:a.animationName,duration:a.effect.getComputedTiming().duration,state:a.playState}))),STAGE);
  await t.check(tag+': reduced outer symbols have no motion at entry',moving.length===0,JSON.stringify(moving));
}

async function ink(t, f, tag) {
  const selector = STAGE + ' .orbit-node[data-k="' + await f.evaluate(() => window.__fo120.nodeKey) + '"] .orbit-node-symbol';
  const loc = f.locator(selector);
  if (!await loc.count()) return; // inspect has already failed the missing host on the baseline.
  // Compare actual ink with that same paused frame with only its svg hidden: tile/background cannot pass for ink.
  // FO-193 (row 1064): Playwright's scrollIntoViewIfNeeded waits for the target to hold still before it scrolls, so a badge
  // that keeps animating spent its whole bound and scrolled nothing — the case lib/checks.mjs's bounded reveal (925) was
  // written for, which only the shared click can reach. The same work, bounded at 3 s, done in the page: scroll behaviour
  // forced to auto so the move is a jump, then a nearest-edge scroll of every ancestor that clips the symbol. It never
  // waits for an animation, and a symbol that did not come wholly into view is logged; its ink read then has to say so.
  const reveal = async () => {
    const began = Date.now();
    const got = await f.evaluate((sel) => {
      const el = document.querySelector(sel);
      if (!el) return { gone: true };
      const style = document.createElement('style');
      style.textContent = '* { scroll-behavior: auto !important; }';
      document.head.append(style);
      try { el.scrollIntoView({ block: 'nearest', inline: 'nearest' }); } finally { style.remove(); }
      const b = el.getBoundingClientRect();
      const inView = b.width > 0 && b.height > 0 && b.left >= 0 && b.top >= 0 && b.right <= innerWidth && b.bottom <= innerHeight;
      return { inView, box: [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)], view: [innerWidth, innerHeight] };
    }, selector).catch(() => ({ gone: true }));
    if (got.gone) return;
    if (!got.inView) t.log(`${tag}: the badge symbol did not come wholly into view within ${Date.now() - began} ms (${got.box.join(',')} in ${got.view.join('x')}); its ink read may be clipped`);
  };
  await reveal();
  await settled(f);
  await f.evaluate(sel => {
    window.__fo120.paused=document.querySelector(sel).closest('.orbit-stage').getAnimations({subtree:true}).filter(a=>a.playState==='running');
    window.__fo120.paused.forEach(a=>a.pause());
  }, selector);
  const painted=()=>f.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  await painted();
  const box=await loc.boundingBox(),viewportWidth=await t.window.evaluate(()=>innerWidth);
  // Full native captures avoid a clipped compositor read during an opaque frame's just-settled layout.
  // Both crops use the same window rectangle; no extra scroll or layout measurement happens inside capture.
  const read=async()=>{
    const img=await t.pixels(),scale=img.width/viewportWidth,x=Math.floor(box.x*scale),y=Math.floor(box.y*scale);
    const width=Math.ceil((box.x+box.width)*scale)-x,height=Math.ceil((box.y+box.height)*scale)-y,data=new Uint8Array(width*height*4);
    for(let row=0;row<height;row++)data.set(img.data.subarray(((y+row)*img.width+x)*4,((y+row)*img.width+x+width)*4),row*width*4);
    return {width,height,data};
  };
  const on = await read();
  // A live app patch may replace an SVG or reconcile its inline style during a capture. A head stylesheet keeps
  // the mask on the same subject through that patch; opacity also hides descendants with explicit visibility.
  await f.evaluate(sel=>{const style=document.createElement('style');style.id='fo120-ink-mask';style.textContent=sel+' svg { opacity: 0 !important; }';document.head.append(style);},selector);
  await painted();
  const maskedBefore=await loc.locator('svg').evaluate(e=>getComputedStyle(e).opacity);
  const off = await read();
  const maskedAfter=await loc.locator('svg').evaluate(e=>getComputedStyle(e).opacity);
  const afterBox=await loc.boundingBox();
  await f.evaluate(()=>document.getElementById('fo120-ink-mask')?.remove());
  await painted();
  await f.evaluate(() => { window.__fo120.paused.forEach(a=>a.play()); });
  let changed=0;
  for(let i=0;i<on.data.length;i+=4) if(Math.max(...[0,1,2].map(k=>Math.abs(on.data[i+k]-off.data[i+k])))>24) changed++;
  if(changed<3){
    const stem=tag.replace(/[^a-z0-9-]+/gi,'-');
    for(const [name,img] of [['on',on],['off',off]])writeFileSync(join(t.run.dir,stem+'-'+name+'.png'),encodePng(img));
    t.log('paired ink failure pixels: '+stem+'-on.png and '+stem+'-off.png');
  }
  await t.check(tag + ': capture rectangle stayed fixed',!!afterBox&&['x','y','width','height'].every(k=>Math.abs(box[k]-afterBox[k])<.1),JSON.stringify({box,afterBox}));
  await t.check(tag + ': glyph mask held through the off capture',maskedBefore==='0'&&maskedAfter==='0',JSON.stringify({maskedBefore,maskedAfter}));
  await t.check(tag + ': outer symbol paints ink', on.width===off.width && on.height===off.height && changed>=3, JSON.stringify({changed,width:on.width,height:on.height}));
}

async function structure(t, page, surface) {
  const f=await open(t,page,surface);
  for(const name of list(t.args.looks,LOOKS)) {
    await look(t,f,name);
    for(const motion of ['full','media','attribute','body']) {
      await t.emulate({reducedMotion:motion==='media'?'reduce':'no-preference',forcedColors:'none'});
      await f.evaluate(m=>{document.documentElement.dataset.motion=m==='attribute'?'reduced':'full';document.body.classList.toggle('pm56-reduced',m==='body');},motion);
      for(const s of STATES) {
        const tag=`${page} ${surface} ${name} ${motion} ${s}`;
        const fixture=await state(f,s);if(motion!=='full')await reducedEntry(t,f,tag);await settled(f);
        const r=await inspect(t,f,tag,statusFor(s));
        if(!statusFor(s))await t.check(tag+': original work glyph stays on the outer node',r.glyph===fixture.expectedGlyph,JSON.stringify({expected:fixture.expectedGlyph,actual:r.glyph}));
        if(motion!=='full') await t.check(tag+': no running animation',r.animations.every(a=>a.state!=='running'),JSON.stringify(r.animations));
        await ink(t,f,tag);
      }
    }
    await t.emulate({reducedMotion:'reduce',forcedColors:'active'});
    await f.evaluate(()=>{document.documentElement.dataset.motion='full';document.body.classList.remove('pm56-reduced');});
    await t.check(name+': forced colours active',await f.evaluate(()=>matchMedia('(forced-colors: active)').matches));
    for(const s of STATES) {
      const tag=`${name} forced ${s}`,fixture=await state(f,s);await reducedEntry(t,f,tag);await settled(f);
      const r=await inspect(t,f,tag,statusFor(s));
      if(!statusFor(s))await t.check(tag+': original work glyph stays on the outer node',r.glyph===fixture.expectedGlyph,JSON.stringify({expected:fixture.expectedGlyph,actual:r.glyph}));
      await ink(t,f,tag);
    }
  }
  await t.emulate({reducedMotion:'no-preference',forcedColors:'none'});
}

async function numberTheFrames(f) {
  await f.evaluate(([bits,size,before,tones])=>{
    const strip=document.createElement('div'),cells=Array.from({length:2+2*bits},(_,i)=>{
      const cell=document.createElement('i');cell.style.cssText=`position:absolute;left:${i*size}px;top:0;width:${size}px;height:${size}px;background:#000`;strip.append(cell);return cell;
    });
    strip.id='fo120-frame-number';
    strip.style.cssText=`position:fixed;left:0;top:0;width:${cells.length*size}px;height:${size}px;z-index:2147483647;pointer-events:none;contain:strict;will-change:transform`;
    document.documentElement.append(strip);
    let last=before;
    window.__fo120.numberFrame=()=>{
      last++;
      const digits=Array.from({length:bits},(_,i)=>last>>i&1);
      [1,0,...digits,...digits.map(d=>1-d)].forEach((d,i)=>{cells[i].style.background=d?'#fff':'#000';});
      const square=document.getElementById('fo120-control'),tone=tones[last%2];if(square)square.style.background=`rgb(${tone},${tone},${tone})`;
      return last;
    };
  },[NUMBER_BITS,NUMBER_CELL,framesNumbered,CONTROL_TONES]);
  return f.locator('#fo120-frame-number').boundingBox();
}

async function numberOnScreen(t,strip) {
  const {width,data}=await t.pixels(),row=Math.floor(strip.y+strip.height/2);
  const digits=Array.from({length:2+2*NUMBER_BITS},(_,i)=>+(data[(row*width+Math.floor(strip.x+(i+.5)*NUMBER_CELL))*4]>128));
  return digits.slice(2,2+NUMBER_BITS).reduce((sum,digit,i)=>sum+digit*2**i,0);
}

async function putControlSquare(symbol) {
  await symbol.evaluate((e,size)=>{const q=document.createElement('i');q.id='fo120-control';q.style.cssText=`position:absolute;inset:0;margin:auto;width:${size}px;height:${size}px`;e.style.position='relative';e.append(q);},CONTROL_SIZE);
  const box=await symbol.locator('#fo120-control').boundingBox();
  return {x:box.x+CONTROL_EDGE,y:box.y+CONTROL_EDGE,width:box.width-2*CONTROL_EDGE,height:box.height-2*CONTROL_EDGE};
}

// Geometry supports the native film review; it is not a substitute for painted-frame motion evidence.
async function watchClearance(f, start) {
  return f.evaluate(([sel,start])=>{
    if(!start){const w=window.__fo120.clearance;if(w){w.active=false;w.loopStillRuns=[...document.querySelectorAll(sel+' .nx-p')].some(p=>{const s=getComputedStyle(p);return s.animationName!=='none'&&s.animationPlayState==='running';});}return w;}
    const wanted=document.querySelector(sel)?.querySelector('svg')?.dataset.nx;
    const w=window.__fo120.clearance={active:true,drawn:[],totalFrames:0,frames:0,missingFrames:0,changedGlyphFrames:0,minEdge:1e6,labelOverlap:0,bad:[]};
    const sample=now=>{
      if(!w.active){window.__fo120.numberFrame();return;}
      w.totalFrames++;w.drawn.push([window.__fo120.numberFrame(),Math.round(now*100)/100]);
      const e=document.querySelector(sel), n=e?.closest('.orbit-node'), label=document.querySelector('.working-card[data-card="primary"] .orbit-core strong');
      if(n&&label){
        const nr=n.getBoundingClientRect(),lr=label.getBoundingClientRect();w.frames++;
        if(e.querySelector('svg')?.dataset.nx!==wanted)w.changedGlyphFrames++;
        for(const tube of e.querySelectorAll('.nx-c')){
          const r=tube.getBoundingClientRect();if(!r.width&&!r.height)continue;
          const edge=Math.min(r.left-nr.left,nr.right-r.right,r.top-nr.top,nr.bottom-r.bottom);
          w.minEdge=Math.min(w.minEdge,edge);
          if(r.left<lr.right&&r.right>lr.left&&r.top<lr.bottom&&r.bottom>lr.top)w.labelOverlap++;
          if(edge<0&&w.bad.length<5)w.bad.push({edge,part:tube.getAttribute('class')});
        }
      }else w.missingFrames++;
      requestAnimationFrame(sample);
    };requestAnimationFrame(sample);return null;
  },[STAGE+' .orbit-node[data-k="'+await f.evaluate(()=>window.__fo120.nodeKey)+'"] .orbit-node-symbol',start]);
}

async function interval(t,f,scene,tag,s,{index=6,dense=0,reduced=false,alternating=false,during}={}) {
  if(s==='complete'){await state(f,'working',await f.evaluate(()=>window.__fo120.savedSteps.length-1));await settled(f);}
  await t.mark(tag+' begins');const fixture=await state(f,s,index,dense);
  if(reduced)await reducedEntry(t,f,tag);await settled(f);
  const r=await inspect(t,f,tag,statusFor(s));
  const loc=f.locator(STAGE+' .orbit-node[data-k="'+await f.evaluate(()=>window.__fo120.nodeKey)+'"] .orbit-node-symbol');
  const node=loc.locator('..');
  await f.waitForFunction(key=>{const n=document.querySelector('.working-card[data-card="primary"] .orbit-node[data-k="'+key+'"]');if(!n)return false;const r=n.getBoundingClientRect();return n.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));},await f.evaluate(()=>window.__fo120.nodeKey));
  await t.visible(node,tag+': outer tile is on screen and uncovered');
  const row={tag,look:scene.look,fixture,...r,numberBox:scene.numberBox,captureBox:await loc.boundingBox(),nativeExpectation:!reduced&&['working','waiting','failed-running'].includes(s)?'motion':'still'};
  if(alternating)Object.assign(row,{captureBox:await putControlSquare(loc),nativeExpectation:'alternating',tones:CONTROL_TONES});
  if(!statusFor(s))await t.check(tag+': original work glyph stays on the outer node',r.glyph===fixture.expectedGlyph,JSON.stringify({expected:fixture.expectedGlyph,actual:r.glyph}));
  if((s==='working'||s==='failed-running')&&!reduced)await t.check(tag+': full inner moving anatomy retained',r.parts.length>0&&r.parts.some(p=>p.name!=='none'),JSON.stringify(r.parts));
  if(row.nativeExpectation==='motion')await t.check(tag+': the symbol\'s own loop runs',r.parts.some(p=>p.name!=='none'&&p.play==='running'),JSON.stringify(r.parts));
  await watchClearance(f,true);
  await t.mark(tag+' steady');
  // The mandatory reader judges every native GPU-video frame after the run. Keep screenshot polling out of the
  // film: it would add capture load and sample only a fraction of the encoded frames.
  await f.waitForTimeout(row.nativeExpectation==='motion'?(s==='working'?2400:2800):1200);
  await during?.();
  const {drawn,...clearance}=await watchClearance(f,false);
  if(alternating)await loc.evaluate(e=>{e.style.position='';document.getElementById('fo120-control').remove();});
  Object.assign(row,{drawn,clearance});framesNumbered=(drawn.at(-1)?.[0]??framesNumbered)+1;
  await t.check(tag+': moving tubes stay inside the outer tile and clear of the label',clearance.frames>10&&clearance.missingFrames===0&&clearance.changedGlyphFrames===0&&clearance.minEdge>=0&&clearance.labelOverlap===0,JSON.stringify(clearance));
  if(row.nativeExpectation==='motion')await t.check(tag+': the loop still runs at the end',clearance.loopStillRuns,JSON.stringify(clearance));
  await t.mark(tag+' ends');scene.observations.push(row);
}

async function motion(t,page,surface) {
  const f=await open(t,page,surface);
  await t.emulate({reducedMotion:'no-preference',forcedColors:'none'});
  await f.evaluate(()=>{document.documentElement.dataset.motion='full';document.body.classList.remove('pm56-reduced');});
  const scene={numberBox:await numberTheFrames(f),observations:[]};
  await t.mark('clip start');
  for(const name of list(t.args.looks,LOOKS)) {
    await look(t,f,name);scene.look=name;
    await interval(t,f,scene,`${page} ${surface} ${name} control`,'paused',{alternating:true});
    const count=await f.evaluate(()=>window.__fo120.savedSteps.length);
    for(const i of list(t.args.kinds,Array.from({length:count},(_,i)=>i)).map(Number))await interval(t,f,scene,`${page} ${surface} ${name} working ${i}`,'working',{index:i});
    // Real scripted-only subjects (MCP, skills) also used to put their glyph beside Pip.
    const extras=await f.evaluate(()=>{const c=PM56_EXT.ctx(),known=new Set(window.__fo120.savedSteps.map(s=>s.icon));return [...new Map(Object.values(c.D.workRuns).flatMap(r=>r.steps).filter(s=>s.icon&&!known.has(s.icon)).map(s=>[s.icon,s])).values()];});
    for(const extra of extras){
      await f.evaluate(extra=>{const a=window.__fo120.savedSteps;window.__fo120.restore=a[6];a[6]={...a[6],...extra};},extra);
      await interval(t,f,scene,`${page} ${surface} ${name} working ${extra.icon}`,'working');
      await f.evaluate(()=>{window.__fo120.savedSteps[6]=window.__fo120.restore;});
    }
    for(const s of STATES.filter(s=>s!=='working'))await interval(t,f,scene,`${page} ${surface} ${name} ${s}`,s);
    for(const dense of [18,24])await interval(t,f,scene,`${page} ${surface} ${name} density ${dense}`,'working',{dense});
    await t.emulate({reducedMotion:'reduce'});
    for(const s of STATES)await interval(t,f,scene,`${page} ${surface} ${name} reduced ${s}`,s,{reduced:true});
    await t.emulate({reducedMotion:'no-preference'});
  }
  await t.mark('clip end');
  writeFileSync(join(t.run.dir,`fo120-motion-${page}-${surface}.json`),JSON.stringify(scene.observations,null,2));
}

async function selftest(t) {
  const f=await open(t,'home','normal'),scene={numberBox:await numberTheFrames(f),observations:[],look:'basic-dark'};
  await look(t,f,scene.look);
  await interval(t,f,scene,'a loop that runs','working');
  const shown=await numberOnScreen(t,scene.numberBox);
  await t.check('the screen shows the number that the page wrote down last',shown===framesNumbered,JSON.stringify({shown,framesNumbered}));
  const heard=new Map(),listening=Object.create(t,{check:{value:async(name,ok)=>{heard.set(name,ok);}}});
  await interval(listening,f,scene,'a loop that stops','working',{during:()=>f.evaluate(()=>{const style=document.createElement('style');style.textContent='.nx-p{animation-play-state:paused!important}';document.head.append(style);})});
  const red=[...heard].filter(([,ok])=>!ok).map(([name])=>name);
  await t.check('a loop that stops during its state is noticed, and nothing else is',red.join()==='a loop that stops: the loop still runs at the end',JSON.stringify(red));
}

async function compare(t) {
  for(const [caption,src] of [['Before',t.args.base],['After',t.args.page]]) {
    const f=await open(t,'home','normal',String(src));await look(t,f,'basic-dark');
    await t.emulate({reducedMotion:'no-preference'});
    await f.evaluate(()=>{document.documentElement.dataset.motion='full';document.body.classList.remove('pm56-reduced');});
    for(const s of ['working','complete','waiting']) {
      await t.mark(caption+' '+s);await state(f,s,s==='working'?12:6);
      await f.evaluate(label=>{let el=document.getElementById('fo120-film-caption');if(!el){el=document.createElement('div');el.id='fo120-film-caption';Object.assign(el.style,{position:'fixed',left:'20px',top:'72px',zIndex:'2147483646',padding:'8px 12px',background:'#111',color:'#fff',font:'700 16px system-ui',borderRadius:'6px',pointerEvents:'none'});document.body.append(el);}el.textContent=label;},caption+' · '+s);
      await f.waitForTimeout(3200);
      await t.crop(caption+'-'+s,f.locator(STAGE+' .orbit-dial'),caption+': '+s+' Pip, ring symbol, label clearance');
    }
  }
}

export const tests={};
for(const page of ['home','chat']) for(const surface of ['normal','sandbox']) {
  tests[`${page} ${surface}`]=async t=>{
    const alone={compare,selftest}[String(t.args.phase)];
    if(alone){if(page==='home'&&surface==='normal')await alone(t);return;}
    if(!t.app.surfaces().includes(surface)||page==='chat'&&!t.args.chat){t.log('surface/page not selected');return;}
    if(String(t.args.phase)==='motion')await motion(t,page,surface);else await structure(t,page,surface);
  };
}
