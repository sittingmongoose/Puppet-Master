import {installActivityInputProbe} from '../helpers/activity-paint.mjs';
import {beginActivityFrameClock} from '../helpers/activity-frame-clock.mjs';
import {mkdirSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {pageHref} from '../helpers/page-path.mjs';

// Stream F SW regressions. Uses actual controls and the public fixture APIs.
export const tests = {
 'SW01 first click in short window': async t => {
  await t.viewport(1024,504);
  await t.emulate({reducedMotion:'no-preference'});
  const url=pageHref(t.args.page,new URL('../../../PMConcept7.html',import.meta.url).href);
  const visitUrl=visit=>{
   const target=new URL(url);
   target.searchParams.set('o55','off');
   target.searchParams.set('first-paint-reload',visit);
   return target.href;
  };
  // 824 (FO156-158-K1): SW01's timing scene is the calibrated one, ten fresh Basic Dark reloads at 1024x480
  //   (README-HISTORY, "Activity first-paint regression"), whatever look the run inherited. The run's own look is read
  //   from the page's boot and kept only to hold the bootstrap and to put it back afterwards; the look the measured
  //   reloads are held to is Basic Dark, saved through the app's own Theme setting before the first measured reload.
  //   Taken from the inherited look instead, a run with Friendly Dark saved measured Friendly Dark and never the
  //   calibrated scene. A measured reload must show Basic Dark by O55.theme()'s family x mode AND by the root's raw
  //   data-theme slug: O55.theme() reads a missing slug as Basic Dark, so the pair alone let a slugless reload pass
  //   (PM7KIT-824-MISSING-PAINT-MARKER). NieR paints over Basic's slug (data-o55-nier is a separate attribute), so the
  //   reload also requires NieR off.
  const look=()=>f.evaluate(()=>{
   let saved={family:'',mode:''};
   try{saved={family:localStorage.getItem('pm.themeFamily')||'',mode:localStorage.getItem('pm.themeMode')||''};}catch(e){}
   /* The chrome keys above are a cache the page no longer keeps in step with a Project's own appearance rows: after
      NieR Dark / Auto was saved they still read friendly / auto, so the run's expected look was another look and a
      correct boot failed (PM7KIT-SW01-STALE-NIER-BOOT). The saved look is read from the active Project's rows; the
      chrome keys stay as a fallback for a document with no Project store. */
   let project={family:'',mode:''};
   try{const s=(window.PM12_KIMI&&PM12_KIMI.getState&&PM12_KIMI.getState().settings)||{};project={family:s['general.visual.theme']||'',mode:s['general.visual.theme-mode']||''};}catch(e){}
   const th=window.O55&&O55.theme?O55.theme():null, slug=document.documentElement.getAttribute('data-theme')||'';
   const nier=th?!!th.nier:!!(window.PM_NIER&&PM_NIER.on&&PM_NIER.on());
   const dark=!!(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches);
   let storage='open';try{localStorage.getItem('x');}catch(e){storage=e.name==='SecurityError'?'blocked':e.name;}
   return {timeOrigin:performance.timeOrigin,origin:window.origin,w:innerWidth,h:innerHeight,slug,chosen:(th&&th.chosen)||'',mode:(th&&th.mode)||'',nier,saved,project,dark,storage,cover:!!document.querySelector('#pmRoot .activity-panel.cover')};
  });
  const lookOf=x=>x.chosen+'-'+x.mode;
  const basicDark=x=>x.slug==='basic-dark'&&x.chosen==='basic'&&x.mode==='dark'&&!x.nier;
  /* a Project Theme row names a look, not a slug ('Basic Dark', 'NieR'): its family and its mode, where 'Auto' is the
     mode the browser's own colour-scheme preference resolves to, read from the browser and not from the page */
  const familyOf=x=>{const w=String(x||'').trim().toLowerCase().split(/\s+/)[0];return w==='nier'?'nier':w;};
  const projectLook=x=>{const fam=familyOf(x.project.family);if(!fam)return '';
   const m=/\blight\b/i.test(x.project.mode||'')?'light':/\bdark\b/i.test(x.project.mode||'')?'dark':(x.dark?'dark':'light');
   return fam+'-'+m;};
  /* 824: the frame is already on the page before the baseline below navigates it again, so a look lost between the two
     loads was taken as the look the run saved (PM7KIT-824-LOST-BEFORE-BASELINE). The first load is read here and the
     baseline must paint the same look.
     SOL62MAX/ASTRA62MAX-pm7kitday: the sandbox attribute used to land on the frame after its first document, so on that
     surface the first load was a normal document with storage and the baseline an opaque one, and the row comparing them
     was exempted there: a saved Friendly Dark, NieR or Retro Light first load "matched" a Basic Dark bootstrap. The frame
     now opens empty and takes the attribute before its first app load, so both loads run under the same flags with the
     same storage context, and the comparison below is judged on both surfaces. */
  // ASTRA62MAX-pm7kitmax2: the runner's own --sandbox selects the surface through t.app.sandboxed too, not only the kit's --set sandbox
  const sandbox=t.app.sandboxed(false);
  const sandboxFlags='allow-scripts allow-forms allow-popups allow-downloads';
  const [f]=await t.openSideBySide([{url:sandbox?'about:blank':visitUrl('initial'),width:1024,height:480}],{height:480,settleMs:0});
  if(sandbox){
   await (await f.frameElement()).evaluate((el,flags)=>el.setAttribute('sandbox',flags),sandboxFlags);
   await f.goto(visitUrl('initial'),{timeout:30000});
  }
  const firstA=await f.waitForFunction(()=>window.__PM56_BOOT_OK&&window.PM56_PORT?.ready,null,{timeout:30000}).then(()=>look()).catch(()=>null);
  await t.page.waitForTimeout(200);
  const firstB=firstA?await look():null;
  const opaqueDocument=async (visit,doc)=>{
   const flags=await (await f.frameElement()).getAttribute('sandbox');
   return t.check('SW01 uses an opaque sandbox for '+visit,
    flags===sandboxFlags&&doc?.origin==='null'&&doc.storage==='blocked',
    JSON.stringify({flags,origin:doc?.origin,storage:doc?.storage}));
  };
  if(sandbox&&!await opaqueDocument('the first load',firstB))return;
  // Match the retained films: bootstrap Home once, then measure the first input after each fresh reload. The two
  //   bootstrap reads let a boot hook that applies the look land (it runs just after boot, as the break page's does);
  //   no idle/settling delay is introduced into a measured reload.
  await f.goto(visitUrl('bootstrap'),{timeout:30000});
  await f.waitForFunction(()=>window.__PM56_BOOT_OK&&window.PM56_PORT?.ready);
  await f.locator('#o55np-reboot').waitFor({state:'detached',timeout:15000});
  const bootA=await look();
  await t.page.waitForTimeout(200);
  const bootB=await look();
  const freshDocument=async (visit,previous,current)=>t.check(
   'SW01 loads a new document for '+visit,
   Number.isFinite(previous?.timeOrigin)&&Number.isFinite(current.timeOrigin)&&previous.timeOrigin!==current.timeOrigin,
   JSON.stringify({previous:previous?.timeOrigin,current:current.timeOrigin}));
  if(!await freshDocument('bootstrap',firstB,bootB))return;
  if(sandbox&&!await opaqueDocument('bootstrap',bootB))return;
  // the run's look is the one it has saved before the first reload (a surface without storage saves nothing and is
  //   held to what it boots in); the saved mode may be 'Auto', which is resolved against the browser's colour scheme
  const savedIdentity=projectLook(bootB)||(bootB.saved.family?bootB.saved.family+'-'+(bootB.saved.mode==='auto'?bootB.mode:bootB.saved.mode):'');
  const savedLook=savedIdentity||lookOf(bootB);
  t.log('run look '+savedLook+' from '+(projectLook(bootB)?'the Project rows':'the chrome keys or the boot')+' '+JSON.stringify({bootA,bootB}));
  /* D-2 (DAYD-READ-NOTES-20261130): O55.theme() reads a missing root slug as Basic Dark, so this row's chosen x mode
     pair can agree while the boot lost data-theme altogether. The measured rows carry the slug's requirement
     (basicDark); this one now does too, so a boot that paints the right family and mode from the fallback fails here. */
  await t.check('the run boots in the look it saved ('+savedLook+')',
   !!bootB.chosen&&!!bootB.slug&&lookOf(bootA)===lookOf(bootB)&&(!savedIdentity||lookOf(bootB)===savedIdentity),
   JSON.stringify({bootA,bootB,savedLook}));
  /* 824: a look lost on the navigation between the first load and the baseline is caught here: both loads are named.
     SOL62MAX/ASTRA62MAX-pm7kitday: the row is judged on both surfaces now (the two loads share the surface's storage
     context, see above), and it compares the whole appearance rather than the chosen x mode pair alone: NieR paints over
     Basic's slug, so a first load in NieR Dark must not match a Basic Dark bootstrap. The row before it names the storage
     context both loads ran in, so a surface that reintroduced the split fails here instead of skipping the comparison. */
  const appearanceOf=x=>lookOf(x)+'/'+x.slug+(x.nier?'/nier':'');
  await t.check('the first load and the bootstrap run in one storage context ('+(firstB?firstB.storage:'no first load')+')',
   !!firstB&&firstB.storage===bootB.storage,
   JSON.stringify({first:firstB&&{appearance:appearanceOf(firstB),storage:firstB.storage},bootstrap:{appearance:appearanceOf(bootB),storage:bootB.storage}}));
  await t.check('the bootstrap paints what the frame\'s first load did ('+lookOf(firstB||bootB)+')',
   !!firstB&&appearanceOf(firstB)===appearanceOf(bootB),
   JSON.stringify({first:firstB&&appearanceOf(firstB),bootstrap:appearanceOf(bootB),firstA}));
  // the run's saved Project rows, put back after SW01 so the rest of this file still opens in the run's own look
  const inherited=await f.evaluate(()=>{
   const s=PM12_KIMI.getState().settings||{};
   return {theme:s['general.visual.theme']||'',mode:s['general.visual.theme-mode']||''};
  });
  // the calibrated scene, saved the way a person saves it (Settings' own Theme and Light-or-dark rows): a refused
  //   write paints without saving, and its return value says so. Setup only: the paint is waited for before the first
  //   measured reload, and nothing is waited for inside one.
  /* 824: a row that already holds the calibrated value is not written again. Writing it marked an unchanged default
     Theme as edited in Settings ("Changed in this project" on a fresh Project) after a timing check
     (PM7KIT-SW01-DEFAULT-MARKED-EDITED).
     The row that is written is written alone (syncRelated false, the way Settings' own chrome pickers write one):
     the related-row sync rewrites the other row's word too, which marks an unchanged Theme as edited when the run
     calibrates from Basic Dark / Auto, where only the mode row differs (PM7KIT-SW01-AUTO-MARKED-EDITED). */
  const calibratedRows=await f.evaluate(()=>{
   const ids=['general.visual.theme','general.visual.theme-mode'],want={'general.visual.theme':'Basic Dark','general.visual.theme-mode':'Dark'};
   const read=()=>{const st=PM12_KIMI.getState(),s=st.settings||{};return {theme:s[ids[0]]||'',mode:s[ids[1]]||'',changed:ids.map(i=>!!st.changed[i])};};
   const before=read(),writes=[],accepted=[];
   if(before.theme!==want[ids[0]])writes.push(ids[0]);
   if(before.mode!==want[ids[1]])writes.push(ids[1]);
   for(const id of writes)accepted.push(PM12_KIMI.setSettingFromHost(id,want[id],true,false));
   return {before,writes,accepted,...read()};
  });
  await t.check('SW01 saves Basic Dark through the app\'s Theme setting before the first reload',
   calibratedRows.accepted.every(x=>x===true)&&calibratedRows.theme==='Basic Dark'&&calibratedRows.mode==='Dark',
   JSON.stringify({inherited,calibratedRows}));
  await t.check('SW01 leaves a Theme row that already holds Basic Dark unmarked in this project',
   calibratedRows.before.theme!=='Basic Dark'||!calibratedRows.changed[0],
   JSON.stringify({before:calibratedRows.before,changed:calibratedRows.changed,writes:calibratedRows.writes}));
  await f.waitForFunction(()=>document.documentElement.getAttribute('data-theme')==='basic-dark'&&!(window.PM_LOOK_COVERED&&PM_LOOK_COVERED()),null,{timeout:20000}).catch(()=>{});
  await t.page.waitForTimeout(500);
  const calibrated=await look();
  t.log('calibrated look '+JSON.stringify(calibrated));
  await t.check('SW01 measures the calibrated Basic Dark scene',
   basicDark(calibrated)&&calibrated.w===1024&&calibrated.h===480&&!calibrated.cover,JSON.stringify(calibrated));
  let previous=calibrated;
  for(let i=0;i<Number(t.args.reps||10);i++) {
   await t.page.mouse.move(0,0);
   await f.goto(visitUrl(i),{timeout:30000});
   await f.waitForFunction(()=>window.__PM56_BOOT_OK&&window.PM56_PORT?.ready);
   await f.locator('#o55np-reboot').waitFor({state:'detached',timeout:15000});
   const frame=await look();
   if(!await freshDocument('measured reload '+i,previous,frame))break;
   if(sandbox&&!await opaqueDocument('measured reload '+i,frame))break;
   previous=frame;
   t.log('measured reload '+i+' '+lookOf(frame)+' slug '+frame.slug+' '+JSON.stringify({w:frame.w,h:frame.h,cover:frame.cover}));
   await t.check('fresh Basic Dark Home after reload '+i,frame.w===1024&&frame.h===480&&basicDark(frame)&&!frame.cover,JSON.stringify({frame}));
   const b=f.locator('#pmRoot [data-action="open-activity"]').first();
   await f.evaluate(installActivityInputProbe);
   await f.evaluate(()=>{
    window.__activityClickRenders=0;window.__activityClickActive=false;
    PM56_EXT.slot('afterRender',(_ctx,info)=>{if(window.__activityClickActive&&info.phase==='app')window.__activityClickRenders++;});
    document.addEventListener('click',()=>{window.__activityClickActive=false;},{once:true});
    document.addEventListener('click',e=>{
     if(e.isTrusted&&e.target.closest('[data-action="open-activity"]'))window.__activityClickActive=true;
    },{capture:true,once:true});
   });
   const stage=await f.locator('#pmRoot .chat-stage').boundingBox();
   const box=await b.boundingBox();
   const clock=await beginActivityFrameClock(t.window);
   await t.page.mouse.move(box.x+box.width/2,box.y+box.height/2);
   let input,paint;
   try{
    await t.mark('first click '+i);
    await t.page.mouse.click(box.x+box.width/2,box.y+box.height/2);
    await t.page.waitForTimeout(1200);
    input=await f.evaluate(()=>window.__activityPaintInput);
   }finally{await clock.stop();}
   const dir=join(t.run.dir,'activity-first-paint-'+i);mkdirSync(dir,{recursive:true});
   writeFileSync(join(dir,'before.png'),clock.beforePng);
   for(let j=0;j<clock.frames.length;j++)writeFileSync(join(dir,String(j).padStart(3,'0')+'.png'),clock.frames[j].png);
   writeFileSync(join(dir,'frames.json'),JSON.stringify({input,stage,frames:clock.frames.map(({png,...frame})=>frame)},null,2));
   try{paint=clock.analyze(input,stage);}catch(error){paint={error:error.message};}
   writeFileSync(join(dir,'paint.json'),JSON.stringify(paint,null,2));
   const {samples,...summary}=paint;
   t.log('input to first cover paint '+i+': '+JSON.stringify({...summary,frames:samples?.length}));
   await t.check('first click painted within 500 ms '+i,
    !paint.error&&paint.input.trusted&&paint.elapsed>=0&&paint.elapsed<=500);
   await t.equal('cover click avoids full transcript render '+i,await f.evaluate(()=>window.__activityClickRenders),0);
   await t.painted(f.locator('#pmRoot .activity-panel.cover'));
  }
  // put the run's own saved look back, so nothing measured after SW01 reads the calibration as the run's look
  //   both rows count: on a dark system 'Match my computer' and fixed Dark show the same Theme row
  //   each row is written alone (syncRelated false), as in the calibration above: both rows are written here when
  //   they differ, so the pair comes back exactly and neither is marked edited by the other's sync row
  if((inherited.theme&&inherited.theme!==calibratedRows.theme)||(inherited.mode&&inherited.mode!==calibratedRows.mode)){
   const back=await f.evaluate(rows=>{
    const accepted=[];
    if(rows.theme)accepted.push(PM12_KIMI.setSettingFromHost('general.visual.theme',rows.theme,true,false));
    if(rows.mode)accepted.push(PM12_KIMI.setSettingFromHost('general.visual.theme-mode',rows.mode,true,false));
    const s=PM12_KIMI.getState().settings||{};
    return {accepted,theme:s['general.visual.theme']||'',mode:s['general.visual.theme-mode']||''};
   },inherited);
   t.log('restored the run look '+inherited.theme+'/'+inherited.mode+' '+JSON.stringify(back));
   await t.check('SW01 puts the run\'s own saved Theme and Light-or-dark rows back',
    back.accepted.every(x=>x===true)&&(!inherited.theme||back.theme===inherited.theme)&&(!inherited.mode||back.mode===inherited.mode),
    JSON.stringify({inherited,back}));
  }
 },
 'SW01 press builds no Activity preview, keyboard focus does': async t => {
  // The focus a press gives an Activity bar button used to open its preview at once; the click then dropped it. Count
  // every preview the overlay root gets during one real press held 150 ms, with no hover dwell before it.
  const watch=()=>{window.__abCards=0;new MutationObserver(rs=>{for(const r of rs)for(const n of r.addedNodes)if(n.nodeType===1&&n.matches?.('.ab-card[data-overlay="hover"]'))window.__abCards++;}).observe(document.getElementById('pmOverlayRoot'),{childList:true,subtree:true});};
  let f=await t.app.open();
  await f.evaluate(watch);
  const b=f.locator('#pmRoot [data-action="open-activity"]').first();
  const box=await b.boundingBox();
  await t.page.mouse.move(box.x+box.width/2,box.y+box.height/2);
  await t.page.mouse.down();
  await t.page.waitForTimeout(150);
  const held=await f.evaluate(()=>({cards:window.__abCards,shown:!!document.querySelector('#pmOverlayRoot .ab-card[data-overlay="hover"]'),focused:document.activeElement?.dataset?.action}));
  await t.page.mouse.up();
  await t.page.waitForTimeout(400);
  const opened=await f.evaluate(()=>({cards:window.__abCards,cover:!!document.querySelector('#pmRoot .activity-panel.cover, #pmRoot .activity-panel')}));
  t.log('press '+JSON.stringify({held,opened}));
  await t.check('a held press shows no Activity preview',held.cards===0&&!held.shown,JSON.stringify(held));
  await t.check('the press still opens Activity Detail, with no preview built on the way',opened.cover&&opened.cards===0,JSON.stringify(opened));
  f=await t.app.open();
  await f.evaluate(watch);
  await t.page.keyboard.press('Shift');
  await f.locator('#pmRoot [data-action="open-activity"]').first().focus();
  await t.page.waitForTimeout(300);
  const kb=await f.evaluate(()=>({visible:document.activeElement?.matches(':focus-visible'),cards:window.__abCards,shown:!!document.querySelector('#pmOverlayRoot .ab-card[data-overlay="hover"]')}));
  t.log('keyboard focus '+JSON.stringify(kb));
  await t.check('keyboard focus opens the Activity preview at once',kb.visible&&kb.shown,JSON.stringify(kb));
 },
 'SW01 long idle jobs wait for a still pointer': async t => {
  // A job that holds the main thread long in one task (the editor sheet's idle build, ~170 ms; the sound engine's
  // AudioContext, 54-117 ms) is asked through PM_BUSY.idle with quiet: 600. While the pointer moves, a quiet job must
  // not run; it runs once the pointer has been still 600 ms. Both are asked with a 1 s timeout, so the idle callback
  // comes during the motion even when the page leaves no idle time: the plain job runs then, the quiet one asks again
  // (before the quiet option it ran during the motion too). Real pointer moves over the page, no synthetic events.
  const f=await t.app.open();
  await f.evaluate(()=>{window.__moves=[];window.addEventListener('pointermove',e=>window.__moves.push(performance.now()),{capture:true,passive:true});
   window.__quietRan=[];window.__plainRan=[];});
  const box=await t.page.locator('body').boundingBox();
  await t.page.mouse.move(box.x+300,box.y+200);
  await f.evaluate(()=>{window.__asked=performance.now();PM_BUSY.idle(()=>window.__quietRan.push(performance.now()),1000,{quiet:600});PM_BUSY.idle(()=>window.__plainRan.push(performance.now()),1000);});
  const t0=Date.now();let k=0;
  while(Date.now()-t0<2500){k++;await t.page.mouse.move(box.x+300+(k%25)*12,box.y+200+(k%9)*10);await t.page.waitForTimeout(40);}
  const stopped=await f.evaluate(()=>window.__moves.at(-1));
  await f.waitForFunction(()=>window.__quietRan.length>0,null,{timeout:5000}).catch(()=>{});
  const r=await f.evaluate(()=>({quiet:window.__quietRan,plain:window.__plainRan,asked:window.__asked,moves:window.__moves.length,first:window.__moves[0],last:window.__moves.at(-1)}));
  await t.check('pointer moved through the window',r.moves>15&&r.last-r.asked>1500,JSON.stringify({moves:r.moves,asked:r.asked,last:r.last}));
  await t.check('the plain idle job asked beside it ran during the motion',r.plain.length===1&&r.plain[0]<r.last,JSON.stringify(r));
  await t.check('the quiet job ran once, 600 ms or more after the last pointer move',r.quiet.length===1&&r.quiet[0]-r.last>=600,JSON.stringify({quiet:r.quiet,last:r.last,stopped,gap:r.quiet[0]-r.last}));
 },
 'SW11 duplicate titles select identity': async t => {
  const f=await t.app.open();
  const id=await f.evaluate(()=>{
   const W=PM_WORK, c=PM56_APP.ctx(), agents=W.items({thread:c.state.selectedThread,kind:'agent'}).filter(x=>x.role!=='main');
   agents[0].title=agents[1].title='Same title'; agents[0].state=agents[1].state='waiting'; agents[0].startedAt=Date.now(); agents[1].startedAt=Date.now()-10000; agents[0].ask=agents[1].ask='Review me';
   PM56_APP.render(); return agents[1].id;
  });
  await f.locator('[data-action="work-dock-review"][data-id="'+id+'"]').click();
  await t.equal('selected second agent',await f.evaluate(()=>PM56_APP.ctx().state.activity.selected?.id),id);
 },
 'SW12 shared sound switch': async t => {
  const f=await t.app.open();
  await f.locator('#pmSoundBtn').click();
  await f.locator('#psmMenu [data-psm-sound="off"]').click();
  await t.page.keyboard.press('Escape');
  const r=await f.evaluate(()=>({chat:PM56_SOUND.muted,pip:O55.sound.pip.chatMute.muted,row:PM_CHAT_SETTINGS.values()['general.interaction.sound-effects']}));
  t.log(JSON.stringify(r)); await t.check('chat and Pip share mute',r.chat===r.pip && r.row===!r.chat);
  await f.evaluate(()=>O55.sound.pip.chatMute.setMuted(false));
  await t.page.waitForTimeout(300);
  await t.check('Pip switch projects to chat',await f.evaluate(()=>!PM56_SOUND.muted));
 },
 'SW36 opened Detail resize frames': async t => {
  await t.viewport(1390,900);const f=await t.app.open();
  await f.evaluate(()=>{PMW.chatCol.setWidth(760);PM56_DEMO.openActivity('subagents','agent-schema');});
  await t.painted('#pmRoot .activity-panel');
  await f.evaluate(()=>{
   window.__dockFrames=[];window.__dockSampling=true;
   const sample=()=>{if(!window.__dockSampling)return;
    const panel=document.querySelector('#pmRoot .activity-panel'),stage=document.querySelector('#pmRoot .chat-stage');
    window.__dockFrames.push({time:performance.now(),width:stage.getBoundingClientRect().width,cover:panel.classList.contains('cover')});
    requestAnimationFrame(sample);
   };requestAnimationFrame(sample);
  });
  await t.viewport(1177,900);await t.until('twenty resize frame samples',()=>window.__dockFrames.length>=20);
  const frames=await f.evaluate(()=>{window.__dockSampling=false;return window.__dockFrames;});
  t.log(JSON.stringify(frames));
  await t.check('every resized frame has 360 messages or cover',frames.length>=20&&frames.every(x=>x.cover||x.width>=360));
  await t.painted('#pmRoot .activity-panel.cover');
 },
 'SW36 dock keeps 360 pixels': async t => {
  await t.viewport(1177,900); const f=await t.app.open();
  await f.locator('#pmRoot [data-action="open-activity"]').first().click();
  await t.page.waitForTimeout(800);
  for(const w of [740,860,1024,1120,1136,1137,1138,1176,1177,1178,1280,1390,1920]) {
   await t.viewport(w,900);await t.page.waitForTimeout(200);
   const r=await f.evaluate(()=>({w:document.querySelector('#pmRoot .chat-stage').getBoundingClientRect().width,cover:!!document.querySelector('#pmRoot .activity-panel.cover')}));
   t.log(w+' '+JSON.stringify(r));await t.check(w+' messages at least 360 or covered',r.w>=360||r.cover);
  }
 }
};
