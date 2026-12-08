import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = (
    'layer/core.css', 'layer/np.css', 'layer/core.js', 'layer/words.js',
    'layer/rules.js', 'layer/flow.js', 'layer/np.js', 'layer/parts.js',
    'layer/np-ui.js', 'layer/work.js', 'layer/chat.js', 'layer/fix.css',
    'concepts/c.css', 'concepts/c.js', 'concepts/c-v3.css', 'concepts/c-v3.js',
    'layer/boot.js',
)
REDUCED = ':is(html[data-motion="reduced"], html[data-reduced-motion="1"])'


def sheet_id(part):
    return 'pm-projects-' + part.replace('/', '-').replace('.', '-')


def replace(source, old, new, need):
    need(source.count(old) == 1, f'projects layer: expected one {old!r}')
    return source.replace(old, new, 1)


def splice(source, left, right, inserted, need):
    need(source.count(left) == source.count(right) == 1,
         f'projects layer: expected one section from {left!r} to {right!r}')
    start, end = source.index(left), source.index(right)
    need(start < end, f'projects layer: incorrect section order for {left!r}')
    return source[:start] + inserted + source[end:]


def part_text(part, need):
    source = (ROOT / part).read_text(encoding='utf-8')
    if part == 'layer/core.js':
        source = replace(source, "function concept(id, def) { CONCEPTS[id] = def; if (S.opt === id && S.world) mount(id); }",
                         "function concept(id, def) { CONCEPTS[id] = def; }", need)
        source = replace(source, "if (id === 'before' || !CONCEPTS[id]) { S.opt = id; report('state'); return; }",
                         'if (!CONCEPTS[id]) return;', need)
        source = replace(source, "    report('state');\n", '', need)
        source = replace(source, """      if (W.PM_PAGES) W.PM_PAGES.go('settings');
    },
    /* cmd.project.archive""", """      if (section) openSettings('system', 'backup');
      else openProjectSettings(id, 'projects', 'project-settings');
    },
    /* cmd.project.archive""", need)
        source = replace(source, """      if (W.PM_PAGES) W.PM_PAGES.go('settings');
    },
    /* the copied settings""", """      openProjectSettings(id, 'system', 'settings-transfer');
    },
    /* the copied settings""", need)
        source = splice(source, '  /* host-facing actions from the review strip */',
                        '  S.world = freshWorld(S.scenario);', '''  function openSettings(domain, workspace) {
    if (!W.PM_PAGES) return;
    W.PM_PAGES.go('settings');
    W.PM12_KIMI?.navigate(domain, workspace);
  }

  function openProjectSettings(id, domain, workspace) {
    setActive(id);
    W.queueMicrotask(() => {
      if (W.PM7_SETTINGS_TOME?.project()?.id === id) openSettings(domain, workspace);
    });
  }

  function setScenario(scenario) {
    S.scenario = scenario;
    S.world = freshWorld(scenario);
    mount('c');
  }

''', need)
        source = replace(source, 'rerender, config, setLook, report, act', 'rerender, openSettings, setScenario', need)
    elif part == 'layer/core.css':
        source = replace(source, f'{REDUCED} :is(.pjx-dlg-back, .pjx-dlg, .pjx-choice, .pjx-root *)',
                         f'{REDUCED} :is(.pjx-dlg-back, .pjx-dlg, .pjx-choice), '
                         f'{REDUCED} #panel-projects .pjx-root :where(*)', need)
        source = replace(source, 'html[data-pjx] body #rsStage', 'html[data-pjx] body.pjx-page-active #rsStage', need)
    elif part == 'layer/chat.js':
        source = replace(source, '''    const send = () => PJX.emit('need-chat', { id, kind });
    if (PJX.S.mounted !== 'c') { PJX.config({ opt: 'c' }); setTimeout(send, 120); } else setTimeout(send, 30);''',
                         "    setTimeout(() => PJX.emit('need-chat', { id, kind }), 30);", need)
    elif part == 'layer/work.js':
        source = replace(source, "    if (W.PM_PAGES) W.PM_PAGES.go('settings');",
                         "    PJX.openSettings('system', 'servers');", need)
        source = replace(source, "() => goSettings(), { key: 'wk:whysettings'",
                         "() => { dlg.close('settings'); goSettings(); }, { key: 'wk:whysettings'", need)
    elif part == 'concepts/c.css':
        source = replace(source, f'{REDUCED} #pjxc *, {REDUCED} #pjxc',
                         f'{REDUCED} #panel-projects #pjxc :where(*), {REDUCED} #panel-projects #pjxc', need)
        source = replace(source, 'reduce) { #pjxc *, #pjxc',
                         'reduce) { #panel-projects #pjxc :where(*), #panel-projects #pjxc', need)
        source = replace(source, '.pjxc-why:hover span:last-child', '.pjxc-why:hover .pjxc-why-text', need)
    elif part in ('layer/np-ui.js', 'concepts/c.js'):
        source = replace(source, "h('span', { text: pr.text })", "h('span.pjxc-why-text', { text: pr.text })", need)
        if part == 'layer/np-ui.js':
            source = replace(source, 'Settings › Server & Project Location', 'Settings › Servers & Remote Access', need)
        else:
            source = splice(source, "    /* the review strip's v2 moments", '    /* Finish setting up a backup:', '', need)
            source = replace(source, "if (W.PM_PAGES) W.PM_PAGES.go('settings'); } })) : null;",
                             "PJX.openSettings('ai', 'providers'); } })) : null;", need)
            source = replace(source, "if (W.PM_PAGES) W.PM_PAGES.go('settings'); } })]",
                             "PJX.openSettings('system', 'servers'); } })]", need)
            source = library(source, need)
    elif part == 'layer/boot.js':
        source = splice(source, '/* Projects concepts', '(function (W)', '', need)
        source = splice(source, '    try { if (W.PM_PAGES.current', '    PJX.mount(PJX.S.opt);', '', need)
        source = replace(source, '    PJX.mount(PJX.S.opt);', "    PJX.mount('c');", need)
        source = replace(source, "    PJX.report('ready');\n", '', need)
        source += '\n' + (ROOT / 'tools' / 'pm7_run.js').read_text(encoding='utf-8')
    return source


