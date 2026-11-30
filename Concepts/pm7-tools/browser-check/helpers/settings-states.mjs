// The state a Settings cell records its rows in: the rail's domain label cut to 28 characters, then the
// workspace tab's own words (`${label} › ${ws.label}`, walkSettings). The cut is taken from what the rail
// draws at that width, so the same workspace is named differently at another width -- "General" at 860,
// "General Appearance, desktop" above -- and a cell's baseline holds whichever name its own recording saw.
//
// A retired row's anchors are that state's other rows, so picking the state by the two names today's cells
// hold turns a new width's (or a re-recorded) baseline into "state not reached" on every listed entry, a red
// cell on a correct page. Pick it by the workspace suffix instead.
export const APP_INPUT = ' › App & Input';
export const appInputState = (base) => Object.keys(base || {}).find((k) => k.endsWith(APP_INPUT)) || '';
