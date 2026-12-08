(function (W) {
  'use strict';
  const owner = W.PM_DEMO, projects = W.PJX;
  if (!owner || !projects) return;
  const show = new Map(Object.entries({
    pending: ['pending', 'Ready', 'Ready to run', false],
    compiling: ['working', 'Running', 'Compiling seam graph · just now', true],
    running: ['working', 'Running', 'Lanes progressing · just now', true],
    attention_required: ['waiting', 'Needs Attention', 'Waiting on a package gate — approve it in the Orchestrator', true],
    paused: ['paused', 'Paused', 'Resume from the Orchestrator', true],
    blocked: ['blocked', 'Blocked', 'Open the Orchestrator for the safe-point retry', true],
    recovering: ['recovering', 'Recovering', 'Recovering node n-19 from safe point · just now', true],
    degraded: ['warning', 'Degraded', 'Finished degraded — evidence linked in the Orchestrator', false],
    complete: ['complete', 'Complete', 'PR ready in Source Control', false],
  }));
  function draw(state) {
    const project = projects.get('tastebook'), row = show.get(state);
    if (!project || project.lifecycle !== 'listed' || !row || project.activity.runState === state) return;
    const [key, label, detail, live] = row;
    project.activity = {
      key, word: 'Run #47 · ' + label, text: 'Run #47 · ' + detail, at: 'just now', runs: live ? 1 : 0, runState: state,
    };
    projects.emit('change', { why: 'run-state', id: project.id });
  }
  function snapshot(payload) {
    if (!payload || (payload.id && payload.id !== 'pcr-47')) return;
    let state = String(payload.state || payload.status || '').toLowerCase();
    if (state === 'pending-launch') state = 'pending';
    if (state === 'executing') state = 'running';
    if (payload.stage && (state === 'running' || state === 'compiling')) {
      if (!owner.state.clock.playing) state = 'paused';
      else if (Object.values(owner.state.run.gates).some((gate) => gate.state === 'attention_required')) state = 'attention_required';
    }
    draw(state);
  }
  owner.on('run.state', snapshot);
  owner.on('run.gate', (gate) => {
    if (gate?.id && gate.id !== owner.data.run.gate.id) return;
    if (gate?.state === 'approved' || gate?.state === 'declined') {
      const { id, stage } = owner.state.run;
      snapshot({ id, state: stage, stage });
    } else draw('attention_required');
  });
  const { id, stage } = owner.state.run;
  snapshot({ id, state: stage, stage });
})(window);
