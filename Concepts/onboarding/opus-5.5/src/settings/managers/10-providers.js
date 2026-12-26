/* Providers & Accounts — the AI services this project can use, the accounts behind each one, and the choices that
   decide which model does which job. Four tabs, each answering one question:
   - Services: what is connected, what needs a step, and each service's accounts. Grouped the way onboarding groups
     them: plans you pay for monthly, pay-as-you-go API accounts, and free or self-run options. A pay-as-you-go API is
     its own service next to its plan ("Claude plan, not the Anthropic API"), never a sign-in method inside it.
   - Models: the everyday model, a model for each job, presets and fine-tuning.
   - Limits & switching: what happens when an account or a service runs out.
   - Usage & budgets: spending limits, warnings, and what the Usage page shows.
   Settings that describe one account (nickname, jobs it may do, who is billed, its key, its Google Cloud project,
   when it switches) are drawn inside that account, and the ones that describe one service inside that service; the
   old flat "Accounts & sign-in" and "API keys & credentials" lists are gone. Keys are entered only in a service's own
   key dialog and are never shown or stored in settings.
   Everything the rest of the concept reads (acc.default, p.defaultAccount, routing.defaultModel, the catalog's
   enabled union) is still derived by recompute()/derive(), so Commands, Web, Media and Back Seat Driver keep working. */
