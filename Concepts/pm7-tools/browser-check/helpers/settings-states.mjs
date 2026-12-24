// The state a Settings cell records its rows in: the chapter's and workspace's own ids and, when the workspace
// draws tabs, the manager tab's own id (`data-domain`, `data-workspace`, `data-tab`) — "general › app-input",
// "code › testing › history"; the stage-wide home visit is "home". The words the rail and tabs draw change with
// wording and width; these ids do not.
//
// A retired row's anchors are that state's other rows, so pick the App & Input workspace state by its own key.
export const APP_INPUT = 'general › app-input';
export const appInputState = (base) => Object.keys(base || {}).find((k) => k === APP_INPUT) || '';
