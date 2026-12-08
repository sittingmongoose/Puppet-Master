const STACKS = [
  ['all', 'All stacks', null],
  ['rust', 'Rust', /\brust\b/i],
  ['sveltekit', 'SvelteKit', /\bsveltekit\b/i],
  ['postgres', 'Postgres', /\bpostgres(?:ql)?\b/i],
  ['docker', 'Docker', /\bdocker\b/i],
  ['jsts', 'JS/TS', /\b(?:javascript|typescript|[jt]s|next\.js|node\.js|nest)\b/i],
  ['python', 'Python', /\bpython\b/i],
  ['csharp', 'C#', /(?:^|\W)c#(?:\W|$)/i],
];
const SHELL_STATUS = ['working', 'idle', 'paused', 'error'];
function shellStatus(project) {
  if (project.where.missing || ['blocked', 'failed', 'offline', 'error'].includes(PJX.primary(project).key)) return 'error';
  return project.activity?.key;
}
function hasStack(project) {
  const re = STACKS.find(([id]) => id === C.stack)?.[2];
  return !re || (project.stack || []).some((entry) => re.test(entry));
}
function clearLibraryFilters() {
  C.q = ''; C.show = 'all'; C.stack = 'all'; C.order = 'recent';
  render();
}
function refreshLibrary() {
  if (!C || C.refreshing) return;
  C.refreshing = true;
  announce('Refreshing the project list');
  later(() => {
    C.refreshing = false;
    const projects = PJX.all().filter((p) => p.lifecycle !== 'recovery');
    const missing = projects.filter((p) => p.where.missing).length;
    const title = 'Rescanned ' + projects.length + ' project' + (projects.length === 1 ? '' : 's');
    const result = missing ? missing + (missing === 1 ? ' is' : ' are') + ' missing a folder.' : 'No project folders are missing.';
    PJX.toast(title, result, 'info');
    render();
  }, PJX.reduced() ? 0 : 800);
}