(function () {
  const ID = 'providers';
  const KEY = 'providers-accounts-models';
  const TABS = [{ id: 'services', label: 'Services' }, { id: 'models', label: 'Models' }, { id: 'limits', label: 'Limits & switching' }, { id: 'usage', label: 'Usage & budgets' }];
  const GROUPS = [
    { id: 'plan', label: 'Subscriptions and plans', help: 'A plan you already pay for' },
    { id: 'use', label: 'Pay as you go', help: 'Billed by what you use' },
    { id: 'own', label: 'Free and your own', help: 'Free routes, and models you run yourself' }
  ];
  const all = () => state.providers;
  const current = () => all().find(p => p.id === state.selectedProvider) || all()[0];
  const byId = id => all().find(p => p.id === id) || current();
  const find = id => all().find(p => p.id === id);
  /* (GitHub Models, closed by GitHub on 2026-07-30, is never offered, even from a saved list: MS-118) */
  const routes = () => (state.freeRoutes || []).filter(r => !['free-community', 'free-github-models', 'free-cerebras', 'free-hf'].includes(r.id));
  const routeById = id => routes().find(r => r.id === id) || routes()[0];
  /* The free routes onboarding offers, from free-coding-models v0.6.0 and each vendor's page (read 2026-10-31): GitHub
     closed GitHub Models on 2026-07-30; Cerebras (a payment-method trial) and Hugging Face (no free credit) aren't free. */
  const ROUTE_NAMES = { 'free-openrouter': 'OpenRouter free models', 'free-groq': 'Groq free plan', 'free-nvidia': 'NVIDIA free models' };
  const routeName = r => ROUTE_NAMES[r.id] || r.name;
  const RUNS_OUT = {
    'next-account': ['Try my next account', 'Then another service, if that is allowed under Limits & switching.'],
    'next-service': ['Move to another service', 'The next service in your try order takes over.'],
    'next-route': ['Try the next free route', 'Free routes are tried in the order shown below.'],
    ask: ['Stop and ask me', 'Work pauses until you choose what to do.'],
    overage: ['Keep going, billed by use', 'Pay-per-use pricing after the plan\'s included usage ends.']
  };
  const PLAN_TEXT = { Included: 'Included in your plan', Metered: 'Pay per use', Plan: 'Included in the coding plan', Free: 'Free route', Unknown: 'Plan unknown until sign-in', Unavailable: 'Unavailable' };
  const WINDOW_KEYS = ['fiveHour', 'weekly', 'monthly'];
  const WINDOW_LABELS = { fiveHour: '5-hour window', weekly: 'Weekly window', monthly: 'Monthly window' };
  const EMPTY_ROUTING = () => ({ defaultModel: '', accountOrder: [], exhaustion: 'next-service' });
  const ACC = 'providers-account', SVC = 'providers-service';
  /* Settings that belong to one account (drawn in each account) and where the service-specific ones live. */
  const ACCOUNT_MODEL = 'ai.accounts.default-model';
  const ACCOUNT_IDS = ['ai.accounts.account-name', 'ai.accounts.account-enabled', 'ai.accounts.account-roles', 'ai.accounts.billing-entity', 'ai.accounts.claude-login-method', 'ai.accounts.codex-auth-family', 'ai.accounts.gcp-project-id', 'ai.accounts.account-priority', 'ai.accounts.switch-mode-override', 'ai.accounts.cooldown-policy', 'ai.accounts.retry-budget', 'ai.accounts.quota-profile', 'ai.accounts.auth-family', 'ai.accounts.credential-storage', 'ai.accounts.auth-surface', 'ai.accounts.set-preferred-account'];
  const OWNER = {
    'ai.accounts.claude-login-method': 'claude-code', 'system.advanced.cli-path-claude': 'claude-code',
    'ai.accounts.codex-auth-family': 'openai-codex', 'ai.accounts.openai-api-key': 'openai-codex',
    'ai.accounts.anthropic-api-key': 'anthropic-api', 'ai.accounts.gemini-api-key': 'gemini-direct', 'ai.accounts.gcp-project-id': 'vertex',
    'ai.accounts.cursor-api-key': 'cursor-cli', 'system.advanced.cli-path-cursor': 'cursor-cli', 'ai.accounts.minimax-api-key': 'minimax-coding',
    'ai.usage.free-models-auto-apply': 'free-models'
  };

  PM51.style(`
    #panel-settings #provider-roster .resource-row-meta, #panel-settings #provider-roster .resource-row-name { white-space: normal; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; line-height: 1.3; }
    #panel-settings .pm51-providers-acc { container-type: inline-size; }
    #panel-settings .pm51-providers-acc .pm51-acc-head { flex-wrap: wrap; row-gap: 6px; }
    #panel-settings .pm51-providers-acc .pm51-acc-copy { flex: 1 1 240px; }
    #panel-settings .pm51-providers-acc .pm51-acc-end { margin-left: auto; }
    #panel-settings .pm51-providers-acc .pm51-acc-usage { display: inline-flex; align-items: center; min-height: 18px; font-size: 11px; color: var(--k3-text-3); }
    #panel-settings .pm51-providers-acc .pm51-acc-meters { grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); max-width: none; align-items: end; }
    #panel-settings .pm51-providers-acc .pm51-meter-value { white-space: normal; overflow: visible; text-overflow: clip; }
    #panel-settings .pm51-providers-order { display: inline-flex; align-items: center; gap: 2px; }
    #panel-settings .pm51-providers-acc .pm51-acc-end .pm51-btn.small { white-space: nowrap; }
    #panel-settings .pm51-providers-acc-actions { display: flex; flex-wrap: wrap; gap: 8px; padding: 12px 0 2px; border-top: 1px solid var(--k3-line); margin-top: 6px; }
    @container (max-width: 560px) { #panel-settings .pm51-providers-acc .pm51-acc-item.is-open .pm51-acc-inner { padding-left: 0; } }
  `);

  /* ---------- derived state ---------------------------------------------- */
  function plain(p) {
    if (p.status === 'disabled') return 'Off';
    if (p.status === 'not-installed') return 'Not installed';
    if (p.status === 'active') return 'Ready';
    if (p.status === 'attention') return p.signedIn ? 'Needs attention' : 'Needs sign-in';
    if (p.status === 'setup') return 'Not set up';
    if (p.status === 'checking') return 'Checking';
    return PM51.plain(p.status);
  }
  const tone = p => PM51.tone(plain(p));
  const enabledModels = p => (p.models || []).filter(m => m.enabled);
  const modelName = (p, id) => ((p.models || []).find(m => m.id === id) || {}).name || id || '';
  const inUse = acc => !!acc.active && acc.enabled !== false;
  const activeAccounts = p => (p.accounts || []).filter(inUse);
  const usage = acc => (acc && acc.usage && typeof acc.usage === 'object') ? acc.usage : { text: typeof (acc || {}).usage === 'string' ? acc.usage : '', windows: {} };
  const windowsOf = p => (p.windows && typeof p.windows === 'object' && !Array.isArray(p.windows)) ? p.windows : {};
  const windowKeys = p => { const w = windowsOf(p); return WINDOW_KEYS.filter(k => w[k] != null).concat(Object.keys(w).filter(k => !WINDOW_KEYS.includes(k))); };
  const windowLabel = (p, k) => { const v = windowsOf(p)[k]; return typeof v === 'string' && v ? v : (WINDOW_LABELS[k] || PM51.plain(k)); };
  const accModels = acc => Array.isArray(acc.models) ? acc.models : [];
  const accModel = (acc, id) => accModels(acc).find(m => m.id === id);
  const accModelOn = (acc, id) => { const m = accModel(acc, id); return !!(m && m.enabled); };
  const accEnabled = (p, acc) => (p.models || []).filter(m => accModelOn(acc, m.id));
  /* Models for work that writes, excluding models that only make or read images. */
  const writes = m => !(m.caps || []).length || (m.caps || []).some(c => !/^image-/.test(c));
  const accountModelChoices = (p, acc) => accEnabled(p, acc).filter(writes);
  const modelValue = (p, m) => `${p.id}/${m.id}`;
  const accountModelPickAllowed = (p, acc, pick) =>
    pick === 'inherit' || accountModelChoices(p, acc).some(m => modelValue(p, m) === pick);
  const seatless = acc => /seat/i.test(String(acc.health || ''));
  const limitHit = acc => /limit/i.test(String(acc.health || '')) || Object.values(usage(acc).windows || {}).some(w => w && typeof w === 'object' && Number(w.pct) >= 100);
  const routingOf = p => { if (!p.routing || typeof p.routing !== 'object') p.routing = EMPTY_ROUTING(); if (!Array.isArray(p.routing.accountOrder)) p.routing.accountOrder = []; return p.routing; };
  const orderOf = p => routingOf(p).accountOrder;
  const orderedAccounts = p => { const accs = p.accounts || []; const order = orderOf(p); return order.map(id => accs.find(x => x.id === id)).filter(Boolean).concat(accs.filter(x => !order.includes(x.id))); };
  /* The account tried first: the highest-priority account that is signed in and in use. */
  const usedFirst = p => orderedAccounts(p).find(inUse);
  const defaultAccount = usedFirst;
  const routeStatus = r => r.status === 'active' ? 'Ready' : r.status === 'attention' ? 'Needs attention' : 'Off';
  const routesOn = () => routes().filter(r => r.enabled).length;
  const planText = m => PLAN_TEXT[m.plan] || m.plan || '';
  const countText = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;
  const ordinal = n => ['first', 'second', 'third', 'fourth', 'fifth', 'sixth'][n - 1] || `#${n}`;
  const accKey = (p, acc) => `acc-${p.id}-${acc.id}`;
  const save = () => { saveState(); PM51.refresh(ID, { swap: false }); };
  const example = (title, message) => PM51.toast(title, message || 'Example data only. Nothing was installed, sent, or changed outside this preview.', 'info');
  const muted = text => `<span class="pm51-row-value is-muted">${h(text)}</span>`;
  const keyWays = p => (p.signIn || []).filter(s => s[0] === 'apikey');
  const keyOnly = p => (p.signIn || []).length > 0 && (p.signIn || []).every(s => s[0] === 'apikey');
  /* An account that signs in with a key (a plan credential or a pay-as-you-go key), not a browser sign-in. */
  const isKeyAccount = (p, acc) => p.keyOnlyFor ? PM51.scopedValue(acc, 'ai.accounts.codex-auth-family') === p.keyOnlyFor : (keyOnly(p) || /key|credential/i.test(String(acc.method || '')));
  const accKeySetting = (p, acc) => p.key && isKeyAccount(p, acc) ? p.key : '';
  /* where keys are kept: the keychain on the computer that does the work, named from onboarding's record when there is
     one (this computer, or the Server such as Home NAS), the same words the wizard uses (provider-login audit P11) */
  const keychainHome = () => { const r = window.PM_ONBOARDING_RESULT, hst = r && r.host; return !hst ? 'the keychain on the computer that does the work' : hst.role === 'this_device' ? "this computer's keychain" : `the keychain on ${hst.name}`; };
  const opencodeOn = () => PM51.value('ai.accounts.opencode-enable') === true || PM51.value('ai.accounts.opencode-enable') === 'on';

  function statusLabelFor(p) {
    const base = plain(p);
    if (p.id === 'free-models') return base === 'Off' ? base : `${base} · ${routesOn()} of ${routes().length} routes on`;
    /* in use of total, so Settings and Usage count the same accounts (a signed-out account still counts in the total) */
    const n = activeAccounts(p).length, total = (p.accounts || []).length;
    if (base === 'Ready' && n) return `${base} · ${total > n ? `${n} of ${countText(total, 'account')}` : countText(n, 'account')}`;
    if (base === 'Needs attention' && p.id === 'github-copilot') return 'Needs a Copilot seat';
    return base;
  }
  function syncFree() {
    const p = find('free-models'); if (!p) return;
    p.statusLabel = statusLabelFor(p);
  }
  /* Pure derivations: account order, "used first", default account, default model, the catalog's enabled union over
     signed-in accounts that are in use, and readiness. Never touches p.status (recompute does). */
  function derive(p) {
    if (p.id === 'free-models') { syncFree(); return; }
    const r = p.readiness || (p.readiness = { installed: !!p.installed, signedIn: !!p.signedIn, accountChosen: false, modelsReady: false });
    const routing = routingOf(p);
    const accs = p.accounts || [];
    const ids = accs.map(x => x.id);
    routing.accountOrder = routing.accountOrder.filter((id, i, arr) => ids.includes(id) && arr.indexOf(id) === i);
    ids.forEach(id => { if (!routing.accountOrder.includes(id)) routing.accountOrder.push(id); });
    const active = activeAccounts(p);
    const first = usedFirst(p);
    accs.forEach(x => { x.default = !!first && x.id === first.id; });
    p.defaultAccount = first ? first.id : '';
    if (accs.length) (p.models || []).forEach(m => { m.enabled = active.some(x => accModelOn(x, m.id)); });
    const firstDefault = first && first.defaultModel && accModelOn(first, first.defaultModel) ? first.defaultModel : '';
    routing.defaultModel = firstDefault || (enabledModels(p)[0] || {}).id || '';
    p.signedIn = accs.some(x => x.active);
    r.signedIn = p.signedIn;
    r.accountChosen = p.kind === 'URL' ? true : active.length > 0;
    r.modelsReady = accs.length ? active.some(x => !seatless(x) && accEnabled(p, x).length > 0) : (p.signedIn && enabledModels(p).length > 0);
  }
  function recompute(p) {
    if (p.id === 'free-models') { syncFree(); return; }
    derive(p);
    const r = p.readiness;
    if (p.id === 'opencode' && !opencodeOn()) { if (p.status !== 'disabled') p.prevStatus = p.status; p.status = 'disabled'; }
    if (p.status !== 'disabled') {
      if (!r.installed) { p.status = p.kind === 'CLI' ? 'not-installed' : 'setup'; p.nextAction = p.kind === 'CLI' ? 'install' : p.kind === 'Server' ? 'attach' : p.nextAction; }
      else if (!p.signedIn) { p.status = (p.accounts || []).length ? 'attention' : 'setup'; p.nextAction = p.kind === 'URL' ? 'address' : keyOnly(p) ? 'apikey' : 'signin'; }
      else if (!r.accountChosen || !r.modelsReady) { p.status = 'attention'; p.nextAction = 'addaccount'; }
      else { p.status = 'active'; p.nextAction = 'addaccount'; }
    }
    p.statusLabel = statusLabelFor(p);
  }

  /* ---------- persisted-state migration ------------------------------------ */
  /* Older saved states carry string usage, provider-level model choices, the old three routing controls and only 13
     services. Strings become { text, windows: {} } (usage numbers are never invented), accounts without their own model
     list get a copy of the provider catalog, the old "When an account runs out" / "Allow paid overage" / "Usage
     boundary" become one "When it runs out" choice, services the fixture has and the saved list lacks are added in
     fixture order, and the fixture's names and groups replace the old ones. Runs at load and inside ensureStateShape. */
  const OLD_EXHAUSTION = { 'Try next eligible account, then fallback route': 'next-account', 'Use fallback route': 'next-service', 'Try the next free route': 'next-route', 'Stop and ask me': 'ask' };
  const DESCRIBE = ['name', 'product', 'connect', 'bill', 'vendor', 'pair', 'pairNote', 'key', 'keyOnlyFor', 'app', 'gcp', 'overage', 'regions', 'help'];
  function migrateAccount(p, acc) {
    if (!acc || typeof acc !== 'object') return;
    if (!acc.usage || typeof acc.usage !== 'object' || Array.isArray(acc.usage)) acc.usage = { text: typeof acc.usage === 'string' ? acc.usage : '', windows: {} };
    if (typeof acc.usage.text !== 'string') acc.usage.text = acc.usage.text == null ? '' : String(acc.usage.text);
    if (!acc.usage.windows || typeof acc.usage.windows !== 'object' || Array.isArray(acc.usage.windows)) acc.usage.windows = {};
    if (!Array.isArray(acc.models)) acc.models = (p.models || []).map(m => ({ id: m.id, enabled: !!m.enabled }));
    if (!acc.props || typeof acc.props !== 'object' || Array.isArray(acc.props)) acc.props = {};
    /* FO-228: replay saved flags for models still on the account before checking either default. */
    const savedModel = (state.accountModels || {})[`${p.id}/${acc.id}`];
    const flags = savedModel?.enabled;
    if (flags && typeof flags === 'object' && !Array.isArray(flags)) {
      for (const m of acc.models) {
        if (Object.hasOwn(flags, m.id) && typeof flags[m.id] === 'boolean') m.enabled = flags[m.id];
      }
    }
    if (typeof savedModel?.model === 'string' && accModelOn(acc, savedModel.model)) {
      acc.defaultModel = savedModel.model;
    } else if (typeof acc.defaultModel !== 'string' || (acc.defaultModel && !accModelOn(acc, acc.defaultModel))) {
      const want = p.routing?.defaultModel;
      acc.defaultModel = accModelOn(acc, want) ? want : (accEnabled(p, acc)[0]?.id || '');
    }
    const pick = savedModel?.pick ?? acc.props[ACCOUNT_MODEL];
    if (accountModelPickAllowed(p, acc, pick)) acc.props[ACCOUNT_MODEL] = pick;
    else delete acc.props[ACCOUNT_MODEL];
    /* USG-1 (Jared 2026-10-10): an account's own switch level is ai.accounts.hard-switch-level at scope account and
       ai.accounts.account-threshold-override is retired. A value saved under the old id is read once and carried to the
       new one (an own value already there wins), held under the warn level that applies to the account; then the old
       id is gone from the saved state and nothing reads or writes it again. */
    if (Object.prototype.hasOwnProperty.call(acc.props, OLD_ACCOUNT_SW)) {
      const old = acc.props[OLD_ACCOUNT_SW]; delete acc.props[OLD_ACCOUNT_SW];
      const n = old === '' || old === null || old === undefined ? NaN : Number(old);
      const have = acc.props['ai.accounts.hard-switch-level'];
      if (Number.isFinite(n) && n > 0 && n < 100 && (have === undefined || have === null || have === '')) { acc.props['ai.accounts.hard-switch-level'] = n; carried.push([p.id, acc.id]); }
      accountsCarried++;
    }
    if (p.regions && !p.regions.includes(acc.region)) acc.region = p.regions[0];
  }
  function migrateProvider(p) {
    if (!p || typeof p !== 'object') return;
    const fx = ((D && D.providers) || []).find(x => x.id === p.id);
    if (fx) {
      DESCRIBE.forEach(k => { if (fx[k] === undefined) delete p[k]; else p[k] = clone(fx[k]); });
      if (fx.kind !== p.kind) { p.kind = fx.kind; p.signIn = clone(fx.signIn); p.installed = fx.installed; p.readiness = Object.assign({}, p.readiness || {}, { installed: fx.readiness.installed }); p.installSource = fx.installSource; p.version = fx.version; if (p.status === 'not-installed') p.status = fx.status; }
      else if (JSON.stringify(fx.signIn) !== JSON.stringify(p.signIn)) p.signIn = clone(fx.signIn);
    }
    const routing = routingOf(p);
    if (OLD_EXHAUSTION[routing.exhaustion]) routing.exhaustion = OLD_EXHAUSTION[routing.exhaustion];
    if (routing.paidOverage) routing.exhaustion = 'overage';
    delete routing.paidOverage; delete routing.usageBoundary; delete p.advancedFields; delete p.advancedValues;
    if (!RUNS_OUT[routing.exhaustion]) routing.exhaustion = p.id === 'free-models' ? 'next-route' : 'next-service';
    if (!p.props || typeof p.props !== 'object' || Array.isArray(p.props)) p.props = {};
    if (!p.windows || typeof p.windows !== 'object' || Array.isArray(p.windows)) p.windows = fx && fx.windows && typeof fx.windows === 'object' ? clone(fx.windows) : {};
    (p.accounts || []).forEach(acc => migrateAccount(p, acc));
    derive(p);
  }
  const OLD_ACCOUNT_SW = 'ai.accounts.account-threshold-override';
  let accountsCarried = 0;
  const carried = [];   /* [providerId, accountId] whose carried level still has to be held under the warn level */
  function migrate() {
    if (!Array.isArray(state.providers)) return;
    accountsCarried = 0;
    const fixture = (D && D.providers) || [];
    const have = new Set(state.providers.map(p => p.id));
    fixture.forEach(fx => { if (!have.has(fx.id)) state.providers.push(clone(fx)); });
    /* free routes the fixture added since this list was saved (More free options) join it, off */
    if (Array.isArray(state.freeRoutes)) ((D && D.freeRoutes) || []).forEach(fr => { if (!state.freeRoutes.some(x => x.id === fr.id)) state.freeRoutes.push(clone(fr)); });
    const order = fixture.map(p => p.id);
    state.providers.sort((x, y) => (order.includes(x.id) ? order.indexOf(x.id) : 1e3) - (order.includes(y.id) ? order.indexOf(y.id) : 1e3));
    state.providers.forEach(migrateProvider);
    /* A service's state is what its readiness says, never a word carried in the data: a saved list, or the Usage
       review roster merged into the fixture (Concepts/usage-redesign/src/roster.json, which marks a service
       'active' when it adds an account with no model on), must not leave "Ready" above "Getting it ready" or count
       a service that cannot answer as ready (A2 B-1/B-2/B-3). recompute() keeps a service that is off as it is. */
    state.providers.forEach(recompute);
    /* a carried value is held under the warn level (once the policy helpers below exist) and saved at once, so the old
       id never comes back from storage */
    if (carried.length) { try { holdCarried(); } catch (e) { /* at first load: holdCarried() runs after the policy block */ } }
    if (accountsCarried) { try { saveState(); } catch (e) { /* the next save writes it */ } }
    try { if (adoptOnboarding()) saveState(); } catch (e) { /* never block boot on the onboarding record */ }
  }
  /* ---------- what onboarding connected (provider-login audit P13) -------------------------------------------
     Onboarding hands the app one record (pm.onboarding.result.v1, O55.handoff) whose accounts carry this list's
     provider ids. For the Project onboarding made, this roster is what onboarding connected: each account with its
     identity, how it signs in, its auth family, region and billing entity; a vendor program onboarding found or
     installed counts as installed; the rest waits for its sign-in; Free Models routes are on where onboarding set them
     up. With ONB_REPLACES_EXAMPLES the demo's example accounts are not shown for that Project (other Projects keep
     theirs). Adopted once per result; what the person changes here afterwards wins. Ids, labels and states only. */
  const ONB_REPLACES_EXAMPLES = true;
  function adoptOnboarding(res) {
    res = res || window.PM_ONBOARDING_RESULT;
    if (!res || !Array.isArray(res.accounts) || !res.project || !Array.isArray(state.providers)) return false;
    if (typeof window.PM_ACTIVE_PROJECT_ID !== 'string' || res.project.id !== window.PM_ACTIVE_PROJECT_ID || state.onboardingAdopted === res.finished_at) return false;
    state.onboardingAdopted = res.finished_at;
    const installed = new Set(res.installed_tools || []);
    all().forEach(p => {
      if (p.id === 'free-models' || p.kind === 'URL') return;
      if (ONB_REPLACES_EXAMPLES) p.accounts = [];
      if (p.kind === 'CLI') { p.installed = installed.has(p.id); (p.readiness = p.readiness || {}).installed = p.installed; }
    });
    res.accounts.forEach(a => {
      const p = find(a.settings_provider_id || a.provider_entry_id); if (!p) return;
      const acc = { id: 'onb-' + String(a.account_id).replace(/[^A-Za-z0-9-]/g, '-'), nickname: a.display_name, identity: a.display_identity || a.display_name, active: true, default: false,
        method: a.auth_method === 'api_key' ? (p.keyOnlyFor ? 'API key' : 'Plan credential') : a.auth_method === 'server_profile' ? (a.profile_mode === 'attach_existing_server' ? 'Attached server' : 'Managed server') : p.kind === 'CLI' ? 'Provider CLI sign-in' : `${p.name.split(' /')[0]} sign-in`,
        health: 'Healthy', usage: { text: '', windows: {} }, props: {} };
      if (p.keyOnlyFor) acc.props['ai.accounts.codex-auth-family'] = a.auth_family === 'api_key' ? 'api_key' : 'chatgpt';
      if (a.billing_entity) acc.props['ai.accounts.billing-entity'] = a.billing_entity;
      if (a.region && p.regions) acc.region = p.regions[a.region === 'china' ? 1 : 0];
      if (p.kind === 'CLI' || p.kind === 'Server') { p.installed = true; (p.readiness = p.readiness || {}).installed = true; }
      if (p.id === 'opencode' && !opencodeOn()) { try { commitSettingValue('ai.accounts.opencode-enable', true); } catch (e) { /* the row stays off */ } }
      (p.accounts = p.accounts || []).push(acc); migrateAccount(p, acc);
    });
    (res.free_routes || []).forEach(fr => {
      const r = (state.freeRoutes || []).find(x => x.id === fr.route_id); if (!r) return;
      if (fr.state === 'no_longer_available') { r.enabled = false; r.status = 'disabled'; r.signIn = 'No longer available'; return; }
      r.enabled = fr.state === 'ready' || fr.state === 'limit_reached';
      r.status = fr.state === 'ready' ? 'active' : fr.state === 'limit_reached' ? 'attention' : 'disabled';
      r.signIn = fr.state === 'not_set_up' ? 'Not set up' : fr.underlying_account ? `${fr.underlying_provider} · ${fr.underlying_account}` : fr.underlying_provider;
      if (fr.state === 'limit_reached') r.signIn = 'Limit reached; used again once it resets';
    });
    all().forEach(p => { if (p.id !== 'free-models') recompute(p); });
    /* Free Models is Ready only when onboarding turned a route on */
    const fm = find('free-models'); if (fm) fm.status = routesOn() ? 'active' : 'setup';
    syncFree();
    return true;
  }
  /* the record also arrives while the page runs (onboarding's Enter): adopt it then */
  window.addEventListener('pm:onboarding-result', e => { try { if (adoptOnboarding(e.detail)) save(); } catch (err) { /* left as it was */ } });
  const pm51ProvidersEnsureStateShape = ensureStateShape;
  ensureStateShape = function () { const r = pm51ProvidersEnsureStateShape.apply(this, arguments); try { migrate(); } catch (e) { /* never block boot on a fixture shape */ } return r; };
  migrate();
  /* The Settings Home "AI Providers" line counts the real list, not a fixed "7 ready". */
  window.O55ProviderSummary = () => {
    const ready = all().filter(p => plain(p) === 'Ready').length, attention = all().filter(p => /^Needs/.test(plain(p))).length;
    return `${ready} ready${attention ? ` · ${attention} need${attention === 1 ? 's' : ''} attention` : ''}`;
  };
  /* Settings Home's "Needs attention" rows and the rail's "Settings health" line say what the services' own states say
     (A2 B-3: Home read "Antigravity CLI needs sign-in" while the service was signed in and its page said Ready). The
     base page draws them as fixed markup; the two service rows are replaced here by one row per kind of step a
     service waits on (a seat, a sign-in, an account to turn on, a model to turn on), a kind shared by several services
     being one row that names them. The other rows (the phone alert) stay as the base page draws them. */
  function attentionKinds() {
    const kinds = { seat: [], signin: [], account: [], models: [] };
    all().forEach(p => {
      if (!/^Needs/.test(plain(p))) return;
      const r = p.readiness || {}, act = activeAccounts(p);
      /* a seat is what it waits on when one of its accounts has no seat and no other account can run a model, as its
         own page says (GitHub Copilot: a seatless account beside one with no model on) */
      if (p.signedIn && act.some(seatless) && !act.some(x => !seatless(x) && accEnabled(p, x).length)) kinds.seat.push(p);
      else if (!p.signedIn) kinds.signin.push(p);
      else if (!r.accountChosen) kinds.account.push(p);
      else kinds.models.push(p);
    });
    return kinds;
  }
  const ATTENTION_WORDS = {
    seat: { one: p => [`${p.name} cannot invoke`, 'Authentication is valid, but the account has no active seat.'], many: n => `${n} services have no seat`, then: 'Each signed-in account needs a seat before its models can run.', note: (n, ps) => n === 1 && ps[0].id === 'github-copilot' ? 'a Copilot seat' : n === 1 ? 'a seat' : `${n} seats` },
    signin: { one: p => [`${p.name} needs sign-in`, `Sign in again to use ${(p.accounts || []).length > 1 ? `its ${(p.accounts || []).length} accounts` : 'its account'}.`], many: n => `${n} services need sign-in`, then: 'Sign in again to use their accounts.', note: n => n === 1 ? 'a sign-in' : `${n} sign-ins` },
    account: { one: p => [`${p.name} has no account in use`, 'Turn on one of its accounts, or sign in to one again.'], many: n => `${n} services have no account in use`, then: 'Turn on one of each one’s accounts.', note: n => n === 1 ? 'an account to turn on' : `${n} services with no account in use` },
    models: { one: p => [`${p.name} has no model turned on`, 'Turn on at least one model in one of its accounts.'], many: n => `${n} services have no model turned on`, then: 'Turn on at least one model in each, or turn the service off.', note: n => n === 1 ? 'a model to turn on' : `${n} services with no model on` }
  };
  const namesLine = ps => ps.length <= 3 ? ps.map(p => p.name).join(', ') : `${ps.slice(0, 3).map(p => p.name).join(', ')} and ${ps.length - 3} more`;
  function attentionRows() {
    const kinds = attentionKinds();
    return Object.keys(ATTENTION_WORDS).filter(k => kinds[k].length).map(k => {
      const ps = kinds[k], w = ATTENTION_WORDS[k];
      const [title, meta] = ps.length === 1 ? w.one(ps[0]) : [w.many(ps.length), `${namesLine(ps)}. ${w.then}`];
      return { kind: k, ids: ps.map(p => p.id), note: w.note(ps.length, ps), html: `<button class="attention-row" data-action="select-provider" data-provider="${a(ps[0].id)}" data-attention-kind="${a(k)}"><span class="status-dot attention pm-status-mark" data-status="${k === 'seat' ? 'waiting' : 'warning'}" data-tone="attention" aria-hidden="true"></span><span class="setup-copy"><span class="setup-label">${h(title)}</span><span class="setup-meta">${h(meta)}</span></span>${icon('chevron')}</button>` };
    });
  }
  window.O55ProviderAttention = attentionRows;
  const SERVICE_ROW = /<button class="attention-row" data-action="select-provider" data-provider="[^"]*">[\s\S]*?<\/button>\s*/g;
  const OTHER_ROWS = html => (String(html).match(/<button class="attention-row"(?! data-action="select-provider")[\s\S]*?<\/button>/g) || []).length;
  const pm51ProvidersRenderHome = renderHome;
  renderHome = function () {
    const html = String(pm51ProvidersRenderHome.apply(this, arguments));
    const rows = attentionRows();
    let first = true;
    const out = html.replace(SERVICE_ROW, () => { if (!first) return ''; first = false; return rows.map(r => r.html).join('\n          ') + '\n          '; });
    const n = rows.length + OTHER_ROWS(html);
    return out.replace(/<span class="home-panel-meta">\d+ actionable items?<\/span>/, `<span class="home-panel-meta">${n} actionable item${n === 1 ? '' : 's'}</span>`);
  };
  const pm51ProvidersRenderRail = renderDomainRail;
  renderDomainRail = function () {
    const html = String(pm51ProvidersRenderRail.apply(this, arguments));
    const rows = attentionRows(), notes = rows.map(r => r.note).concat('a phone alert');
    const n = notes.length;
    const line = notes.length > 1 ? `${notes.slice(0, -1).join(', ')}${notes.length > 2 ? ',' : ''} and ${notes[notes.length - 1]}` : notes[0];
    return html.replace(/\d+ items? needs? attention<\/div>/, `${n} item${n === 1 ? ' needs' : 's need'} attention</div>`)
      .replace(/(<div class="side-card-note">)A sign-in, a Copilot seat, and a phone alert need review\.(<\/div>)/, (m, o, c) => `${o}${h(line.charAt(0).toUpperCase() + line.slice(1))} need${n === 1 ? 's' : ''} review.${c}`);
  };

  /* ---------- pieces ------------------------------------------------------ */
  function primaryFor(p) {
    const data = { provider: p.id };
    if (p.status === 'disabled') return { label: 'Turn on', icon: 'play', action: 'pm51-providers-turn-on', data };
    switch (p.nextAction) {
      case 'install': return { label: 'Install', icon: 'download', action: 'pm51-providers-install', data };
      case 'signin': return { label: 'Sign In', icon: 'user', action: 'pm51-providers-signin', data };
      case 'apikey': return { label: 'Enter API Key', icon: 'key', action: 'pm51-providers-apikey', data };
      case 'attach': return { label: 'Set up server', icon: 'server', action: 'pm51-providers-signin', data };
      case 'address': return { label: 'Enter address', icon: 'link', action: 'pm51-providers-address', data };
      case 'routes': return { label: 'Choose routes', icon: 'route', action: 'pm51-providers-routes', data };
      default: return { label: 'Add account', icon: 'plus', action: 'pm51-providers-add-account', data };
    }
  }

  /* Every service is in exactly one counter, so the counters add up to the list's own count (A2 B-1: a service that
     is off was in none of them). */
  function stats() {
    const ready = all().filter(p => plain(p) === 'Ready').length;
    const attention = all().filter(p => /^Needs/.test(plain(p))).length;
    const notSet = all().filter(p => ['Not set up', 'Not installed'].includes(plain(p))).length;
    const off = all().filter(p => plain(p) === 'Off').length;
    return PM51.stats([
      { label: 'Ready', value: ready, tone: 'ready', help: 'Signed in with models available' },
      { label: 'Needs attention', value: attention, tone: attention ? 'attention' : undefined, help: 'A sign-in, a seat or a model to sort out' },
      { label: 'Not set up', value: notSet, help: 'Available whenever you want them' },
      { label: 'Off', value: off, help: 'Turned off; nothing is sent to them' }
    ]);
  }
  /* One line of whole-list actions under the summary: each is a real inventory action, drawn where it is used. */
  function toolbar() {
    /* Refine: there were two "Check every service": this button, which opened a general preview, and a link at the foot
       of the page, which opened the check itself (services listed, ready, needing a step, free routes, keychain). One
       is left, here, and it opens the check. It is still the inventory's action row (data-setting-id). */
    return `<div class="o55-toolbar o55-providers-tools"><span class="o55-bound" data-setting-id="ai.usage.provider-health">${PM51.btn({ label: 'Check every service', icon: 'test', small: true, action: 'pm51-providers-diagnostics' })}</span>${PM51.bound.action('ai.usage.refresh-models', { label: 'Refresh model lists', icon: 'refresh' })}${PM51.bound.action('system.advanced.binary-rescan', { label: 'Find installed apps again', icon: 'search' })}</div>`;
  }

  /* Readiness is four separate truths. When all four hold it is one calm line; otherwise the steps, with the next one
     carrying the only action. */
  function readiness(p) {
    const r = p.readiness || {};
    const cli = p.kind === 'CLI', server = p.kind === 'Server', free = p.id === 'free-models', url = p.kind === 'URL';
    const off = p.status === 'disabled';
    const acc = defaultAccount(p), active = activeAccounts(p);
    const can = !off && r.installed && (r.signedIn || (url && p.address));
    const check = PM51.btn({ label: 'Check connection', icon: 'test', small: true, action: 'pm51-providers-check', data: { provider: p.id }, disabled: !can, reason: off ? 'Turn the service on first.' : !r.installed ? (cli ? 'Install it first.' : 'Set it up first.') : url ? 'Enter the address first.' : 'Sign in first.' });
    if (free) {
      return PM51.section({ title: 'Status', help: `${routesOn()} of ${routes().length} free routes are on. Checked ${p.lastCheck || 'not yet'}.`, action: check });
    }
    const allDone = !off && r.installed && r.signedIn && r.accountChosen && r.modelsReady;
    if (allDone) {
      const chips = [
        cli ? `Installed ${p.version || ''}`.trim() : server ? 'Server reachable' : 'Nothing to install',
        url ? `Reaches ${p.address || 'the endpoint'}` : `Signed in${acc ? ' as ' + acc.identity : ''}`,
        url ? 'No account needed' : `${countText(active.length, 'account')} in use`,
        `${countText(enabledModels(p).length, 'model')} ready`
      ];
      return `<div class="o55-ready-strip" role="list">${chips.map(c => `<span class="o55-ready-chip" role="listitem">${icon('check')}<span>${h(c)}</span></span>`).join('')}<span class="o55-ready-end"><span class="o55-ready-when">Checked ${h(p.lastCheck || 'not yet')}</span>${check}</span></div>`;
    }
    const next = off ? null : !r.installed ? 'install' : !r.signedIn ? 'signin' : !r.accountChosen ? 'account' : !r.modelsReady ? 'models' : null;
    const signInWays = (p.signIn || []).map(s => s[1]);
    /* an installed program whose version is not known yet (found by onboarding or by a sign-in) says only that it is
       installed, as the ready chip does (A2 B-4: "Version is installed") */
    const installDesc = cli ? (r.installed ? (p.version ? `Version ${p.version} is installed on your server.` : 'Installed on your server.') : 'Puppet Master installs it on your server, only from the official provider, and only when you choose Install.')
      : server ? (r.installed ? 'A server is reachable.' : 'Let Puppet Master run one, or use a server you already run.')
      : 'Nothing to install.';
    const signInDesc = url ? (r.signedIn ? `Reaches ${p.address || 'the endpoint'}.` : 'Enter the address of the model server on your network.')
      : r.signedIn ? `Signed in${acc ? ' as ' + acc.identity : ''}.`
      : keyOnly(p) ? `Paste a key from the provider's website. It is kept in ${keychainHome()}.`
      : signInWays.length > 1 ? `${signInWays.slice(0, -1).join(', ')}, or ${signInWays.slice(-1)[0].toLowerCase()}.` : `${signInWays[0] || 'Sign in'}.`;
    const accountDesc = url ? 'No account needed.'
      : r.accountChosen && acc ? `${acc.nickname} is used first.${active.length > 1 ? ' The others take over when it runs out.' : ''}`
      : (p.accounts || []).length ? 'Turn on an account below, or sign in to one again.'
      : 'Appears once you sign in. You can add more accounts later.';
    const modelsDesc = r.modelsReady ? `${countText(enabledModels(p).length, 'model')} ready.`
      : p.id === 'github-copilot' ? 'This GitHub account has no Copilot seat, so no models can run.'
      : r.signedIn && (p.models || []).length ? 'Turn on at least one model in an account below.'
      : url ? 'Puppet Master asks the server which models it has.'
      : 'Appear by themselves after you sign in.';
    const steps = [
      cli || server ? { title: cli ? 'Install' : 'Server', desc: installDesc, done: !!r.installed, status: next === 'install' ? 'Next' : '', tone: 'info' } : null,
      { title: url ? 'Address' : keyOnly(p) ? 'API key' : 'Sign in', desc: signInDesc, done: !!r.signedIn, status: next === 'signin' ? 'Next' : '', tone: 'info' },
      url ? null : { title: 'Account in use', desc: accountDesc, done: !!r.accountChosen, status: next === 'account' ? 'Next' : '', tone: 'info' },
      { title: 'Models', desc: modelsDesc, done: !!r.modelsReady, status: next === 'models' ? 'Next' : '', tone: 'info' }
    ].filter(Boolean);
    return PM51.section({
      title: off ? 'This service is off' : 'Getting it ready', help: off ? 'Nothing is sent to it. Its accounts and choices are kept.' : `${steps.length === 4 ? 'Four' : 'Three'} separate checks. Each one turns green by itself; the button at the top does the next step.`, action: off || !can ? undefined : check,
      body: off ? '' : PM51.steps(steps.map(s => s.done ? Object.assign({}, s, { status: '', tone: undefined }) : s))
    });
  }

  /* "Claude plan, not the Anthropic API": the billing sibling, one click away. */
  function pairLine(p) {
    if (!p.pairNote) return '';
    const sib = p.pair && find(p.pair);
    const go = sib ? `<button type="button" class="o55-textbtn" data-action="pm51-providers-open" data-provider="${a(sib.id)}"><span>${h(sib.bill === 'use' ? 'Paying by use instead? ' : 'Have the plan instead? ')}${h(sib.name)}</span>${icon('arrowRight')}</button>` : '';
    return `<div class="o55-pair">${icon('info')}<span class="o55-pair-text">${h(p.pairNote)}</span>${go}</div>`;
  }

  /* ---------- accounts ------------------------------------------------------ */
  function accStatus(acc) {
    if (!acc.active) return ['Needs sign-in', 'attention'];
    if (acc.enabled === false) return ['Not in use', 'off'];
    if (seatless(acc)) return ['Needs a seat', 'attention'];
    if (limitHit(acc)) return ['Limit reached', 'blocked'];
    const health = String(acc.health || '').trim();
    if (health && !/^(healthy|ready|ok)$/i.test(health)) return [health, 'attention'];
    return ['Ready', 'ready'];
  }
  function accNote(acc, label) {
    const health = String(acc.health || '').trim();
    if (!health || /^(healthy|ready|ok)$/i.test(health) || health.toLowerCase() === String(label).toLowerCase()) return '';
    return health;
  }
  function metersFor(p, acc) {
    const keys = windowKeys(p), w = usage(acc).windows || {};
    const present = keys.filter(k => w[k] && typeof w[k] === 'object' && w[k].pct != null);
    if (present.length) return present.map(k => PM51.meter({ label: windowLabel(p, k), pct: w[k].pct, reset: w[k].reset || '' })).join('');
    const text = usage(acc).text || (keys.length ? 'Usage not reported yet' : 'Usage appears after sign-in');
    return `<span class="pm51-acc-usage">${h(text)}</span>`;
  }
  function moveBtn(p, acc, dir, disabled, reason) {
    const label = dir < 0 ? 'Move up' : 'Move down';
    /* arrows of their own, never chevrons: the accordion right beside these buttons expands with a chevron, and
       two of the three chevrons moving the order while the third expanded read as one control doing two things
       (FO-125); the arrows are the shell's arrowRight turned, as the glyph registry defines arrow-up/-down */
    return `<button type="button" class="icon-btn pm51-icon-btn" data-action="pm51-providers-account-move" data-provider="${a(p.id)}" data-account="${a(acc.id)}" data-dir="${dir}" aria-label="${a(label)}" data-pm-hover-label="${a(label)}"${disabled ? ` aria-disabled="true" data-disabled-reason="${a(reason)}" data-pm-hover-detail="${a(reason)}"` : ''}>${icon(dir < 0 ? 'arrowUp' : 'arrowDown')}</button>`;
  }
  function priorityControls(p, acc, i, n) {
    if (n < 2) return '';
    return `<span class="pm51-providers-order">${moveBtn(p, acc, -1, i === 0, 'Already first')}${moveBtn(p, acc, 1, i === n - 1, 'Already last')}</span>`;
  }
  const accountReady = (p, acc) => p.status !== 'disabled' && !!(p.readiness || {}).installed && inUse(acc) && !seatless(acc);
  function modelWaitFor(p, acc) {
    if (p.status === 'disabled') return 'Turn the service on first';
    if (!(p.readiness || {}).installed) return p.kind === 'CLI' ? 'After install' : 'After setup';
    if (!acc.active) return 'After sign-in';
    if (acc.enabled === false) return 'Turn the account on first';
    if (seatless(acc)) return 'Needs a seat';
    return 'After setup';
  }
  function modelsBody(p, acc) {
    const catalog = p.models || [];
    const data = { provider: p.id, account: acc.id };
    if (!catalog.length) return PM51.note((p.readiness || {}).installed ? 'Models appear here after sign-in.' : 'Models appear here after you install and sign in.');
    if (!accountReady(p, acc)) return `<div class="pm51-row-value is-muted o55-acc-wait">${h(modelWaitFor(p, acc))}</div>`;
    const on = accEnabled(p, acc);
    const rows = [{ label: 'Default model', help: 'Used unless a chat or a job picks another.', control: on.length ? PM51.dropdown(acc.defaultModel, on.map(m => [m.id, m.name]), { action: 'pm51-providers-account-model-default', data, label: 'Default model' }) : muted('Turn on a model first') }];
    catalog.forEach(m => {
      const am = accModel(acc, m.id);
      rows.push({
        id: m.id, data: { provider: p.id, account: acc.id, model: m.id },
        label: m.name, help: `${planText(m)}${m.context && m.context !== 'N/A' && m.context !== 'Unknown' ? ' · ' + m.context + ' context' : ''}`,
        control: am ? PM51.toggle(!!am.enabled, { action: 'pm51-providers-account-model', data: { provider: p.id, account: acc.id, model: m.id }, label: m.name }) : muted('Not on this account')
      });
    });
    return PM51.rows(rows);
  }
  const group = (title, body, help) => body ? `<div class="o55-acc-group"><div class="o55-acc-group-head"><h4>${h(title)}</h4>${help ? `<p>${h(help)}</p>` : ''}</div>${body}</div>` : '';
  /* The key line: the only place a service's key is changed, and the home of its inventory row. */
  function keyLine(p, acc) {
    const id = accKeySetting(p, acc);
    return `<div class="setting-row o55-row o55-scoped o55-keyrow"${id ? ` data-setting-id="${a(id)}"` : ''}>
      <div class="setting-copy"><div class="setting-label">API key</div><div class="setting-description">Kept in ${h(keychainHome())}. Never shown again.</div></div>
      <div class="setting-control"><span class="o55-key is-saved"><span class="o55-key-state">${icon('lock')}<span>Saved</span></span><button type="button" class="btn small" data-action="pm51-providers-apikey" data-provider="${a(p.id)}" data-account="${a(acc.id)}">${icon('refresh')}<span>Replace key</span></button></span></div>
      ${id ? `<button type="button" class="icon-btn details-btn o55-about" data-action="setting-details" data-setting="${a(id)}" aria-label="About the API key">${icon('help')}</button>` : '<span></span>'}
    </div>`;
  }
  function plainRow(label, help, control, cls) {
    return `<div class="setting-row o55-row o55-scoped${cls ? ' ' + cls : ''}"><div class="setting-copy"><div class="setting-label">${h(label)}</div>${help ? `<div class="setting-description">${h(help)}</div>` : ''}</div><div class="setting-control">${control}</div><span></span></div>`;
  }
  function accountBody(p, acc) {
    const data = { provider: p.id, account: acc.id };
    const v = id => PM51.scopedValue(acc, id);
    const opt = { scope: ACC, data };
    const key = isKeyAccount(p, acc);
    const about = [
      PM51.scoped.row('ai.accounts.account-name', acc.nickname, Object.assign({}, opt, { label: 'Nickname', help: 'Only the name shown in Puppet Master.', noChanged: true })),
      PM51.scoped.row('ai.accounts.account-enabled', acc.enabled !== false, Object.assign({}, opt, { label: 'Use this account', help: 'Off keeps it signed in and saved, but work skips it.' })),
      p.id === 'claude-code' ? PM51.scoped.row('ai.accounts.claude-login-method', v('ai.accounts.claude-login-method'), Object.assign({}, opt, { label: 'How it signs in', help: 'Choosing another way opens that sign-in.' })) : '',
      p.id === 'openai-codex' ? PM51.scoped.row('ai.accounts.codex-auth-family', v('ai.accounts.codex-auth-family'), Object.assign({}, opt, { label: 'Kind of account', help: 'Set when the account was added. Add another account for the other kind.', control: `<span class="o55-readout">${PM51.status(PM51.valueLabel('ai.accounts.codex-auth-family', v('ai.accounts.codex-auth-family')), 'info')}</span>` })) : '',
      p.regions ? plainRow('Region', 'Where this plan was bought.', PM51.dropdown(acc.region || p.regions[0], p.regions, { action: 'pm51-providers-account-region', data, label: 'Region' })) : '',
      p.gcp ? PM51.scoped.row('ai.accounts.gcp-project-id', v('ai.accounts.gcp-project-id'), Object.assign({}, opt, { label: 'Google Cloud project', help: 'The project that is billed and whose quota applies.' })) : '',
      key ? keyLine(p, acc) : '',
      PM51.scoped.row('ai.accounts.account-roles', v('ai.accounts.account-roles'), Object.assign({}, opt, { label: 'Jobs it may do', help: 'None picked means any job. Keep a costly account off routine work.' })),
      PM51.scoped.row('ai.accounts.billing-entity', v('ai.accounts.billing-entity'), Object.assign({}, opt, { label: 'Who is billed', help: 'Costs on the Usage page are grouped by this.' })),
      /* The shared picker uses this account's models and the inventory's own inherit choice. */
      PM51.scoped.row(ACCOUNT_MODEL, v(ACCOUNT_MODEL), Object.assign({}, opt, { label: 'Default model for this account', help: 'For runs you send to this account yourself, when nothing earlier names a model.',
        control: PM51.modelSelect(ACCOUNT_MODEL, v(ACCOUNT_MODEL), { action: 'pm51-scoped-select', data: { scope: ACC, ...data }, label: 'Default model for this account', depthKey: `${ACCOUNT_MODEL}|${p.id}|${acc.id}` }) }))
    ];
    const low = PM51.scoped.fields([
      accountPolicyField(p, acc, 'ai.accounts.hard-switch-level', 'Switch when this much is left', accountLevelControl(p, acc)),
      PM51.scoped.field('ai.accounts.switch-mode-override', v('ai.accounts.switch-mode-override'), Object.assign({}, opt, { label: 'Sharing work with other accounts' })),
      PM51.scoped.field('ai.accounts.cooldown-policy', v('ai.accounts.cooldown-policy'), Object.assign({}, opt, { label: 'Rest after a rate limit' })),
      PM51.scoped.field('ai.accounts.retry-budget', v('ai.accounts.retry-budget'), Object.assign({}, opt, { label: 'Retries before it rests' }))
    ]);
    const tech = PM51.scoped.fields([
      PM51.scoped.field('ai.accounts.auth-family', v('ai.accounts.auth-family'), Object.assign({}, opt, { label: 'Account type' })),
      PM51.scoped.field('ai.accounts.quota-profile', v('ai.accounts.quota-profile'), Object.assign({}, opt, { label: 'Quota profile' })),
      key ? PM51.scoped.field('ai.accounts.credential-storage', v('ai.accounts.credential-storage'), Object.assign({}, opt, { label: 'Where the key is kept' })) : '',
      key ? PM51.scoped.field('ai.accounts.auth-surface', v('ai.accounts.auth-surface'), Object.assign({}, opt, { label: 'How the key is sent' })) : ''
    ]);
    const actions = '<div class="pm51-providers-acc-actions">'
      + (inUse(acc) ? `<span class="o55-bound" data-setting-id="ai.accounts.set-preferred-account">${PM51.btn({ label: 'Use for the next run', icon: 'pin', small: true, action: 'pm51-providers-account-next', data })}</span>` : '')
      + PM51.btn({ label: acc.active ? 'Sign out' : 'Sign in again', icon: acc.active ? 'lock' : 'user', small: true, action: acc.active ? 'pm51-providers-account-signout' : 'pm51-providers-account-signin', data })
      + PM51.btn({ label: 'Remove', icon: 'trash', small: true, danger: true, action: 'pm51-providers-account-remove', data })
      + '</div>';
    return group('Models on this account', modelsBody(p, acc))
      + group('This account', PM51.scoped.rows(about))
      /* the line right above the switch level names the account, so a landing from the Usage page says whose level it is
         while the account's header is far above it (D43 review: about 890 px of the account sits between them) */
      + group('When it runs low', low, `Only for ${acc.nickname}. Its service's rules are under This service; the shared ones under Limits & switching.`)
      + group('For experts', tech)
      + actions;
  }
  function accountItem(p, acc, i, n) {
    const [label, toneName] = accStatus(acc);
    const first = usedFirst(p);
    return {
      id: accKey(p, acc), badge: PM51.order(i + 1),
      title: acc.nickname, tag: first && first.id === acc.id ? PM51.tag('Used first') : '',
      meta: `${acc.identity} · ${acc.method}${acc.region && p.regions ? ' · ' + acc.region : ''}`,
      note: accNote(acc, label),
      status: PM51.status(label, toneName),
      meters: metersFor(p, acc),
      controls: priorityControls(p, acc, i, n),
      body: accountBody(p, acc),
      data: { account: acc.id }
    };
  }
  function accountsSection(p) {
    if (p.id === 'free-models' || p.kind === 'URL') return '';
    const data = { provider: p.id };
    const accs = orderedAccounts(p);
    const items = accs.map((acc, i) => accountItem(p, acc, i, accs.length));
    if (!items.length && p.kind === 'Server') return '';
    /* The service's key row lives on its key: in the key account, else on "add a key" (a plan that also takes a
       key), else on the empty note under the header's Enter API Key. */
    const needKeyHome = !!p.key && !accs.some(acc => accKeySetting(p, acc));
    const keyButton = needKeyHome && items.length && keyWays(p).length
      ? `<div class="o55-empty-key" data-setting-id="${a(p.key)}">${PM51.btn({ label: keyWays(p)[0][1], icon: 'key', small: true, action: 'pm51-providers-apikey', data })}<span class="o55-empty-key-text">A separate account with its own bill. The key is kept in ${h(keychainHome())} and never shown again.</span></div>` : '';
    const note = PM51.note(p.readiness.installed ? (keyOnly(p) ? 'No accounts yet. Enter API Key at the top adds the first one.' : 'No accounts yet. Signing in adds the first one.') : 'Accounts appear here after you install and sign in.');
    const body = items.length ? PM51.home('ai.accounts.account-priority', PM51.accordion(items, { cls: 'pm51-providers-acc' })) + keyButton : (needKeyHome ? PM51.home(p.key, note) : note);
    const help = items.length > 1 ? 'Tried from the top. When the first runs out, the next one takes over. Use the arrows to change the order.' : items.length === 1 ? 'Add another account to keep working when this one runs out.' : undefined;
    return PM51.section({ title: 'Accounts', help, action: items.length && p.signIn && p.signIn.length ? { label: 'Add account', icon: 'plus', small: true, action: 'pm51-providers-add-account', data } : undefined, body });
  }

  /* ---------- this service -------------------------------------------------- */
  function runsOutChoices(p) {
    if (p.id === 'free-models') return ['next-route', 'ask'];
    return ['next-account', 'next-service', 'ask'].concat(p.overage ? ['overage'] : []);
  }
  function serviceSection(p) {
    const data = { provider: p.id };
    const routing = routingOf(p);
    const choices = runsOutChoices(p);
    const cur = choices.includes(routing.exhaustion) ? routing.exhaustion : choices[0];
    const auto = autoOf(p);
    const rows = [
      p.id === 'opencode' ? PM51.bound.row('ai.accounts.opencode-enable', { label: 'Use OpenCode', help: 'Off hides its servers and models.' })
        : PM51.scoped.row('ai.models.provider-enabled', p.status !== 'disabled', { scope: SVC, data, label: 'Use this service', help: 'Off sends it nothing new. Accounts and choices are kept.' }),
      p.id === 'github-copilot' ? plainRow('Copilot plan', 'Separate from the GitHub account you use for your code.', PM51.dropdown(p.entitlement || 'Individual', ['Individual', 'Organization', 'Enterprise'], { action: 'pm51-providers-entitlement', data, label: 'Copilot plan' })) : '',
      plainRow('When it runs out', (RUNS_OUT[cur] || [])[1] + (!auto && cur === 'next-account' ? ' Automatic switching is off for this service, so work stops and asks.' : ''), PM51.dropdown(cur, choices.map(c => ({ value: c, label: RUNS_OUT[c][0], meta: RUNS_OUT[c][1] })), { action: 'pm51-providers-exhaustion', data, label: 'When it runs out' })),
      /* Refine: its switching rules are on Limits & switching, on this service's line (they were here as well) */
      p.id === 'free-models' ? PM51.bound.row('ai.usage.free-models-auto-apply', { label: 'Add newly free models by themselves', help: 'The list follows the community free-coding-models list.' }) : ''
    ];
    return PM51.section({ title: 'This service', body: PM51.scoped.rows(rows) });
  }

  /* ---------- auto-switch, per service (Jared 2026-10-09: "Auto-Switch settings needs to be per provider") ----------
     Four inventory rows carry a service scope: switch by themselves (ai.accounts.multi-account-switching), the switch
     level (hard-switch-level) and the warn level (soft-warning-level), both stored as % LEFT, and the rest after a rate
     limit (cooldown-policy). A service's own value lives in p.props[id]; a service without one follows the shared value
     (the row under Limits & switching > Moving between accounts). Every threshold resolves through one ladder (USG-1,
     Jared 2026-10-10): the shared value < the project < the service's own value < an account's own value, the most
     specific set value winning; an account's own switch level is ai.accounts.hard-switch-level at scope account
     (acc.props[id], inside the account), and the retired ai.accounts.account-threshold-override is carried there once
     at load (migrateAccount). As in the AI Account Center, the choices show only for a service with two or more accounts; otherwise one quiet
     line says auto-switch is off until a second account is signed in. The same values are drawn three times and are one
     value: in each service's "This service" section, in the "Auto-switch policies" overview under Limits & switching,
     and on that service's plate on the Usage page (which writes through PM51.providerPolicy below, never a copy). */
  const POLICY_IDS = ['ai.accounts.multi-account-switching', 'ai.accounts.hard-switch-level', 'ai.accounts.soft-warning-level', 'ai.accounts.cooldown-policy'];
  const SWITCH_LEFT = [5, 10, 15, 20, 25, 30], WARN_LEFT = [10, 15, 20, 25, 30, 40, 50];
  const COOLDOWNS = [['5 min', 'Five minutes'], ['15 min', 'A quarter of an hour'], ['30 min', 'Half an hour'], ['60 min', 'An hour']];
  const canSwitch = p => !!p && p.id !== 'free-models' && p.kind !== 'URL' && p.kind !== 'Server';
  const multiAccount = p => canSwitch(p) && (p.accounts || []).length > 1;
  const ownPolicy = (p, id) => { const props = p && p.props; if (!props || !Object.prototype.hasOwnProperty.call(props, id)) return undefined; const v = props[id]; return v === null || v === '' ? undefined : v; };
  const policyOf = (p, id) => { const v = ownPolicy(p, id); return v === undefined ? PM51.value(id) : v; };
  const isOn = v => v !== false && v !== 'off' && v !== 'false' && v != null;
  const autoOf = p => isOn(policyOf(p, 'ai.accounts.multi-account-switching'));
  const pctLeft = v => { const n = Number(v); return Number.isFinite(n) ? n : null; };
  const SW_ID = 'ai.accounts.hard-switch-level', WARN_ID = 'ai.accounts.soft-warning-level';
  const accOwn = (acc, id) => { const props = acc && acc.props; if (!props || !Object.prototype.hasOwnProperty.call(props, id)) return undefined; const v = props[id]; return v === null || v === '' ? undefined : v; };
  /* The accounts of a service whose level `id` follows the service while they set the other level themselves (USG-1,
     item 2 follow-up 2026-10-15): a service's warn level, and the shared warn level through every service that follows
     it, is held against the own switch levels of the accounts that follow it, and a switch level against their own
     warn levels; the account's own value never moves. -> [{ acc, n: its own other level (% left) }] */
  const accFollowers = (p, id) => (canSwitch(p) ? p.accounts || [] : []).map(acc => ({ acc, n: accOwn(acc, id) === undefined ? pctLeft(accOwn(acc, id === SW_ID ? WARN_ID : SW_ID)) : null })).filter(x => x.n !== null);
  /* why a level n of `id` cannot be picked because it crosses the own other levels of the things that follow it ('' when
     it does not): list [{ name, on: the account's service when the level is the shared one, n }], each named; whose says
     what they follow ("Claude's warn level", "this shared level") */
  /* max (optional): name at most that many and count the rest ("… and 2 more"), for a toast that must show whole */
  function accCrossing(list, id, n, whose, max) {
    const isSw = id === SW_ID, hit = list.filter(x => isSw ? n >= x.n : n <= x.n).sort((x, y) => isSw ? x.n - y.n : y.n - x.n);
    if (!hit.length) return '';
    const kind = isSw ? 'warn' : 'switch', verb = isSw ? 'At or past' : 'At or before', on = x => x.on ? ` on ${x.on}` : '';
    if (hit.length === 1) return `${verb} ${hit[0].name}'s own ${kind} level${on(hit[0])} (${100 - hit[0].n}% used), and it follows ${whose}.`;
    const names = hit.map(x => `${x.name}${on(x)} (${100 - x.n}% used)`);
    if (max && hit.length > max) return `${verb} the own ${kind} levels of ${names.slice(0, max).join(', ')} and ${hit.length - max} more, which follow ${whose}.`;
    const last = names.pop();
    return `${verb} the own ${kind} levels of ${names.join(', ')} and ${last}, which follow ${whose}.`;
  }
  const leftText = v => { const n = pctLeft(v); return n === null ? String(v || '') : `${n}% left · ${100 - n}% used`; };
  const usedText = v => { const n = pctLeft(v); return n === null ? String(v || '') : `${100 - n}% used`; };
  const cooldownText = v => { const c = COOLDOWNS.find(x => x[0] === v); return c ? c[0].replace('min', 'minutes').replace('60 minutes', 'an hour') : (v || 'provider defaults'); };
  const hasOwnPolicy = p => POLICY_IDS.some(id => ownPolicy(p, id) !== undefined);
  /* the shared value a service falls back to, in words */
  const sharedText = id => id === 'ai.accounts.multi-account-switching' ? (isOn(PM51.value(id)) ? 'on' : 'off') : id === 'ai.accounts.cooldown-policy' ? cooldownText(PM51.value(id)) : usedText(PM51.value(id));
  /* why level v of `id` cannot be picked for service p ('' when it can): the switch level stays under the service's warn
     level, as on the Usage page (one bound value, one rule): a switch choice at or above the service's warn level, or a
     warn choice at or below its switch level, is shown but cannot be picked, and says why (item 2 review: Settings let
     Codex switch and warn at the same 90%); and below it the accounts that set the other level themselves and follow
     this one keep theirs (item 2 follow-up 2026-10-15: lowering Claude's warn level past Lab's own switch level was
     stored). The service's dropdowns and the Usage page's level menu and stepper (providerPolicy.block) ask the same. */
  function levelBlock(p, id, v) {
    const n = pctLeft(v), isSw = id === SW_ID, isWarn = id === WARN_ID; if (n === null || (!isSw && !isWarn)) return '';
    const warnN = pctLeft(policyOf(p, WARN_ID)), swN = pctLeft(policyOf(p, SW_ID));
    if (isSw && warnN !== null && n >= warnN) return `At or past ${p.name}'s warn level (${100 - warnN}% used). Lower the warn level first.`;
    if (isWarn && swN !== null && n <= swN) return `At or before ${p.name}'s switch level (${100 - swN}% used). Raise the switch level first.`;
    const followers = accFollowers(p, id);
    return followers.length ? accCrossing(followers.map(x => ({ name: x.acc.nickname, n: x.n })), id, n, `${p.name}'s ${isSw ? 'switch' : 'warn'} level`) : '';
  }
  /* a level dropdown: the first choice follows the shared value; a service value off the list keeps its own entry */
  function levelControl(p, id, list, label) {
    const own = ownPolicy(p, id), shared = PM51.value(id), cool = id === 'ai.accounts.cooldown-policy';
    /* a crossing level is shown but cannot be picked, and says why (levelBlock) */
    const block = v => levelBlock(p, id, v);
    /* the shared choice and every level say their level in a few words, so neither the closed dropdown nor the open list
       cuts them (item 2 review: "Shared · provider def…" in Retro, the notes cut to "M…"); where it comes from is said
       in the field's About hover */
    const sharedN = pctLeft(shared);
    const opts = [{ value: '', label: `Shared · ${cool ? (COOLDOWNS.some(x => x[0] === shared) ? cooldownText(shared) : 'default') : sharedN === null ? String(shared || '') : `${sharedN}% left`}`,
      meta: !cool && sharedN !== null ? `${100 - sharedN}% used` : '' }];
    if (!cool && own !== undefined && block(shared)) { opts[0].disabled = true; opts[0].reason = block(shared); opts[0].why = true; }
    if (cool) COOLDOWNS.forEach(([v]) => opts.push({ value: v, label: cooldownText(v) }));
    else {
      const vals = list.slice(); const n = pctLeft(own); if (n !== null && !vals.includes(n)) { vals.push(n); vals.sort((x, y) => x - y); }
      vals.forEach(v => { const why = String(v) === String(own) ? '' : block(v); opts.push(Object.assign({ value: String(v), label: leftText(v) }, why ? { disabled: true, reason: why, why: true } : {})); });
    }
    if (own !== undefined && !opts.some(o => o.value === String(own))) opts.push({ value: String(own), label: String(own) });
    /* the open list is 264 px wide, so the shared choice keeps its % used beside it (the closed field keeps its own width:
       61-providers.css) */
    return PM51.dropdown(own === undefined ? '' : String(own), opts, { action: 'pm51-scoped-select', data: { scope: SVC, setting: id, provider: p.id }, label: `${label} for ${p.name}`, width: 264 });
  }
  /* a compact field (the account's "When it runs low" layout); "changed" here means the service has its own value */
  function policyField(p, id, label, control) {
    const own = ownPolicy(p, id) !== undefined;
    return `<div class="o55-field o55-policy-field${own ? ' is-changed is-own' : ''}" data-setting-id="${a(id)}" data-provider="${a(p.id)}"><div class="o55-field-head"><span class="o55-field-label">${h(label)}</span><button type="button" class="icon-btn details-btn o55-about" data-action="setting-details" data-setting="${a(id)}" aria-label="${a('About ' + label)}" data-pm-hover-label="${a('About ' + label)}" data-pm-hover-detail="${a(own ? `${p.name} has its own value. The shared one is ${sharedText(id)} (Limits & switching › Moving between accounts).` : `${p.name} follows the shared value: ${sharedText(id)}, set under Limits & switching › Moving between accounts.`)}">${icon('help')}</button></div>${control}</div>`;
  }
  function policyHelp(p) {
    const own = ownPolicy(p, 'ai.accounts.multi-account-switching') !== undefined, on = autoOf(p);
    const at = usedText(policyOf(p, 'ai.accounts.hard-switch-level'));
    return `${on ? `When an account reaches ${at}, the next one with room carries on, once the current task ends.` : 'Off: an account that runs low stays in use until you switch.'} ${own ? `On or off is ${p.name}'s own choice; the shared setting is ${sharedText('ai.accounts.multi-account-switching')}.` : 'On or off follows the shared setting.'}`;
  }
  function policyRows(p) {
    if (!canSwitch(p)) return '';
    const data = { provider: p.id };
    if (!multiAccount(p)) return `<div class="setting-row o55-row o55-scoped o55-policy-off" data-setting-id="ai.accounts.multi-account-switching" data-provider="${a(p.id)}"><div class="setting-copy"><div class="setting-label">Switch accounts by themselves</div><div class="setting-description">Auto-switch is off until a second account is signed in.</div></div><div class="setting-control"></div><span></span></div>`;
    const toggle = PM51.scoped.row('ai.accounts.multi-account-switching', autoOf(p), { scope: SVC, data, label: 'Switch accounts by themselves', help: policyHelp(p), noChanged: true });
    const fields = PM51.scoped.fields([
      policyField(p, 'ai.accounts.hard-switch-level', 'Switch when this much is left', levelControl(p, 'ai.accounts.hard-switch-level', SWITCH_LEFT, 'Switch when this much is left')),
      policyField(p, 'ai.accounts.soft-warning-level', 'Warn when this much is left', levelControl(p, 'ai.accounts.soft-warning-level', WARN_LEFT, 'Warn when this much is left')),
      policyField(p, 'ai.accounts.cooldown-policy', 'Rest after a rate limit', levelControl(p, 'ai.accounts.cooldown-policy', [], 'Rest after a rate limit'))
    ]);
    const reset = hasOwnPolicy(p) ? `<div class="o55-inline-actions o55-policy-reset">${PM51.btn({ label: 'Use the shared settings', icon: 'refresh', small: true, action: 'pm51-providers-policy-shared', data })}</div>` : '';
    return toggle + `<div class="o55-policy-fields" data-provider="${a(p.id)}">${fields}${reset}</div>`;
  }
  /* Limits & switching: every service with two or more accounts on one line, the same bound values */
  function policiesSection() {
    const list = all().filter(multiAccount), single = all().filter(p => canSwitch(p) && (p.accounts || []).length === 1);
    const rows = list.map(p => {
      const data = { scope: SVC, setting: 'ai.accounts.multi-account-switching', provider: p.id };
      const at = usedText(policyOf(p, 'ai.accounts.hard-switch-level')), warn = usedText(policyOf(p, 'ai.accounts.soft-warning-level'));
      const own = POLICY_IDS.filter(id => ownPolicy(p, id) !== undefined);
      const desc = `${autoOf(p) ? `Switches at ${at}` : 'Off'} · warns at ${warn} · ${own.length ? 'its own setting' : 'shared setting'} · ${(p.accounts || []).length} accounts`;
      /* Refine: a service's own switching rules had two homes: this line (the switch and one level, with an arrow that
         only opened the service) and "This service" under Services (the switch again and three levels). They live here
         only now, all on the service's line: on or off, when to switch, when to warn, how long to rest. */
      const reset = own.length ? PM51.link({ label: 'Use shared', action: 'pm51-providers-policy-shared', data: { provider: p.id }, cls: 'rf-policy-reset' }) : '';
      return `<div class="setting-row o55-row o55-scoped o55-policy-row rf-policy-row${own.length ? ' is-own' : ''}" data-setting-id="ai.accounts.multi-account-switching" data-provider="${a(p.id)}">
        <div class="setting-copy"><div class="setting-label">${h(p.name)}${reset}</div><div class="setting-description">${h(desc)}</div></div>
        <div class="setting-control o55-policy-ctl">${PM51.toggle(autoOf(p), { action: 'pm51-scoped-toggle', data, label: `Auto-switch for ${p.name}` })}${levelControl(p, 'ai.accounts.hard-switch-level', SWITCH_LEFT, 'Switch when this much is left')}${levelControl(p, 'ai.accounts.soft-warning-level', WARN_LEFT, 'Warn when this much is left')}${levelControl(p, 'ai.accounts.cooldown-policy', [], 'Rest after a rate limit')}</div>
        <span></span>
      </div>`;
    });
    /* Refine 3: the headings are a row of the same list, so each one sits over its own control whatever the width */
    const head = '<div class="setting-row o55-row rf-policy-row rf-policy-headrow" aria-hidden="true"><div class="setting-copy"></div><div class="setting-control o55-policy-ctl"><span class="rf-policy-h">On</span><span class="rf-policy-h">Switch at</span><span class="rf-policy-h">Warn at</span><span class="rf-policy-h">Rest after a limit</span></div><span></span></div>';
    const quiet = single.length ? `<p class="o55-quiet-line o55-policy-quiet">${h(single.map(p => p.name).join(', '))}: one account each. Auto-switch is off until a second account is signed in.</p>` : '';
    const body = (rows.length ? `<div class="setting-list o55-bound-rows o55-policies">${head}${rows.join('')}</div>` : PM51.note('No service has two accounts yet. Auto-switch starts once a second account is signed in.')) + quiet;
    return PM51.section({ title: 'Each service', help: 'Each service with two or more accounts switches on its own terms. One without its own choice follows the shared setting below.', body, id: 'o55-auto-switch-policies' });
  }
  /* The switch level always stays below the warn level (MA-073, Settings_System section 8), held here at the owner's
     write point as well as in the choices, so a write that does not come from a choice (the Usage page's transaction, a
     host write, a script) cannot cross them either (polish pass). The level being written moves to the nearest choice on
     its own list that keeps the order, and the other level never moves: lowering a warn level to or below the switch
     level stores the lowest warn choice above the switch level; raising a switch level to or past the warn level stores
     the highest switch choice below it. A write that leaves no such choice (or a return to the shared value that would
     cross) is refused and nothing changes. The shared levels are held against every service that follows them, and
     every level against the accounts that follow it (item 2 follow-up 2026-10-15): a service's or the shared warn write
     is held above the own switch level of each account whose warn level follows it, a switch write below the own warn
     level of each account whose switch level follows it, and the accounts' own values never move.
     changes: [{ id, value }] for one service p (null: the shared values); -> the changes as they will be stored, or null;
     a refusal leaves its reason in holdWhy, naming the pair that would cross (an account first) */
  let holdWhy = '';
  const GENERIC_WHY = 'The switch level has to stay below the warn level.';
  /* the pair x {sw, warn, name, acc, on, oSw, oWarn} that crosses, in words */
  function pairWhy(x) {
    const sw = `${100 - x.sw}% used`, warn = `${100 - x.warn}% used`;
    if (x.acc && x.oSw && !x.oWarn) return `${x.acc}'s own switch level (${sw}) would be at or past its warn level (${warn}).`;
    if (x.acc && x.oWarn && !x.oSw) return `${x.acc}'s own warn level (${warn}) would be at or before its switch level (${sw}).`;
    if (x.name) return `${x.name}'s switch level (${sw}) would be at or past its warn level (${warn}).`;
    return `The shared switch level (${sw}) would be at or past the shared warn level (${warn}).`;
  }
  function holdOrder(p, changes) {
    holdWhy = '';
    const next = {}; (changes || []).forEach(c => { next[c.id] = c.value; });
    const has = id => Object.prototype.hasOwnProperty.call(next, id), blank = v => v === null || v === undefined || v === '';
    if (!has(SW_ID) && !has(WARN_ID)) return changes;
    const shared = id => pctLeft(!p && has(id) && !blank(next[id]) ? next[id] : PM51.value(id));
    const follows = (q, id) => (q === p && p && has(id)) ? blank(next[id]) : ownPolicy(q, id) === undefined;
    const eff = (q, id) => follows(q, id) ? shared(id) : pctLeft(q === p && p && has(id) ? next[id] : ownPolicy(q, id));
    const below = lim => { const c = SWITCH_LEFT.filter(v => v < lim); return c.length ? c[c.length - 1] : null; };
    const above = floor => { const c = WARN_LEFT.filter(v => v > floor); return c.length ? c[0] : null; };
    const out = changes.map(c => Object.assign({}, c)), at = id => out.find(c => c.id === id);
    /* every pair of levels the write reaches: sw and warn as they would be, and whether each is the level written
       (wSw / wWarn); a service's accounts follow its levels where they have none of their own */
    const pairs = [];
    const add = (q, sw, warn, wSw, wWarn) => {
      pairs.push({ sw, warn, wSw, wWarn, name: q.name });
      (canSwitch(q) ? q.accounts || [] : []).forEach(acc => {
        const oSw = accOwn(acc, SW_ID), oWarn = accOwn(acc, WARN_ID);
        if (oSw === undefined && oWarn === undefined) return;   /* the same pair as its service */
        pairs.push({ sw: oSw === undefined ? sw : pctLeft(oSw), warn: oWarn === undefined ? warn : pctLeft(oWarn), wSw: wSw && oSw === undefined, wWarn: wWarn && oWarn === undefined,
          acc: acc.nickname, on: q.name, oSw: oSw !== undefined, oWarn: oWarn !== undefined });
      });
    };
    if (p) add(p, eff(p, SW_ID), eff(p, WARN_ID), has(SW_ID), has(WARN_ID));
    else {
      /* the shared levels: the shared pair itself and every service whose level follows the one written; a blank shared
         write is not a level and is left to the commit */
      const wSw = has(SW_ID) && !blank(next[SW_ID]), wWarn = has(WARN_ID) && !blank(next[WARN_ID]);
      pairs.push({ sw: shared(SW_ID), warn: shared(WARN_ID), wSw, wWarn });
      all().filter(canSwitch).forEach(q => add(q, eff(q, SW_ID), eff(q, WARN_ID), wSw && follows(q, SW_ID), wWarn && follows(q, WARN_ID)));
    }
    /* the written level moves to the nearest choice that keeps every pair it reaches in order; a return to the shared
       value moves nothing, and whatever still crosses after both levels refuses the write */
    const reach = key => pairs.filter(x => x[key] && x.sw !== null && x.warn !== null);
    const crosses = key => reach(key).some(x => x.sw >= x.warn);
    const refuse = () => {
      const hit = reach('wSw').concat(reach('wWarn')).filter(x => x.sw >= x.warn).sort((x, y) => (y.acc ? 1 : 0) - (x.acc ? 1 : 0));
      holdWhy = hit.length ? pairWhy(hit[0]) : GENERIC_WHY; return null;
    };
    const move = (id, key, pick) => {
      if (!crosses(key) || !has(id) || blank(next[id])) return true;
      const v = pick(reach(key)); if (v === null) return false;
      at(id).value = v; reach(key).forEach(x => { x[id === SW_ID ? 'sw' : 'warn'] = v; });
      return true;
    };
    if (!move(SW_ID, 'wSw', list => below(Math.min.apply(null, list.map(x => x.warn))))) return refuse();
    if (!move(WARN_ID, 'wWarn', list => above(Math.max.apply(null, list.map(x => x.sw))))) return refuse();
    if (crosses('wSw') || crosses('wWarn')) return refuse();
    return out;
  }
  /* the shared rows commit through the page's one Settings write (commitSettingValue: the Settings rows and the Usage
     page's setSettingFromHost alike), held to the same order */
  const o55PolicyCommit = commitSettingValue;
  commitSettingValue = function (id, value) {
    if (id !== SW_ID && id !== WARN_ID) return o55PolicyCommit.apply(this, arguments);
    const held = holdOrder(null, [{ id, value }]);
    if (!held) { showToast('Setting was not changed', holdWhy || GENERIC_WHY, 'warning'); return false; }
    const args = Array.prototype.slice.call(arguments); args[1] = held[0].value;
    return o55PolicyCommit.apply(this, args);
  };
  /* ... and so do the page's batch write (commitSettingValues: presets, profiles, the look screens), held as one change,
     and "Back to the default" (restoreSettingDefault, fix cycle 2026-10-15: Details' reset stored the default 20% left
     while Lab, following it, switched at 25% left). A default is not a level the user picked, so it does not move: a
     default that would cross an own level of something that follows the shared level is refused, and says whose. */
  const o55PolicyCommitMany = commitSettingValues;
  commitSettingValues = function (values) {
    const ids = Object.keys(values || {}).filter(id => id === SW_ID || id === WARN_ID);
    if (!ids.length) return o55PolicyCommitMany.apply(this, arguments);
    const held = holdOrder(null, ids.map(id => ({ id, value: values[id] })));
    if (!held) { showToast(Object.keys(values).length > 1 ? 'Settings were not changed' : 'Setting was not changed', holdWhy || GENERIC_WHY, 'warning'); return false; }
    const writes = Object.assign({}, values); held.forEach(c => { writes[c.id] = c.value; });
    const args = Array.prototype.slice.call(arguments); args[0] = writes;
    return o55PolicyCommitMany.apply(this, args);
  };
  const o55PolicyRestore = restoreSettingDefault;
  restoreSettingDefault = function (id) {
    if (id !== SW_ID && id !== WARN_ID) return o55PolicyRestore.apply(this, arguments);
    const s = PM51.setting(id), def = s ? s.value : undefined;
    if (def !== undefined && def !== null && def !== '') {
      const held = holdOrder(null, [{ id, value: def }]);
      if (!held || String(held[0].value) !== String(def)) {
        /* short enough for the toast to show whole: "The default, 20% left, is at or before Lab's own switch level on
           Claude (75% used)."; with several blockers it names the first and counts the rest ("… and 2 more.") */
        const why = sharedCrossing(id, def, 1).replace(/,? (?:and it follows|which follow) this shared level\.$/, '.');
        showToast('Default was not restored', why ? `The default, ${pctLeft(def)}% left, is ${why.charAt(0).toLowerCase()}${why.slice(1)}` : holdWhy || GENERIC_WHY, 'warning');
        return false;
      }
    }
    return o55PolicyRestore.apply(this, arguments);
  };
  /* The shared rows (Limits & switching › Moving between accounts, their Details choices, All settings) offer no choice
     that holdOrder would move: a crossing level is shown but cannot be picked, and says why, as each service's own
     lists and the Usage page's level menu do (Settings_System section 8: "disabled with the reason, the shared choice
     included"). A shared switch level crosses the shared warn level, or the own warn level of a service that follows
     the shared switch level; a shared warn level crosses the shared switch level, or the own switch level of a service
     that follows the shared warn level, or of an account that follows it through its service (2026-10-15). The same
     pairs as holdOrder, so a choice offered here is stored as picked. */
  function sharedCrossing(id, v, max) {
    const n = pctLeft(v); if (n === null) return '';
    const isSw = id === SW_ID, other = isSw ? WARN_ID : SW_ID;
    const crosses = lvl => lvl !== null && (isSw ? n >= lvl : n <= lvl);
    const shared = PM51.value(other), sharedOther = shared === null || shared === undefined || shared === '' ? null : pctLeft(shared);
    if (crosses(sharedOther)) return isSw ? `At or past the warn level (${100 - sharedOther}% used). Lower the warn level first.` : `At or before the switch level (${100 - sharedOther}% used). Raise the switch level first.`;
    /* the services that follow the shared level and set the other one themselves, and the accounts that follow it
       through their service and set the other one themselves (item 2 follow-up 2026-10-15), each named */
    const following = all().filter(canSwitch).filter(x => ownPolicy(x, id) === undefined);
    const list = following.filter(x => pctLeft(ownPolicy(x, other)) !== null).map(x => ({ name: x.name, n: pctLeft(ownPolicy(x, other)) }))
      .concat(following.flatMap(x => accFollowers(x, id).map(f => ({ name: f.acc.nickname, on: x.name, n: f.n }))));
    return accCrossing(list, id, n, 'this shared level', max);
  }
  PM51.choiceBlock(SW_ID, v => sharedCrossing(SW_ID, v));
  PM51.choiceBlock(WARN_ID, v => sharedCrossing(WARN_ID, v));
  /* ---------- an account's own levels (USG-1, Jared 2026-10-10): the account step of the one ladder ------------------
     ai.accounts.hard-switch-level and ai.accounts.soft-warning-level at scope account live in acc.props[id]; an account
     without its own value follows its service's resolved value. The switch level stays under the warn level that
     applies to the account (its own, else its service's), held as holdOrder holds a service: a crossing switch write
     stores the highest switch choice below the warn level, a crossing warn write the lowest warn choice above the
     switch level, and a write that leaves no such choice is refused. */
  const accPolicy = (p, acc, id) => { const v = accOwn(acc, id); return v === undefined ? policyOf(p, id) : v; };
  function holdAccount(p, acc, changes) {
    const next = {}; (changes || []).forEach(c => { next[c.id] = c.value; });
    const has = id => Object.prototype.hasOwnProperty.call(next, id), blank = v => v === null || v === undefined || v === '';
    if (!has(SW_ID) && !has(WARN_ID)) return changes;
    const eff = id => pctLeft(has(id) ? (blank(next[id]) ? policyOf(p, id) : next[id]) : accPolicy(p, acc, id));
    const out = changes.map(c => Object.assign({}, c)), at = id => out.find(c => c.id === id);
    const sw = eff(SW_ID), warn = eff(WARN_ID);
    if (sw === null || warn === null || sw < warn) return out;
    if (has(SW_ID) && !blank(next[SW_ID])) { const c = SWITCH_LEFT.filter(v => v < warn); if (!c.length) return null; at(SW_ID).value = c[c.length - 1]; return out; }
    if (has(WARN_ID) && !blank(next[WARN_ID])) { const c = WARN_LEFT.filter(v => v > sw); if (!c.length) return null; at(WARN_ID).value = c[0]; return out; }
    return null;
  }
  function setAccountLevel(acc, id, value) {
    if (!acc || (id !== SW_ID && id !== WARN_ID)) return false;
    if (!acc.props || typeof acc.props !== 'object') acc.props = {};
    if (value === null || value === undefined || value === '') delete acc.props[id]; else acc.props[id] = Number(value);
    return true;
  }
  /* the levels carried from the retired id at load, held now that the helpers above exist */
  function holdCarried() {
    let moved = false;
    carried.splice(0).forEach(([pid, aid]) => {
      const p = find(pid), acc = p && (p.accounts || []).find(x => x.id === aid); if (!acc) return;
      const held = holdAccount(p, acc, [{ id: SW_ID, value: acc.props[SW_ID] }]);
      if (!held) delete acc.props[SW_ID]; else if (Number(held[0].value) !== Number(acc.props[SW_ID])) acc.props[SW_ID] = Number(held[0].value); else return;
      moved = true;
    });
    return moved;
  }
  if (holdCarried()) saveState();
  /* the account's switch level: the first choice follows the service's resolved value; a level at or past the warn
     level that applies to the account is shown but cannot be picked, and says why */
  function accountLevelControl(p, acc) {
    const own = accOwn(acc, SW_ID), svc = pctLeft(policyOf(p, SW_ID)), warnN = pctLeft(accPolicy(p, acc, WARN_ID));
    const block = n => n !== null && warnN !== null && n >= warnN ? `At or past the warn level for ${acc.nickname} (${100 - warnN}% used). Lower the warn level first.` : '';
    const opts = [{ value: '', label: `${p.name} · ${svc === null ? 'shared' : svc + '% left'}`, meta: svc === null ? '' : `${100 - svc}% used` }];
    if (block(svc)) { opts[0].disabled = true; opts[0].reason = block(svc); opts[0].why = true; }
    const vals = SWITCH_LEFT.slice(); const n = pctLeft(own); if (n !== null && !vals.includes(n)) { vals.push(n); vals.sort((x, y) => x - y); }
    vals.forEach(v => { const why = String(v) === String(own) ? '' : block(v); opts.push(Object.assign({ value: String(v), label: leftText(v) }, why ? { disabled: true, reason: why, why: true } : {})); });
    return PM51.dropdown(own === undefined ? '' : String(own), opts, { action: 'pm51-scoped-select', data: { scope: ACC, setting: SW_ID, provider: p.id, account: acc.id }, label: `Switch level for ${acc.nickname}`, width: 264 });
  }
  /* the compact field in the account's "When it runs low"; "changed" means the account has its own value */
  function accountPolicyField(p, acc, id, label, control) {
    const own = accOwn(acc, id) !== undefined, svc = usedText(policyOf(p, id));
    return `<div class="o55-field o55-policy-field${own ? ' is-changed is-own' : ''}" data-setting-id="${a(id)}" data-provider="${a(p.id)}" data-account="${a(acc.id)}"><div class="o55-field-head"><span class="o55-field-label">${h(label)}</span><button type="button" class="icon-btn details-btn o55-about" data-action="setting-details" data-setting="${a(id)}" aria-label="${a('About ' + label)}" data-pm-hover-label="${a('About ' + label)}" data-pm-hover-detail="${a(own ? `${acc.nickname} has its own value. ${p.name} switches at ${svc}.` : `${acc.nickname} follows ${p.name}: ${svc}.`)}">${icon('help')}</button></div>${control}</div>`;
  }
  function setPolicy(p, id, value) {
    if (!p || !POLICY_IDS.includes(id)) return false;
    if (!p.props || typeof p.props !== 'object') p.props = {};
    if (value === null || value === undefined || value === '') delete p.props[id];
    else p.props[id] = id === 'ai.accounts.multi-account-switching' ? isOn(value) : id === 'ai.accounts.cooldown-policy' ? String(value) : Number(value);
    return true;
  }
  /* The provider-scope write the Usage page uses (one bound control: the same p.props value Settings draws). The value
     is committed at once; the save to storage runs after the frame, so the click that changed it paints first. */
  let policySave = 0;
  const savePolicySoon = () => { if (policySave) return; policySave = window.setTimeout(() => { policySave = 0; saveState(); }, 0); };
  const settingsShown = () => { const panel = document.getElementById('panel-settings'); return !!(panel && panel.classList.contains('active')); };
  /* A write made while Settings is hidden (from the Usage page) marks the drawn page stale; it is redrawn the moment
     the Settings panel is shown again, before that frame paints (item 2 review: the top Settings tab showed the old
     toggle and level until a sub-tab was switched). Without a Settings panel (the standalone page) it redraws at once. */
  let policyStale = false, policyObs = null;
  const redrawWhenShown = () => {
    const panel = document.getElementById('panel-settings');
    if (!panel || typeof MutationObserver !== 'function') { PM51.refresh(ID, { swap: false }); return; }
    policyStale = true;
    if (policyObs) return;
    policyObs = new MutationObserver(() => {
      if (!policyStale || !panel.classList.contains('active')) return;
      policyStale = false;
      if (root.querySelector(`[data-continuous-workspace-body="${cssEscape(ID)}"]`)) PM51.refresh(ID, { swap: false });
    });
    policyObs.observe(panel, { attributes: true, attributeFilter: ['class'] });
  };
  PM51.providerPolicy = {
    ids: POLICY_IDS.slice(),
    /* {value, own, shared}: the value the service uses, whether it is the service's own, and the shared value */
    get: (pid, id) => { const p = find(pid); if (!p || !POLICY_IDS.includes(id)) return null; const own = ownPolicy(p, id); return { value: own === undefined ? PM51.value(id) : own, own: own !== undefined, shared: PM51.value(id) }; },
    /* the service's own values only: { id: value } */
    own: pid => { const p = find(pid), out = {}; if (p) POLICY_IDS.forEach(id => { const v = ownPolicy(p, id); if (v !== undefined) out[id] = v; }); return out; },
    multi: pid => multiAccount(find(pid)),
    /* value null (or '') clears the service's own value: it follows the shared one again. Held to the switch-below-warn
       order (holdOrder): a crossing write stores the nearest choice that keeps it, or is refused (false) */
    set: (pid, id, value) => PM51.providerPolicy.setMany(pid, [{ id, value }]),
    /* the changes as they will be stored (pid null: the shared values), or null when they would cross; the Usage page
       sends these in its transaction, so the preview names what is stored */
    hold: (pid, changes) => { if (!pid) return holdOrder(null, changes); const p = find(pid); return p ? holdOrder(p, changes) : null; },
    /* why the last hold was refused, naming the pair that would cross ('' when it was not) */
    why: () => holdWhy,
    /* why level v of `id` cannot be picked (pid null: the shared level), '' when it can: the same reason the Settings
       choices show (levelBlock, sharedCrossing), so the Usage page's menu and stepper hold back what the owner would move */
    block: (pid, id, v) => { if (id !== SW_ID && id !== WARN_ID) return ''; if (!pid) return sharedCrossing(id, v); const p = find(pid); return p ? levelBlock(p, id, v) : ''; },
    /* several values of one service at once, held as one change (clearing all four at once never trips on the step
       between them) */
    setMany: (pid, changes) => {
      const p = find(pid); if (!p) return false;
      const held = holdOrder(p, changes); if (!held) return false;
      let ok = true; held.forEach(c => { if (!setPolicy(p, c.id, c.value)) ok = false; });
      savePolicySoon();
      if (settingsShown()) PM51.refresh(ID, { swap: false }); else redrawWhenShown();
      return ok;
    }
  };
  /* The account-scope write the Usage page's Settings transaction applies (USG-1): the same acc.props value the
     account's own field draws. get -> {value, own, inherited}; hold -> the changes as they will be stored, or null;
     setMany -> false when refused. value null clears the account's own value: it follows its service again. */
  PM51.providerPolicy.account = {
    get: (pid, aid, id) => { const p = find(pid), acc = p && (p.accounts || []).find(x => x.id === aid); if (!acc || (id !== SW_ID && id !== WARN_ID)) return null; const own = accOwn(acc, id); return { value: own === undefined ? policyOf(p, id) : own, own: own !== undefined, inherited: policyOf(p, id) }; },
    hold: (pid, aid, changes) => { const p = find(pid), acc = p && (p.accounts || []).find(x => x.id === aid); return acc ? holdAccount(p, acc, changes) : null; },
    setMany: (pid, aid, changes) => {
      const p = find(pid), acc = p && (p.accounts || []).find(x => x.id === aid); if (!acc) return false;
      const held = holdAccount(p, acc, changes); if (!held) return false;
      let ok = true; held.forEach(c => { if (!setAccountLevel(acc, c.id, c.value)) ok = false; });
      savePolicySoon();
      if (settingsShown()) PM51.refresh(ID, { swap: false }); else redrawWhenShown();
      return ok;
    }
  };
  POLICY_IDS.forEach(id => PM51.watch(id, () => PM51.refresh(ID, { swap: false })));

  function routesSection() {
    const item = r => ({
      title: routeName(r), pill: PM51.status(routeStatus(r)),
      meta: r.enabled ? [r.models.length ? r.models.join(', ') : 'No models yet', r.limit].filter(Boolean).join(' · ') : ['Off', r.limit].filter(Boolean).join(' · '),
      note: r.status === 'attention' ? r.signIn : '',
      end: PM51.toggle(!!r.enabled, { action: 'pm51-providers-route-toggle', data: { route: r.id }, label: routeName(r) }),
      action: 'pm51-providers-route', data: { route: r.id }
    });
    /* the three onboarding offers first; the rest of the community list behind one closed "More free options", open
       only once one of them is on (Jared, 2026-10-31) */
    const main = routes().filter(r => !r.more), more = routes().filter(r => r.more);
    const body = PM51.list(main.map(item)) + (more.length ? PM51.advanced(PM51.list(more.map(item)), { label: 'More free options', open: more.some(r => r.enabled) }) : '');
    return PM51.section({ title: 'Free routes', help: 'Each route signs in with its own service. Limits can change without notice, so they are tried in this order.', body });
  }

  /* OpenCode on your computer: the server itself. Its sign-in is the server's; model plans (Go, Zen) are separate. */
  function serverSection(p) {
    const controls = PM51.home('ai.accounts.opencode-server-actions', `<div class="o55-inline-actions">${[['Reconnect', 'refresh', 'reconnect'], ['Restart', 'refresh', 'restart'], ['Refresh model list', 'layers', 'discovery'], ['Stop managing it', 'minus', 'detach']].map(([label, ic, what]) => PM51.btn({ label, icon: ic, small: true, action: 'pm51-providers-opencode-control', data: { what } })).join('')}</div>`, 'div', 'o55-home-inline');
    return PM51.section({
      title: 'Server', help: 'The OpenCode server has its own sign-in. Model plans such as OpenCode Go and Zen are separate services.',
      action: PM51.bound.action('ai.accounts.opencode-add-server', { label: 'Add a server', icon: 'plus' }),
      body: PM51.bound.rows(['ai.accounts.opencode-endpoint', 'ai.accounts.opencode-server-auth', 'ai.accounts.opencode-disable-cc-skills']) + plainRow('Server controls', 'Restart works only for a server Puppet Master runs.', controls, 'is-wide')
    });
  }

  function advancedSection(p) {
    const data = { provider: p.id };
    const methods = authModes(p);
    const rows = [
      methods.length > 2 ? PM51.scoped.row('ai.accounts.auth-mode', PM51.scopedValue(p, 'ai.accounts.auth-mode'), { scope: SVC, data, label: 'Preferred way to sign in', help: `Only the ways ${p.name} supports.`, choices: methods }) : '',
      p.app ? PM51.bound.row(p.app) : '',
      p.id === 'opencode' ? PM51.bound.row('ai.accounts.opencode-discovery-ttl') : '',
      p.id === 'opencode' ? PM51.bound.row('ai.accounts.opencode-cli-path') : ''
    ].filter(Boolean);
    const about = PM51.kv([
      ['Made by', p.vendor || '—'],
      ['Billed as', p.bill === 'plan' ? (p.product || 'A monthly plan') : p.bill === 'use' ? 'Pay as you go' : p.product || 'Free or your own'],
      ['Installed', p.kind === 'CLI' ? (p.version ? `Version ${p.version} · ${p.installSource}` : 'Not installed') : p.kind === 'Server' ? (p.installSource || 'Server') : 'Nothing to install'],
      ['Ways to sign in', (p.signIn || []).length ? p.signIn.map(s => s[1]).join(' · ') : 'No sign-in needed'],
      ['Usage windows', windowKeys(p).length ? windowKeys(p).map(k => windowLabel(p, k)).join(', ') : 'None reported'],
      ['Last check', p.lastCheck || 'Not checked']
    ]);
    const notes = (p.diagnostics || []).length ? PM51.kv(p.diagnostics.map((d, i) => [`Note ${i + 1}`, d])) : '';
    const tech = PM51.kv([
      ['Service id', p.id], ['Connects by', p.kind],
      ['Readiness', `installed ${yn(p.readiness.installed)} · signed in ${yn(p.readiness.signedIn)} · account in use ${yn(p.readiness.accountChosen)} · models ready ${yn(p.readiness.modelsReady)}`],
      ['Default model', routingOf(p).defaultModel ? modelName(p, routingOf(p).defaultModel) : 'None'],
      ['Account order', orderOf(p).length ? orderOf(p).join(' → ') : 'None']
    ]);
    return PM51.advanced([
      rows.length ? PM51.scoped.rows(rows) : '',
      PM51.section({ title: 'About this service', body: about + (notes ? notes : '') }),
      PM51.section({ title: 'Technical details', body: tech + '<div class="o55-inline-actions">' + PM51.btn({ label: 'Refresh model list', icon: 'refresh', small: true, action: 'pm51-providers-refresh-models', data }) + PM51.btn({ label: 'Export a report without keys', icon: 'download', small: true, action: 'pm51-providers-export', data }) + '</div>' })
    ].join(''));
  }
  const yn = v => v ? 'yes' : 'no';
  const SIGNIN_HELP = {
    'signin-claude': 'Browser sign-in with your Claude plan.', 'signin-sso': 'Your company sign-in page.', 'import-auth': 'Reuses a sign-in already on your server.',
    'signin-chatgpt': 'Browser sign-in with your ChatGPT plan.', apikey: 'Paste a key from the provider website.', 'signin-google': 'Browser sign-in with Google.', 'signin-browser': 'Browser sign-in.', 'signin-github': 'Browser sign-in with GitHub.',
    'signin-xai': 'Browser sign-in with your xAI account.', 'signin-meta': 'Browser sign-in with your Meta account.',
    'managed-server': 'Puppet Master runs the server for you.', 'attach-server': 'Point at a server you already run.', address: 'An address on your network.'
  };
  /* The inventory's sign-in methods a service actually has, for "Preferred way to sign in". */
  function authModes(p) {
    const keys = (p.signIn || []).map(s => s[0]);
    const out = ['provider-default'];
    if (keys.includes('apikey')) out.push('api-key');
    if (keys.some(k => /^signin-/.test(k))) out.push('oauth');
    if (keys.includes('import-auth')) out.push('session');
    return out;
  }

  function detailFor(p) {
    const special = p.id === 'free-models' ? routesSection() : p.id === 'opencode' ? serverSection(p) : '';
    return {
      title: p.name, pill: PM51.status(plain(p)), subtitle: [p.product, p.connect].filter(Boolean).join(' · '),
      /* "Add account" lives on the Accounts section's head; the page head repeats no action of its sections (A2 B-11:
         a service waiting for a model or a seat showed the same button twice once its state followed its readiness) */
      primary: p.status !== 'disabled' && p.nextAction === 'addaccount' ? null : primaryFor(p), menu: anchor => menuFor(p, anchor),
      body: [readiness(p), pairLine(p), accountsSection(p), special, serviceSection(p), advancedSection(p)].join('')
    };
  }

  function servicesTab() {
    if (!current()) return PM51.empty('No AI services yet', 'Add a service to get started.', { label: 'Add a service', action: 'pm51-providers-add', icon: 'plus' });
    const p = current();
    const split = PM51.listDetail({
      id: ID, rosterId: 'provider-roster', rosterTitle: 'AI services', count: all().length,
      add: { action: 'pm51-providers-add', label: 'Add a service' }, filter: { placeholder: 'Filter services' },
      selectAction: 'select-provider', groups: GROUPS,
      items: all().map(x => ({ id: x.id, title: x.name, meta: statusLabelFor(x), tone: tone(x), selected: x.id === p.id, group: x.bill || 'own', data: { provider: x.id } })),
      detail: detailFor(p)
    }).replace('<aside class="resource-roster pm51-roster"', '<aside data-setting-id="ai.accounts.provider-connections" class="resource-roster pm51-roster"');
    /* Refine: the list and the service you picked come first. The three whole-list jobs (check every service, refresh
       model lists, find installed apps again) sit under the list as quiet buttons instead of between the counters and
       the list, where they looked like the thing to press. */
    return stats() + split + toolbar();
  }

  function render() {
    const tab = PM51.tab(ID, 'services');
    const body = tab === 'services' ? servicesTab() : `<p class="o55-quiet-line">${h(TAB_LEADS[tab] || '')}</p>` + (tab === 'limits' ? policiesSection() : '');
    return PM51.page({ id: ID, key: KEY, tabs: TABS, active: tab, body, quiet: [{ label: 'How AI services work', action: 'pm51-providers-help' }, { label: 'Reset services to the example defaults', action: 'pm51-providers-reset' }] });
  }
  const TAB_LEADS = {
    models: 'Which model answers by default, and which one does each kind of job. Each account also has its own default model, under Services.',
    limits: 'What happens when an account or a service runs out. Each service with two or more accounts can switch on its own terms, and each account can have its own switch point, inside the account under Services.',
    usage: 'How much you are willing to spend, when to warn you, and what the Usage page shows.'
  };

  PM51.manager('providers', { render });
  PM51.revealProviderModel = function (providerId, modelId, accountId) {
    const provider = all().find(p => p.id === providerId);
    if (!provider || !(provider.models || []).some(m => m.id === modelId)) return false;
    const accounts = orderedAccounts(provider).filter(acc => accountReady(provider, acc) && accModel(acc, modelId));
    state.selectedProvider = provider.id;
    PM51.setTab(ID, 'services');
    if (accountId && !accounts.some(acc => acc.id === accountId)) {
      infoDrawer('Model account unavailable', 'This exact account no longer offers the selected model. Search again after refreshing the service list.',
        [['Service ID', providerId], ['Model ID', modelId], ['Account ID', accountId]]);
      return true;
    }
    if (!accountId && accounts.length > 1) {
      navigate('ai', 'providers'); PM51.refresh(ID, { swap: false });
      PM51.panel({ title: 'Choose a model account', subtitle: `${provider.name} · ${modelName(provider, modelId)}`,
        body: PM51.panelSection('Ready accounts', accounts.map(acc => PM51.btn({
          label: acc.nickname || acc.name || acc.id, action: 'pm51-providers-search-model-account',
          data: { provider: providerId, model: modelId, account: acc.id }
        })).join('')) + PM51.note('Choose the account that should supply this model. The selection is checked again when opened.', 'info') });
      return true;
    }
    if (!accountId && accounts.length !== 1) {
      navigate('ai', 'providers'); PM51.refresh(ID, { swap: false });
      infoDrawer('Model unavailable on a connected account', 'The exact search target has no current ready account binding.',
        [['Service', provider.name], ['Model ID', modelId], ['Ready accounts', accounts.map(acc => acc.nickname || acc.name || acc.id).join(', ') || 'None']]);
      return true;
    }
    const account = accountId ? accounts.find(acc => acc.id === accountId) : accounts[0];
    PM51.s().searchExactTarget = { kind: 'provider-model', providerId, id: modelId, accountId: account.id };
    const s = PM51.s(); s.open = s.open || {}; s.open[accKey(provider, account)] = true;
    navigate('ai', 'providers'); PM51.refresh(ID, { swap: false });
    const reveal = () => {
      const row = [...root.querySelectorAll('#panel-settings .pm51-row[data-model]')].find(node =>
        node.dataset.provider === providerId && node.dataset.account === account.id && node.dataset.model === modelId);
      if (!row) return false;
      row.scrollIntoView({ block: 'center' }); row.tabIndex = -1; row.focus({ preventScroll: true });
      row.setAttribute('data-search-exact-target', modelId); return true;
    };
    if (!reveal()) requestAnimationFrame(reveal);
    return true;
  };
  PM51.on('providers-search-model-account', el => {
    const provider = ds(el, 'provider'), model = ds(el, 'model'), account = ds(el, 'account');
    closeOverlay();
    PM51.revealProviderModel(provider, model, account);
  });
  /* The engine's select-provider handler swaps .resource-detail from a fresh renderProviders() call. */
  renderProviders = function () { return render(); };

  /* ---------- where rows live, for search and Details ------------------------ */
  PM51.owner(ID, id => {
    PM51.setTab(ID, (PM51.placement.byId[id] || {}).tab || PM51.tab(ID, 'services'));
    if (OWNER[id]) { state.selectedProvider = OWNER[id]; return; }
    if (id.startsWith('ai.accounts.opencode-')) { state.selectedProvider = 'opencode'; return; }
    if ((ACCOUNT_IDS.includes(id) || id === OLD_ACCOUNT_SW) && !(current().accounts || []).length) state.selectedProvider = (all().find(p => (p.accounts || []).length) || current()).id;
  });
  const everyAccount = fn => () => all().flatMap(p => orderedAccounts(p).map((acc, i) => ({ name: `${p.name} · ${acc.nickname}`, value: fn(p, acc, i) })));
  ACCOUNT_IDS.filter(id => id !== 'ai.accounts.set-preferred-account').forEach(id => PM51.perValues(id, everyAccount((p, acc, i) =>
    id === 'ai.accounts.account-name' ? acc.nickname : id === 'ai.accounts.account-enabled' ? acc.enabled !== false : id === 'ai.accounts.account-priority' ? i + 1 : PM51.scopedValue(acc, id))));
  PM51.perValues(ACCOUNT_MODEL, everyAccount((p, acc) => PM51.scopedValue(acc, ACCOUNT_MODEL)));
  /* Model pickers offer the models on your signed-in accounts, after the inventory's examples. */
  const MODEL_PICKERS = ['ai.models.default-model', 'ai.models.overseer-model', 'ai.models.worker-model', 'ai.models.gui-worker-model', 'ai.models.high-effort-worker-model', 'ai.models.auditor-model', 'ai.models.teach-model', 'ai.models.thread-title-model'];
  /* a model that only makes pictures (GPT Image) answers no chat, plan or review, so the model pickers never offer it
     (lane-aimore 7); every picker of a model that writes, the Back Seat Driver's backup included, reads this one list */
  const pickerModel = (p, m) => ({ value: modelValue(p, m), label: `${m.name} · ${p.name}`, meta: p.id === 'free-models' ? 'A free route' : `On your ${p.name} ${p.bill === 'use' ? 'account' : 'plan'}`, pid: p.id, mid: m.id, provider: p.name, model: m.name });
  const readyModels = () => all().filter(p => p.status === 'active').flatMap(p => enabledModels(p).filter(writes).map(m => pickerModel(p, m)));
  MODEL_PICKERS.forEach(id => PM51.moreChoices(id, readyModels));
  PM51.readyModels = readyModels;
  PM51.accountModels = (provider, account) => {
    const p = find(provider);
    const acc = p?.accounts?.find(x => x.id === account);
    return acc ? accountModelChoices(p, acc).map(m => pickerModel(p, m)) : [];
  };
  PM51.perValues('ai.models.provider-enabled', () => all().filter(p => p.status !== 'setup' && p.status !== 'not-installed').map(p => ({ name: p.name, value: p.status !== 'disabled' })));
  PM51.perValues('ai.accounts.auth-mode', () => all().filter(p => authModes(p).length > 2).map(p => ({ name: p.name, value: PM51.scopedValue(p, 'ai.accounts.auth-mode') })));

  PM51.scopedSetter(ACC, (id, value, el) => {
    const [p, acc] = acct(el); if (!acc) return '';
    if (id === 'ai.accounts.account-name') {
      const v = String(value || '').trim(); if (!v) return acc.nickname;
      acc.nickname = v; saveState();
      const t = el.closest('.pm51-acc-item')?.querySelector('.pm51-acc-title'); if (t && t.firstChild && t.firstChild.nodeType === 3) t.firstChild.nodeValue = v;
      return v;
    }
    if (id === 'ai.accounts.account-enabled') { acc.enabled = !!value; recompute(p); save(); return acc.nickname; }
    if (id === SW_ID || id === WARN_ID) {   /* the account step of the one ladder, held under the warn level */
      const held = holdAccount(p, acc, [{ id, value }]);
      if (!held) { showToast('Setting was not changed', 'The switch level has to stay below the warn level.', 'warning'); PM51.refresh(ID, { swap: false }); return false; }
      setAccountLevel(acc, id, held[0].value); saveState();
      /* the service's own choices are drawn again, since they are held against this account's level now (2026-10-15);
         the Saved toast names the level stored, not the one asked for */
      PM51.refresh(ID, { swap: false });
      return String(held[0].value) !== String(value) ? { who: acc.nickname, value: held[0].value } : acc.nickname;
    }
    if (id === ACCOUNT_MODEL && !accountModelPickAllowed(p, acc, value)) return false;
    acc.props[id] = value; saveState();
    if (id === 'ai.accounts.claude-login-method') {
      const way = { sso: 'signin-sso', claudeai: 'signin-claude', email: 'signin-claude', console: 'signin-console' }[value];
      window.setTimeout(() => signInPanel(p, way, `Sign in ${acc.nickname} again`), 260);
    }
    return acc.nickname;
  });
  PM51.scopedSetter(SVC, (id, value, el) => {
    const p = prov(el);
    if (id === 'ai.models.provider-enabled') { if (value) turnOn(p, true); else turnOff(p, true); return p.name; }
    if (POLICY_IDS.includes(id)) {
      /* held to the switch-below-warn order (holdOrder, the service's accounts included); a refused write changes
         nothing and says so, and a moved one is named as stored */
      const held = holdOrder(p, [{ id, value }]);
      if (!held) { showToast('Setting was not changed', holdWhy || GENERIC_WHY, 'warning'); PM51.refresh(ID, { swap: false }); return false; }
      setPolicy(p, id, held[0].value); save();
      return String(held[0].value) !== String(value) ? { who: p.name, value: held[0].value } : p.name;
    }
    p.props[id] = value; saveState(); return p.name;
  });
  /* OpenCode's own switch is an inventory row; the service's state follows it. */
  PM51.watch('ai.accounts.opencode-enable', () => { const p = find('opencode'); if (!p) return; if (opencodeOn()) { p.status = p.prevStatus && p.prevStatus !== 'disabled' ? p.prevStatus : 'setup'; delete p.prevStatus; } recompute(p); save(); });
  PM51.watch('ai.accounts.multi-account-switching', () => PM51.refresh(ID, { swap: false }));

  /* ---------- menus & panels ---------------------------------------------- */
  function menuFor(p, anchor) {
    PM51.menu(anchor, [
      { label: 'Add account', icon: 'plus', onClick: () => signInFlow(p, anchor, `Add an account to ${p.name}`), ariaDisabled: p.id === 'free-models' || p.kind === 'URL' || !(p.signIn || []).length, meta: p.id === 'free-models' || p.kind === 'URL' ? 'No account needed' : !(p.signIn || []).length ? 'No sign-in of its own' : '' },
      { label: 'Check connection', icon: 'test', onClick: () => checkPanel(p) },
      { separator: true },
      { label: 'Remove from this list', icon: 'trash', danger: true, onClick: () => PM51.confirm(`Remove ${p.name}?`, 'Puppet Master forgets its accounts and models. It comes back with Reset services.', 'Remove', () => { state.providers = all().filter(x => x.id !== p.id); state.selectedProvider = all()[0]?.id || null; save(); PM51.toast('Service removed', `${p.name} is gone from this list.`); }, true) }
    ], p.name);
  }
  function turnOff(p, quiet) { p.prevStatus = p.status; p.status = 'disabled'; p.statusLabel = statusLabelFor(p); save(); if (!quiet) PM51.toast(`${p.name} is off`, 'Nothing new is sent to it. Accounts and sign-ins are kept.'); }
  function turnOn(p, quiet) {
    if (p.id === 'opencode') { if (commitSettingValue('ai.accounts.opencode-enable', true)) { saveState(); o55Notify('ai.accounts.opencode-enable', true); } return; }
    p.status = p.prevStatus && p.prevStatus !== 'disabled' ? p.prevStatus : 'setup'; delete p.prevStatus; recompute(p); save(); if (!quiet) PM51.toast(`${p.name} is on`, statusLabelFor(p));
  }

  function browserPanel(p, title, service) {
    PM51.panel({
      title, subtitle: `${p.name} · browser sign-in`, icon: 'user',
      body: PM51.panelSection('What happens', PM51.steps([
        { title: `A browser window opens to ${service}`, desc: 'Sign in there as usual.' },
        { title: 'Approve Puppet Master', desc: 'You choose what it may use.' },
        { title: 'Come back here', desc: 'The account appears under Accounts.' }
      ])) + PM51.note('Your password never passes through Puppet Master.'),
      /* the sign-in is a wait (W5): the button holds the system loader while the browser window would be open; this
         preview opens none, so the wait ends after a moment and says so */
      primaryLabel: 'Open browser sign-in', onPrimary: wrap => {
        const btn = wrap.querySelector('.btn.primary[data-callback]');
        PM51.waitOn(btn, true, 'Waiting for the browser…');
        window.setTimeout(() => { if (!wrap.isConnected) return; PM51.waitOn(btn, false); closeDrawerWrap(wrap); example('Sign-in requested', `Example data only. No browser was opened for ${service} in this preview.`); }, 1400);
        return false;
      }
    });
  }
  function signInPanel(p, key, label) {
    switch (key) {
      case 'apikey': return apiKeyPanel(p);
      case 'address': return addressPanel(p);
      case 'signin-sso': return PM51.panel({
        title: label, subtitle: `${p.name} · company sign-in`, icon: 'users',
        body: PM51.panelSection('Company sign-in', PM51.field('Sign-in address', PM51.input('', { data: { draft: 'sign-in' }, placeholder: 'https://sso.example.com', label: 'Sign-in address' }), 'Ask your IT team if you are not sure.')) + PM51.panelSection('What happens', PM51.steps([{ title: 'Your company sign-in page opens', desc: 'In a browser window.' }, { title: 'Come back here', desc: 'The account appears under Accounts.' }])),
        primaryLabel: 'Continue', onPrimary: () => example('Sign-in requested', 'Example data only. No browser was opened in this preview.')
      });
      case 'import-auth': return PM51.panel({
        title: label, subtitle: `If you already signed in to ${p.name} on your server, Puppet Master can reuse that sign-in.`, icon: 'download',
        body: PM51.panelSection('What is used', PM51.kv([['Sign-in', 'The existing session on your server'], ['Password', 'Never read or copied'], ['Where it stays', 'Where the service keeps it on your server']])) + PM51.note('Puppet Master checks the sign-in still works before using it.'),
        primaryLabel: 'Use this sign-in', onPrimary: () => example('Sign-in requested', 'Example data only. Nothing was read in this preview.')
      });
      case 'managed-server': return PM51.panel({
        title: label, subtitle: `${p.name} · Puppet Master runs the server for you`, icon: 'server',
        body: PM51.panelSection('What happens', PM51.steps([{ title: 'Start OpenCode on your server', desc: 'Kept running and updated by Puppet Master.' }, { title: 'Sign in to the server', desc: 'The server has its own sign-in; model plans are separate.' }, { title: 'Models appear here', desc: 'Once the server is ready.' }])),
        primaryLabel: 'Start the server', onPrimary: () => example('Server requested', 'Example data only. No server was started in this preview.')
      });
      case 'attach-server': return PM51.panel({
        title: label, subtitle: `${p.name} · a server you already run`, icon: 'server',
        body: PM51.panelSection('Server', PM51.field('Server address', PM51.input(PM51.value('ai.accounts.opencode-endpoint') || '', { data: { draft: 'server' }, placeholder: 'http://192.168.1.20:4096', label: 'Server address', cls: 'o55-oc-addr' })) + PM51.field('Server password', PM51.input('', { placeholder: 'Only if the server asks for one', type: 'password', label: 'Server password' }), `Kept in ${keychainHome()}. Never shown again.`)),
        primaryLabel: 'Connect', onPrimary: wrap => { const v = wrap.querySelector('.o55-oc-addr')?.value.trim(); if (!v) { PM51.toast('Enter the server address first', 'Puppet Master needs to know where the server is.', 'info'); return false; } if (commitSettingValue('ai.accounts.opencode-endpoint', v)) { saveState(); refreshSettingRow('ai.accounts.opencode-endpoint'); } example('Connect requested', 'Address saved. Example data only. No connection was made in this preview.'); }
      });
      case 'signin-chatgpt': return browserPanel(p, label, 'ChatGPT');
      case 'signin-google': return browserPanel(p, label, 'Google');
      case 'signin-github': return browserPanel(p, label, 'GitHub');
      case 'signin-xai': return browserPanel(p, label, 'xAI');
      case 'signin-meta': return browserPanel(p, label, 'Meta');
      case 'signin-console': return browserPanel(p, label, 'the Anthropic Console');
      case 'signin-claude': return browserPanel(p, label, 'Claude');
      default: return browserPanel(p, label, p.name);
    }
  }
  function signInFlow(p, anchor, title) {
    const ways = p.signIn || [];
    if (!ways.length) { PM51.unavailable('Sign in', `${p.name} has no sign-in of its own.`); return; }
    if (ways.length === 1) { signInPanel(p, ways[0][0], ways[0][1]); return; }
    PM51.menu(anchor, ways.map(([key, label]) => ({ label, meta: SIGNIN_HELP[key] || '', icon: key === 'apikey' ? 'key' : key === 'import-auth' ? 'download' : key.includes('server') ? 'server' : 'user', onClick: () => signInPanel(p, key, label) })), title || `Sign in to ${p.name}`);
  }
  /* The one place a key is typed. Only a flag that a key exists is kept; the key itself never reaches settings. */
  function apiKeyPanel(p, acc) {
    const where = { 'anthropic-api': 'the Anthropic Console', 'gemini-direct': 'Google AI Studio', vertex: 'the Google Cloud console', 'xai-api': 'the xAI console', 'meta-api': 'Meta\'s developer site', 'cursor-cli': 'your Cursor dashboard', 'openai-codex': 'the OpenAI platform' }[p.id] || `${p.name}'s website`;
    const body = PM51.panelSection(acc ? `A new key for ${acc.nickname}` : 'API key', PM51.field('API key', PM51.input('', { placeholder: 'Paste your key', type: 'password', label: 'API key', cls: 'pm51-providers-key' }), `Copy it from ${where}. It is kept in ${keychainHome()}, never in settings files, and never shown again.`)
      + (p.regions && !acc ? PM51.field('Region', PM51.select(p.regions[0], p.regions, { label: 'Region', cls: 'pm51-providers-region' }), 'Where your plan was bought.') : '')
      + (p.gcp && !acc ? PM51.field('Google Cloud project', PM51.input('', { data: { draft: 'google-project' }, placeholder: 'e.g. my-project-123', label: 'Google Cloud project', cls: 'pm51-providers-gcp' }), p.id === 'vertex' ? 'Vertex AI bills this project.' : 'Only for paid tiers.') : ''))
      + PM51.note('Puppet Master checks the key with one small request before it is used.');
    PM51.panel({
      title: acc ? 'Replace API key' : 'Enter API Key', subtitle: p.name, icon: 'key', body,
      primaryLabel: 'Save key', onPrimary: wrap => {
        const key = wrap.querySelector('.pm51-providers-key')?.value.trim();
        if (!key) { PM51.toast('Paste a key first', `The key comes from ${where}.`, 'info'); return false; }
        if (p.key) { const keys = PM51.s().o55Keys = PM51.s().o55Keys || {}; keys[p.key] = true; }
        saveState();
        example('Key received', 'Example data only. No key was stored or sent in this preview.');
      }
    });
  }
  function addressPanel(p) {
    PM51.panel({
      title: 'Enter address', subtitle: `${p.name} · an address on your network`, icon: 'link',
      body: PM51.panelSection('Model server', PM51.field('Address', PM51.input(p.address || '', { data: { draft: 'model-server' }, placeholder: 'http://192.168.1.20:11434', label: 'Address', cls: 'pm51-providers-address' }), 'For example Ollama or LM Studio. Works without an outside account when the server is already running.')) + PM51.note('Choose Check connection afterwards to see whether it answers.'),
      primaryLabel: 'Save address', onPrimary: wrap => {
        const v = wrap.querySelector('.pm51-providers-address')?.value.trim();
        if (!v) { PM51.toast('Enter an address first', 'For example http://192.168.1.20:11434', 'info'); return false; }
        p.address = v; p.connect = v; p.lastCheck = 'Not checked'; p.signedIn = true; p.readiness.signedIn = true; recompute(p); save(); PM51.toast('Address saved', 'Check the connection to see whether it answers.');
      }
    });
  }
  function routePanel(r) {
    const order = r.priority ? `Tried ${ordinal(r.priority)}` : 'Not in the order (off)';
    PM51.panel({
      title: routeName(r), status: { label: routeStatus(r), tone: PM51.tone(routeStatus(r)) }, subtitle: r.terms, icon: 'route',
      facts: [{ label: 'Order', value: order }, { label: 'Limit', value: r.limit }, { label: 'Models', value: r.models.length }],
      body: PM51.panelSection('Details', PM51.kv([['Sign-in', r.signIn], ['Models', r.models.length ? r.models.join(', ') : 'None yet']]))
        + PM51.panelSection('Connection', '<div>' + PM51.btn({ label: 'Check route', icon: 'test', small: true, action: 'pm51-providers-route-check', data: { route: r.id }, disabled: !r.enabled, reason: 'Turn the route on first.' }) + '</div>', 'One small request through this route.'),
      primaryLabel: r.enabled ? 'Turn off' : 'Turn on', onPrimary: () => toggleRoute(r)
    });
  }
  function toggleRoute(r) {
    r.enabled = !r.enabled;
    if (r.enabled) { r.status = r.status === 'disabled' ? (r.models.length ? 'active' : 'attention') : r.status; if (!r.priority) r.priority = Math.max(0, ...routes().map(x => x.priority || 0)) + 1; if (r.status === 'attention' && !r.models.length) r.signIn = 'Sign in to finish setup'; }
    else r.status = 'disabled';
    syncFree(); save();
  }
  function checkPanel(p) {
    const acc = defaultAccount(p);
    const url = p.kind === 'URL';
    PM51.check({
      title: `Check ${p.name}`,
      steps: [
        { title: 'Installed', desc: p.kind === 'CLI' ? `Version ${p.version} found on your server` : url ? `Address ${p.address || 'saved'}` : 'Nothing to install' },
        { title: 'Signed in', desc: url ? 'No account needed' : acc ? `As ${acc.identity}` : 'Sign-in present', status: url || acc ? 'Checked' : 'Example', tone: url || acc ? 'ready' : 'info' },
        { title: 'Models listed', desc: enabledModels(p).length ? `${countText(enabledModels(p).length, 'model')} available` : 'The service is asked which models it has', status: 'Example', tone: 'info' },
        { title: 'One small request', desc: 'A tiny request to make sure answers come back', status: 'Example', tone: 'info' }
      ]
    });
  }

  /* ---------- actions ---------------------------------------------------- */
  const prov = el => byId(ds(el, 'provider'));
  const acct = el => { const p = prov(el); const acc = (p.accounts || []).find(x => x.id === ds(el, 'account')); return [p, acc]; };
  PM51.on('providers-open', el => {
    const id = ds(el, 'provider'); if (!find(id)) return; state.selectedProvider = id; PM51.swapDetail(ID, id);
    /* from the Usage page's account inspector: land on that account's own switch level (USG-1) */
    const aid = ds(el, 'account');
    if (aid && (find(id).accounts || []).some(x => x.id === aid)) {
      const sel = `.pm51-acc-item[data-account="${cssEscape(aid)}"] .o55-field[data-setting-id="${SW_ID}"]`;
      /* the detail swaps in while its outgoing copy is still drawn: the account is opened and scrolled to in the copy that
         stays (D43, Open in Settings from the Usage page: the toggle was clicked in the outgoing copy, so the account came
         back closed and the scroll landed on the copy that left) */
      let tries = 0;
      const land = () => {
        if (root.querySelectorAll(sel).length > 1 && ++tries < 30) { window.setTimeout(land, 70); return; }
        o55OpenAround(sel);
        /* the scroll waits until the account has opened all the way (each account around the row is open and its body as
           tall as what it holds, on its look's own motion) and the page has stopped growing, then glides once: scrolled
           while the account below the row was still opening, the scroll was cut short by the page's height then, so the
           row landed low in Basic and 610 px under the fold in Friendly, NieR and Retro at 1920 after landing on another
           account (GPU trace 2026-10-11). At most about 2 s; if the row is still out of view after the glide, once more. */
        const scrollerOf = f => { for (let e = f.parentElement; e; e = e.parentElement) { const o = getComputedStyle(e).overflowY; if ((o === 'auto' || o === 'scroll') && e.scrollHeight > e.clientHeight + 1) return e; } return document.scrollingElement; };
        const opened = f => { for (let it = f.closest('.pm51-acc-item'); it; it = it.parentElement && it.parentElement.closest('.pm51-acc-item')) { const i = it.querySelector(':scope > .pm51-acc-body > .pm51-acc-inner'); if (!it.classList.contains('is-open') || (i && i.getBoundingClientRect().height < i.scrollHeight - 1)) return false; } return true; };
        /* whose level it is lands in view with the row (D43 review: with the row centred, the account's header sat 80 to 560
           px above the view): the stretch from the account's header to the row is centred, 16 px clear of each edge, where
           it fits; otherwise the stretch from the row's own group head, whose line names the account ("Only for Lab"),
           since the account's body runs about 890 px from its header to this row */
        const view = f => { const sc = scrollerOf(f), b = sc && sc !== document.scrollingElement ? sc.getBoundingClientRect() : { top: 0, bottom: window.innerHeight }; return { sc, top: Math.max(0, b.top), bottom: Math.min(window.innerHeight, b.bottom) }; };
        const topOf = f => {
          const v = view(f), fr = f.getBoundingClientRect(), it = f.closest('.pm51-acc-item'), hd = it && it.querySelector(':scope > .pm51-acc-head');
          if (hd && fr.bottom - hd.getBoundingClientRect().top <= v.bottom - v.top - 32) return hd;
          const g = f.closest('.o55-acc-group'), gh = g && g.querySelector(':scope > .o55-acc-group-head');
          return gh && fr.bottom - gh.getBoundingClientRect().top <= v.bottom - v.top - 32 ? gh : f;
        };
        const shown = f => { const v = view(f), fr = f.getBoundingClientRect(), tr = topOf(f).getBoundingClientRect(); return fr.top >= v.top && fr.bottom <= v.bottom && tr.top >= v.top; };
        const place = f => {
          const v = view(f), fr = f.getBoundingClientRect(), tr = topOf(f).getBoundingClientRect(), behavior = o55Still() ? 'auto' : 'smooth';
          const dy = Math.round((tr.top + fr.bottom) / 2 - (v.top + v.bottom) / 2);
          if (v.sc === document.scrollingElement) window.scrollBy({ top: dy, behavior }); else v.sc.scrollBy({ top: dy, behavior });
        };
        let lastH = -1, still = 0, frames = 0;
        const settle = () => {
          const f = root.querySelector(sel); if (!f) { if (++frames < 120) window.requestAnimationFrame(settle); return; }
          const sc = scrollerOf(f), hgt = sc ? sc.scrollHeight : 0;
          still = opened(f) && hgt === lastH ? still + 1 : 0; lastH = hgt;
          if (still < 3 && ++frames < 120) { window.requestAnimationFrame(settle); return; }
          place(f);
          window.setTimeout(() => { const g = root.querySelector(sel); if (g && !shown(g)) place(g); }, o55Still() ? 60 : 700);
        };
        window.requestAnimationFrame(settle);
      };
      land();
    }
  });
  /* Auto-switch policies: a service's arrow opens it under Services at its auto-switch row */
  PM51.on('providers-policy-open', el => {
    const id = ds(el, 'provider'); if (!find(id)) return;
    state.selectedProvider = id; PM51.setTab(ID, 'services'); PM51.refresh(ID, { swap: false });
    requestAnimationFrame(() => { const row = root.querySelector(`#panel-settings .o55-policy-fields[data-provider="${cssEscape(id)}"], #panel-settings .o55-policy-off[data-provider="${cssEscape(id)}"]`); if (row) row.scrollIntoView({ block: 'center' }); });
  });
  /* the service follows the shared auto-switch settings again (its own four values are cleared) */
  PM51.on('providers-policy-shared', el => {
    const p = prov(el); if (!p) return;
    /* cleared as one change, held like any other: a return to the shared levels that would cross an account's own
       level is refused and nothing changes */
    if (!holdOrder(p, POLICY_IDS.map(id => ({ id, value: null })))) { showToast('Setting was not changed', holdWhy || GENERIC_WHY, 'warning'); return; }
    POLICY_IDS.forEach(id => setPolicy(p, id, null)); save();
    PM51.toast('Saved', `${p.name} follows the shared auto-switch settings.`);
  });
  /* Refine 3 (Jared: "the add a new service pop up menu is not at all sufficient"). Add a service is the whole
     catalogue, grouped by how you pay, with a search and one next step per service. The form for a service that is
     not in the catalogue is its last row, so nothing that was offered before is gone. */
  const ADD_GROUPS = [
    { id: 'plan', label: 'Plans you already pay for' },
    { id: 'use', label: 'Pay as you go' },
    { id: 'own', label: 'Free, or on your own computer' }
  ];
  function addRow(p) {
    const fresh = p.status === 'setup' || p.status === 'not-installed';
    return `<div class="rf-add-row" data-rf-add-text="${a(`${p.name} ${p.connect || ''} ${p.vendor || ''} ${p.product || ''}`.toLowerCase())}">
      <span class="resource-avatar rf-add-mark">${h(PM51.initials(p.name))}</span>
      <span class="rf-add-copy"><b class="rf-add-name">${h(p.name)}</b><small class="rf-add-how">${h(p.connect || '')}</small></span>
      <span class="rf-add-state">${PM51.status(plain(p))}</span>
      ${PM51.btn({ label: fresh ? 'Set up' : 'Open', small: true, action: 'pm51-providers-add-pick', data: { provider: p.id, setup: fresh ? '1' : '' } })}
    </div>`;
  }
  function addSheet() {
    const groups = ADD_GROUPS.map(g => {
      const list = all().filter(p => (p.bill || 'own') === g.id);
      return list.length ? `<section class="rf-add-group"><h4 class="rf-add-title">${h(g.label)}<i class="rf-add-n">${list.length}</i></h4>${list.map(addRow).join('')}</section>` : '';
    }).join('');
    PM51.panel({
      title: 'Add a service', icon: 'plus', width: 760, cls: 'rf-add-panel', closeLabel: 'Close',
      body: `<div class="rf-add">
        <div class="rf-add-search"><input type="search" class="rf-add-input" placeholder="Search services" aria-label="Search services" data-action="pm51-providers-add-filter" autocomplete="off"/></div>
        ${groups}
        <p class="rf-add-none" hidden>No service by that name.</p>
        <section class="rf-add-group rf-add-other"><h4 class="rf-add-title">Not in the list</h4>
          <div class="rf-add-row"><span class="resource-avatar rf-add-mark">${icon('plus')}</span><span class="rf-add-copy"><b class="rf-add-name">Another service</b><small class="rf-add-how">A server that speaks the OpenAI format, a sign-in, a key or a command-line tool</small></span><span class="rf-add-state"></span>${PM51.btn({ label: 'Add…', small: true, action: 'pm51-providers-add-custom' })}</div>
        </section>
      </div>`
    });
    requestAnimationFrame(() => { const i = document.querySelector('.rf-add-panel .rf-add-input'); if (i) i.focus({ preventScroll: true }); });
  }
  PM51.on('providers-add', addSheet);
  PM51.onInput('providers-add-filter', el => {
    const q = String(el.value || '').trim().toLowerCase(), box = el.closest('.rf-add'); if (!box) return;
    let shown = 0;
    box.querySelectorAll('.rf-add-group:not(.rf-add-other)').forEach(g => {
      let n = 0;
      g.querySelectorAll('.rf-add-row').forEach(r => { const hit = !q || (r.getAttribute('data-rf-add-text') || '').includes(q); r.hidden = !hit; if (hit) n++; });
      g.hidden = !n; shown += n;
    });
    const none = box.querySelector('.rf-add-none'); if (none) none.hidden = shown > 0;
  });
  PM51.on('providers-add-pick', el => {
    const p = find(el.dataset.provider); if (!p) return;
    const setup = !!el.dataset.setup;
    state.selectedProvider = p.id; closeOverlay(false); save();
    /* "Set up" goes straight on to the service's own first step (install, sign in, key or address) */
    if (setup) window.setTimeout(() => { const b = document.querySelector('#pm-settings-root #provider-roster ~ .pm51-detail .pm51-detail-actions .btn.primary'); if (b) b.click(); }, 80);
  });
  PM51.on('providers-add-custom', () => openDialog({
    title: 'Add another service', subtitle: 'For a service that is not in the list, such as a server that speaks the OpenAI format.',
    body: PM51.form([
      { label: 'Service name', name: 'name', placeholder: 'e.g. My model server', autofocus: true, full: true },
      { label: 'How it connects', name: 'kind', type: 'select', choices: ['API key', 'Sign in', 'Address on your network', 'Command-line tool'] },
      { label: 'Address', name: 'address', placeholder: 'Only for services on your network' }
    ]),
    saveLabel: 'Add service',
    onSave: data => {
      const name = String(data.name || '').trim(); if (!name) { PM51.toast('Give the service a name', 'Something you will recognise in the list.', 'info'); return false; }
      const kind = data.kind === 'Address on your network' ? 'URL' : data.kind === 'Command-line tool' ? 'CLI' : data.kind === 'Sign in' ? 'Account' : 'API';
      const id = uid('service', name);
      const p = { id, name, kind, bill: kind === 'API' ? 'use' : 'own', connect: kind === 'URL' ? (data.address || 'An address on your network') : kind === 'CLI' ? 'Installs on your server' : kind === 'Account' ? 'Sign in' : 'API key', status: kind === 'CLI' ? 'not-installed' : 'setup', statusLabel: kind === 'CLI' ? 'Not installed' : 'Not set up', installed: kind !== 'CLI', signedIn: false, version: '', installSource: kind === 'CLI' ? 'Official provider installer' : 'No install needed', defaultAccount: '', product: 'Added by you', nextAction: kind === 'CLI' ? 'install' : kind === 'URL' ? 'address' : kind === 'Account' ? 'signin' : 'apikey', signIn: kind === 'URL' ? [['address', 'Enter address']] : kind === 'Account' ? [['signin-browser', 'Sign in in the browser']] : [['apikey', 'Enter API Key']], readiness: { installed: kind !== 'CLI', signedIn: false, accountChosen: kind === 'URL', modelsReady: false }, lastCheck: kind === 'CLI' ? 'Install first' : 'Not checked', accounts: [], models: [], windows: {}, routing: EMPTY_ROUTING(), diagnostics: [], props: {}, address: kind === 'URL' ? (data.address || '') : undefined };
      state.providers.push(p); state.selectedProvider = id; save(); PM51.toast('Service added', `${name} is ready to set up.`);
    }
  }));
  PM51.on('providers-install', el => {
    const p = prov(el); const server = (PM51.s().serverProject?.servers || []).find(s => s.default)?.name || 'your server';
    PM51.panel({
      title: `Install ${p.name}`, subtitle: `Puppet Master installs it on ${server}, only from ${p.vendor || 'the provider'}'s official installer.`, icon: 'download',
      body: PM51.panelSection('What happens', PM51.steps([
        { title: 'Download from the official provider', desc: 'Never from a third-party mirror.' },
        { title: `Install on ${server}`, desc: 'Takes about a minute. You can keep working.' },
        { title: 'Check the version', desc: 'Then you sign in here.' }
      ])) + PM51.note('Nothing installs until you choose Install.'),
      primaryLabel: 'Install', onPrimary: () => example('Install requested', `Example data only. ${p.name} was not installed in this preview.`)
    });
  });
  PM51.on('providers-signin', el => signInFlow(prov(el), el));
  PM51.on('providers-add-account', el => { closeOverlay(false); signInFlow(prov(el), el, `Add an account to ${prov(el).name}`); });
  PM51.on('providers-apikey', el => { const [p, acc] = acct(el); apiKeyPanel(p, acc); });
  PM51.on('providers-address', el => addressPanel(prov(el)));
  PM51.on('providers-turn-on', el => turnOn(prov(el)));
  PM51.on('providers-check', el => checkPanel(prov(el)));
  PM51.on('providers-routes', () => PM51.panel({
    title: 'Free routes', subtitle: 'Turn routes on or off. They are tried in this order.', icon: 'route',
    body: PM51.panelSection('Routes', PM51.rows(routes().map(r => ({ label: routeName(r), help: r.limit, pill: PM51.status(routeStatus(r)), control: PM51.toggle(!!r.enabled, { action: 'pm51-providers-route-toggle', data: { route: r.id }, label: routeName(r) }) })))),
    primaryLabel: 'Done', onPrimary: () => save()
  }));
  PM51.on('providers-route', el => routePanel(routeById(ds(el, 'route'))));
  PM51.on('providers-route-toggle', el => {
    const r = routeById(ds(el, 'route')); r.enabled = !r.enabled;
    if (r.enabled) { if (r.status === 'disabled') r.status = r.models.length ? 'active' : 'attention'; if (!r.priority) r.priority = Math.max(0, ...routes().map(x => x.priority || 0)) + 1; if (!r.models.length) r.signIn = 'Sign in to finish setup'; }
    else r.status = 'disabled';
    syncFree(); el.classList.toggle('on', r.enabled); el.setAttribute('aria-checked', r.enabled ? 'true' : 'false');
    const status = el.closest('.pm51-row')?.querySelector('.pm51-status'); if (status) status.outerHTML = PM51.status(routeStatus(r));
    save();
  });
  PM51.on('providers-route-check', el => { const r = routeById(ds(el, 'route')); PM51.check({ title: `Check ${routeName(r)}`, steps: [{ title: 'Sign-in present', desc: r.signIn }, { title: 'Models listed', desc: r.models.join(', ') || 'None yet', status: 'Example', tone: 'info' }, { title: 'One small request', desc: `Within the limit: ${r.limit}`, status: 'Example', tone: 'info' }] }); });
  PM51.on('providers-opencode-control', el => {
    const what = ds(el, 'what');
    if (what === 'detach') { PM51.confirm('Stop managing this server?', 'Puppet Master stops starting, restarting and updating it. The server keeps running, and you can attach to it again.', 'Stop managing', () => example('Detach requested')); return; }
    example({ reconnect: 'Reconnect requested', restart: 'Restart requested', discovery: 'Model list refresh requested' }[what] || 'Requested');
  });
  PM51.on('providers-opencode-add', () => {
    const p = find('opencode'); if (!p) return;
    PM51.panel({
      title: 'Add an OpenCode server', subtitle: 'OpenCode on your computer', icon: 'server',
      body: PM51.panelSection('Choose one', PM51.list(p.signIn.map(([way, label]) => ({ title: label, meta: SIGNIN_HELP[way], action: 'pm51-providers-oc-way', data: { way, label }, end: icon('arrowRight') })))),
    });
  });
  PM51.on('providers-oc-way', el => { const p = find('opencode'); if (!p) return; closeOverlay(false); window.setTimeout(() => signInPanel(p, ds(el, 'way'), ds(el, 'label')), 220); });

  /* Priority is edited in place: the accordion re-renders through PM51.refresh and stays open. */
  PM51.on('providers-account-move', el => {
    const [p, acc] = acct(el); if (!acc) return;
    const order = orderOf(p); const i = order.indexOf(acc.id); const to = i + Number(ds(el, 'dir'));
    if (i < 0 || to < 0 || to >= order.length) return;
    order.splice(i, 1); order.splice(to, 0, acc.id);
    recompute(p); save();
    PM51.toast('Order changed', `${acc.nickname} is now ${ordinal(to + 1)} in the order.`);
  });
  PM51.on('providers-account-next', el => {
    const [p, acc] = acct(el); if (!acc) return;
    PM51.s().o55NextAccount = { provider: p.id, account: acc.id }; saveState();
    PM51.toast('Next run uses this account', `${acc.nickname} (${p.name}) is used for the next run, then the usual order returns.`);
  });
  PM51.on('providers-account-signin', el => { const [p, acc] = acct(el); signInFlow(p, el, acc ? `Sign in again · ${acc.nickname}` : undefined); });
  PM51.on('providers-account-signout', el => {
    const [p, acc] = acct(el); if (!acc) return;
    PM51.confirm(`Sign out of ${acc.nickname}?`, 'Puppet Master stops using this account until you sign in again. Its place in the order is kept.', 'Sign out', () => {
      acc.active = false; acc.health = 'Signed out'; acc.usage = { text: 'Sign in again to use it', windows: {} };
      recompute(p); save(); PM51.toast('Signed out', `${acc.nickname} is no longer used.`);
    });
  });
  PM51.on('providers-account-remove', el => {
    const [p, acc] = acct(el); if (!acc) return;
    PM51.confirm(`Remove ${acc.nickname}?`, 'Puppet Master forgets this account. You can sign in again later.', 'Remove', () => {
      p.accounts = p.accounts.filter(x => x.id !== acc.id); routingOf(p).accountOrder = orderOf(p).filter(x => x !== acc.id);
      const open = PM51.s().open; if (open) delete open[accKey(p, acc)];
      recompute(p); save(); PM51.toast('Account removed', `${acc.nickname} was removed from ${p.name}.`);
    }, true);
  });
  PM51.onChange('providers-account-model-default', el => {
    const [p, acc] = acct(el); if (!acc) return;
    if (!accModelOn(acc, el.value)) { PM51.toast('Turn that model on first', 'Only models that are on for this account can be its default.', 'info'); return; }
    acc.defaultModel = el.value; recompute(p); save();
    PM51.toast('Default model changed', `${acc.nickname} now uses ${modelName(p, el.value)} by default.`);
  });
  PM51.on('providers-account-model', el => {
    const [p, acc] = acct(el); if (!acc) return;
    const m = accModel(acc, ds(el, 'model')); if (!m) return;
    m.enabled = !m.enabled;
    if (!m.enabled && acc.defaultModel === m.id) acc.defaultModel = (accEnabled(p, acc)[0] || {}).id || '';
    if (!m.enabled && acc.props[ACCOUNT_MODEL] === modelValue(p, m)) delete acc.props[ACCOUNT_MODEL];
    if (m.enabled && !acc.defaultModel) acc.defaultModel = m.id;
    recompute(p); save();
  });
  PM51.onChange('providers-account-region', el => { const [p, acc] = acct(el); if (!acc) return; acc.region = el.value; saveState(); PM51.toast('Saved', `${acc.nickname}: ${el.value}.`); });
  PM51.onChange('providers-entitlement', el => { prov(el).entitlement = el.value; saveState(); PM51.toast('Saved', `Copilot plan: ${el.value}.`); });
  PM51.onChange('providers-exhaustion', el => { const p = prov(el); routingOf(p).exhaustion = el.value; save(); PM51.toast('Saved', `When ${p.name} runs out: ${(RUNS_OUT[el.value] || [el.value])[0]}.`); });
  PM51.on('providers-refresh-models', el => example('Model list refresh requested', `Example data only. ${prov(el).name} was not contacted in this preview.`));
  PM51.on('providers-refresh-all', () => example('Model lists refresh requested', 'Example data only. No service was contacted in this preview.'));
  PM51.on('providers-rescan', () => example('Looking for installed apps', 'Example data only. Nothing on your server was searched in this preview.'));
  PM51.on('providers-export', el => PM51.panel({
    title: 'Export a report without keys', subtitle: prov(el).name, icon: 'download',
    body: PM51.panelSection('What is included', PM51.kv([['Readiness', 'Install, sign-in, account, and model state'], ['Diagnostic notes', 'As shown under More options'], ['Keys and passwords', 'Never included'], ['Account names', 'Replaced with placeholders']])),
    primaryLabel: 'Save report', onPrimary: () => example('Report ready', 'Example data only. No file was written in this preview.')
  }));
  PM51.on('providers-diagnostics', el => {
    const p = ds(el, 'provider') ? byId(ds(el, 'provider')) : null;
    PM51.check({ title: p ? `${p.name} diagnostics` : 'Check every service', steps: p ? [
      { title: 'Settings readable', desc: 'Accounts, models, and routing resolved' },
      { title: 'Keychain reachable', desc: 'On your server', status: 'Example', tone: 'info' },
      { title: 'Service answers', desc: 'One small request', status: 'Example', tone: 'info' }
    ] : [
      { title: 'Services listed', desc: `${countText(all().length, 'service')} in this project` },
      { title: 'Ready services', desc: `${all().filter(x => plain(x) === 'Ready').length} signed in with models available` },
      { title: 'Need a step', desc: `${all().filter(x => /^Needs/.test(plain(x))).length} need a sign-in or a seat` },
      { title: 'Free routes', desc: `${routesOn()} of ${routes().length} on` },
      { title: 'Keychain reachable', desc: 'On your server', status: 'Example', tone: 'info' }
    ] });
  });
  /* "Quota and budget console" (ai.usage.quota-management, "one place to review and adjust every quota and execution-
     budget control together"): every switch level, budget and warning in one panel, each with its value now and a way
     to its own row. Its row sits on Usage & budgets and routed to that same tab, so it did nothing (A2 B-7). */
  const CONSOLE = [
    ['When an account runs low', 'providers-switch-accounts'],
    ['When a whole service is down', 'providers-switch-services'],
    ['Budgets', 'providers-budgets'],
    ['Warnings', 'providers-warnings']
  ];
  PM51.style(`
    #pm-settings-portals .o55-console-row, .o55-console-row { display: grid; grid-template-columns: minmax(0, 1fr) auto auto; align-items: center; gap: 10px; padding: 7px 0; border-top: 1px solid var(--k3-line); font-size: 12.5px; }
    .o55-console-row:first-child { border-top: 0; }
    .o55-console-label { color: var(--k3-text-1); min-width: 0; }
    .o55-console-value { color: var(--k3-text-2); text-align: right; }
  `);
  PM51.on('providers-console', () => {
    const byId = (PM51.placement && PM51.placement.byId) || {};
    const own = all().reduce((n, p) => n + ((p.props && p.props[SW_ID] != null && p.props[SW_ID] !== '') ? 1 : 0), 0);
    const ownAcc = all().reduce((n, p) => n + (p.accounts || []).filter(acc => acc.props && acc.props[SW_ID] != null && acc.props[SW_ID] !== '').length, 0);
    const body = CONSOLE.map(([title, sid]) => {
      const ids = Object.keys(byId).filter(id => byId[id] && byId[id].section === sid);
      const rows = ids.map(id => { const f = findSettingGlobal(id); if (!f) return ''; const v = settingValue(f.setting);
        return `<div class="o55-console-row" data-setting-id="${a(id)}"><span class="o55-console-label">${h(PM51.rowLabel(f.setting))}</span><span class="o55-console-value">${h(PM51.valueText(f.setting, v))}</span><button type="button" class="o55-textbtn" data-action="o55-reveal" data-setting="${a(id)}"><span>Change</span>${icon('arrowRight')}</button></div>`; }).join('');
      return rows ? PM51.panelSection(title, rows) : '';
    }).join('') + PM51.note(own || ownAcc ? `${own ? countText(own, 'service') : ''}${own && ownAcc ? ' and ' : ''}${ownAcc ? countText(ownAcc, 'account') : ''} switch at a level of ${own + ownAcc === 1 ? 'its' : 'their'} own, set inside ${own + ownAcc === 1 ? 'it' : 'each one'} under Services.` : 'No service or account has a switch level of its own; they all follow these.');
    PM51.panel({ title: 'Quota and budget console', subtitle: 'Every limit, budget and warning, in one place', icon: 'gauge', body });
  });
  PM51.on('providers-reset', () => PM51.confirm('Reset services to the example defaults?', 'Accounts, model choices, and routes go back to the example defaults. Settings on the other tabs are kept.', 'Reset', () => {
    state.providers = clone(D.providers); state.freeRoutes = clone(D.freeRoutes); state.selectedProvider = state.providers[0]?.id || null; delete state.accountModels; migrate(); save(); PM51.toast('Services reset', 'The example defaults are back.');
  }, true));
  PM51.on('providers-help', () => PM51.panel({
    title: 'How AI services work', icon: 'info',
    body: PM51.panelSection('In short', '<p class="pm51-ps-text">A service is the company or program that does the thinking. Install it if it needs installing, sign in or paste a key, and its models appear.</p>')
      + PM51.panelSection('Plans and pay as you go', '<p class="pm51-ps-text">A monthly plan (Claude, ChatGPT, Antigravity, Grok Build, Muse Code and the coding plans) and the same company\'s pay-as-you-go API (Anthropic API, Gemini API, xAI API, Meta Model API) are separate services with separate bills. Add the ones you pay for.</p>')
      + PM51.panelSection('Getting it ready', PM51.kv([['Install', 'Only services that run on your server install, and only from the official provider after you choose Install.'], ['Sign in', 'A browser sign-in, an API key, or an address on your network.'], ['Account in use', 'Accounts are tried in the order you set. When the first runs out, the next takes over.'], ['Models', 'The list comes from the service once you are signed in. You choose which ones each account may use.']]))
      + PM51.panelSection('Free Models', '<p class="pm51-ps-text">Free Models groups free and free-limited services. It keeps no keys of its own: each route signs in with its own service. Limits can change without notice, so routes are tried in order and skipped when they run out.</p>')
  }));
})();