def library(source, need):
    helper = (ROOT / 'tools' / 'pm7_library.js').read_text(encoding='utf-8')
    source = replace(source, '  const SHOWS = [', helper + '  const SHOWS = [', need)
    source = replace(source, "    if (p.active) return { key: pr.key, text: 'Open now'",
                     """    if (p.activity?.runState && pr.source === 'activity') return {
      key: pr.key, text: (p.active ? 'Open now · ' : '') + pr.word, tone: t, word: pr.word,
    };
    if (p.active) return { key: pr.key, text: 'Open now'""", need)
    source = replace(source, "    { id: 'working', label: 'Working', icon: 'play' },", """    { id: 'working', label: 'Working', icon: 'play' },
    { id: 'idle', label: 'Idle', icon: 'clock' },
    { id: 'paused', label: 'Paused', icon: 'pause' },
    { id: 'error', label: 'Error', icon: 'warning' },""", need)
    source = replace(source, "{ id: 'name', label: 'Name', icon: 'list-view' }];",
                     "{ id: 'name', label: 'Name', icon: 'list-view' }, { id: 'status', label: 'Status', icon: 'activity' }];", need)
    source = replace(source, "q: '', show: 'all', order: 'recent', archivedOpen:",
                     "q: '', show: 'all', order: 'recent', stack: 'all', refreshing: false, archivedOpen:", need)
    source = replace(source, "      local: (p) => p.where.kind === 'local',", """      idle: (p) => shellStatus(p) === 'idle',
      paused: (p) => shellStatus(p) === 'paused',
      error: (p) => shellStatus(p) === 'error',
      local: (p) => p.where.kind === 'local',""", need)
    source = replace(source, '    const sort = C.order', '''    const byStatus = (p) => {
      const i = SHELL_STATUS.indexOf(shellStatus(p));
      return i === -1 ? SHELL_STATUS.length : i;
    };
    const sort = C.order === 'status' ? (a, b) => (byStatus(a) - byStatus(b)) || (a.openedRank - b.openedRank) :
      C.order''', need)
    source = replace(source, 'const pin = (a, b) => (needsYou(b)', "const pin = C.order === 'status' ? sort : (a, b) => (needsYou(b)", need)
    source = replace(source, "const L = PJX.listed().filter((p) => p.lifecycle !== 'recovery').filter(hit).filter(show);",
                     "const L = PJX.listed().filter((p) => p.lifecycle !== 'recovery').filter(hit).filter(show).filter(hasStack);", need)
    source = replace(source, 'PJX.archived().filter(hit).filter(show).sort(sort)',
                     'PJX.archived().filter(hit).filter(show).filter(hasStack).sort(sort)', need)
    source = replace(source, "const filtering = !!q || C.show !== 'all';",
                     "const filtering = !!q || C.show !== 'all' || C.stack !== 'all';", need)
    source = replace(source, "E.filterBtn.toggleAttribute('data-on', C.show !== 'all' || C.order !== 'recent');",
                     "E.filterBtn.toggleAttribute('data-on', C.show !== 'all' || C.order !== 'recent' || C.stack !== 'all');", need)
    source = replace(source, "C.q = ''; C.show = 'all'; render(); E.search.focus();",
                     "clearLibraryFilters(); E.search.value = ''; E.search.focus();", need)
    source = replace(source, "      { label: 'Order', items:", """      { label: 'Stack', items: STACKS.map(([id, label]) => ({ label, icon: 'code', meta: id === C.stack ? 'Shown' : null,
        run: () => { C.stack = id; render(); } })) },
      { items: [
        { label: 'Refresh', icon: 'refresh', disabled: C.refreshing ? 'A rescan is already running' : null, run: refreshLibrary },
        { label: 'Clear search and filters', icon: 'reset', run: clearLibraryFilters },
      ] },
      { label: 'Order', items:""", need)
    return source


def apply(text, need):
    blocks = []
    for part in PARTS:
        tag = 'style' if part.endswith('.css') else 'script'
        id_ = sheet_id(part)
        source = part_text(part, need)
        need(f'</{tag}' not in source.lower(), f'projects layer: closing {tag} in {part}')
        need(f'id="{id_}"' not in text, f'projects layer: duplicate {id_}')
        blocks.append(f'<{tag} id="{id_}">\n{source}\n</{tag}>')
    return replace(text, '\n</body>', '\n' + '\n'.join(blocks) + '\n</body>', need)


def syntax_check(built):
    errors = []
    for part in PARTS:
        if not part.endswith('.js'):
            continue
        script = re.search(fr'<script id="{sheet_id(part)}">(.*?)</script>', built, re.S)
        if script is None:
            errors.append(f'projects layer: missing script {part}')
            continue
        result = subprocess.run(['node', '--check'], input=script.group(1), capture_output=True, text=True)
        if result.returncode:
            errors.append(f'projects layer: {part}: {result.stderr.strip()}')
    return errors
