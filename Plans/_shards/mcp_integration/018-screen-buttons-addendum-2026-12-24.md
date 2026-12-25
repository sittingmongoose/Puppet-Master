# Shard 018: Screen buttons addendum (2026-12-24)

Source: `Plans/MCP_Integration.md`

Source lines: L3169-L3370

Source SHA256: `7ff219b4320da2ff35580fb2664066127851bf0e1806c33714fbf963dabf72c2`

---

## Screen buttons addendum (2026-12-24)

### MI-066 - Sign Out Of An MCP Server

```yaml
plan_unit_id: MI-066
unit_type: command_contract
status: accepted
owner_doc: Plans/MCP_Integration.md
canonical_text: >-
  Sign out in the details of a server sends cmd.mcp.server.sign_out. It is the action of the row system.mcp.sign-out:
  it ends the saved sign-in and keeps the server, its settings and its switch.
  Tokens are shared by provider and scope (MI-013). So before the press the window names every other server that uses
  the same sign-in, and they are signed out with it. affected_server_ids carries every server that is
  signed out, the one whose button was pressed and each other one that the person saw named. When another
  server has begun to use the sign-in since, nothing happens and the new list is shown.
  The handler works in this order: it disconnects those servers, deletes the saved token, and only then asks the
  provider to revoke it, with the copy it still holds in memory. The person is signed out here from the second step
  on, whatever the provider does. When the provider confirms, the answer has revoked true. When it refuses, answers with
  an error, has no address for this, or does not answer within 10 seconds, the answer is succeeded with revoked false, and
  the window says: Signed out here. The service did not confirm it.
  When Puppet Master ends in the middle, a token that was already deleted stays deleted. If it was not deleted yet, the
  row still shows the sign-in and Sign out can be pressed again.
  Afterwards the row says Needs sign-in. The server does not connect again by itself before somebody signs in.
  A key that the person typed for a server is not a sign-in. It stays, and a server with only a key does not show
  Sign out.
  cmd.auth_profile.sign_out stays the sign-out of an account, of an AI service or of a code service, and is not used here.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [MI-013, MI-065]
unblocks: []
acceptance_criteria:
  - "Two servers share one sign-in and Sign out is pressed on one: the window names the other first, and after the yes both say Needs sign-in. Wrong: the other goes on with the token, or stops without a word."
  - "The provider answers the revocation with an error 500, and in a second case with 404: the token is gone here both times and revoked is false. Wrong: the sign-in stays because the provider refused."
  - "The provider is silent: after 10 seconds the window says that the service did not confirm it. Wrong: the token is deleted only after the answer."
  - "The app is ended right after the token was deleted: after the start the server says Needs sign-in. Wrong: it connects with the old token."
  - "After a restart the server is still in the list with its switch on. Wrong: it is deleted."
  - "A server that uses only a typed key has no Sign out. Wrong: Sign out deletes the key."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: sign_out_leaves_a_usable_token
reasoning_tier: standard
context_scope: mcp_sign_out
implementation_surfaces:
  - Plans/MCP_Integration.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 3"
preserved_exact_tokens:
  - "MI-066"
  - "cmd.mcp.server.sign_out"
  - "system.mcp.sign-out"
  - "revoked"
negative_constraints:
  - "Do not delete the server, its switch or a typed key with Sign out."
  - "Do not wait for the provider before the saved token is deleted."
owner_hints:
  - Plans/MCP_Integration.md
```

ContractRef: ContractName:Plans/MCP_Integration.md#MI-013, ContractName:Plans/MCP_Integration.md#MI-065, ContractName:Plans/UI_Command_Catalog.md#UCC-253

### MI-067 - Refresh The Sign-In Of A Server

```yaml
plan_unit_id: MI-067
unit_type: command_contract
status: accepted
owner_doc: Plans/MCP_Integration.md
canonical_text: >-
  Refresh a server sign-in in the details of a server sends cmd.mcp.server.refresh_sign_in. It is the action of the row
  system.mcp.oauth-refresh: it asks the service for a fresh token now, without a new sign-in by the person.
  The token is shared by provider and scope (MI-013). So a refresh counts for every server that uses the same sign-in, and
  the answer names them. It uses the compare-and-swap of MI-013: when another refresh is under way the press joins it.
  With the new token each of these servers tries once to connect if it is switched on here and is not connected. Switched on
  here means its own record and, with an open project, that project's difference. A server that belongs to another project,
  or that this one has switched off, is left alone.
  When the service refuses, the old token stays saved. A server that is not connected then says Needs sign-in. One that
  still works stays connected and says: Works for now. Sign in again soon. Refresh is greyed out for all of them, and Sign
  in again is offered, until somebody has signed in. That the service refused is kept beside the saved sign-in, so it also
  counts after a restart, and a new sign-in takes it away.
  When the service does not answer, the old token stays, nothing else changes, and the answer is unreachable. Refresh can
  be pressed again. Neither ends a connection that works.
  The button is greyed out for a server that has no saved sign-in, whose service gives no refresh, or whose service refused
  since the last sign-in, and says which of the three.
  The token is never shown or written to a log.
  cmd.mcp.server.reconnect connects with the token that is there, and cmd.authentication.start is a new sign-in. Neither
  does this.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [MI-013, MI-066]
unblocks: []
acceptance_criteria:
  - "A server says Needs sign-in and its saved sign-in can be refreshed: one press and it is connected, without a web page. Wrong: the person must sign in again."
  - "Two servers share the sign-in: the answer names both and both work with the new token. Wrong: the other one is thrown out."
  - "The other server is switched off for this project: it gets the new token and does not connect. Wrong: it is started here."
  - "The service refuses while one server is connected and one is not: the first goes on with its warning, the second says Needs sign-in, and Refresh is greyed out at both. Wrong: the working one is cut off, or Refresh asks the service again and again."
  - "The service refused and the app is started again: Refresh is still greyed out and says why. Wrong: it can be pressed and is refused once more."
  - "The service refuses: the old token is still saved and Sign in again is offered. Wrong: the sign-in is deleted."
  - "Two presses at once: one request to the service. Wrong: two, and one token overwrites the other."
  - "A server with only a typed key: greyed out, with the reason. Wrong: an error after the press."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: refresh_loses_a_valid_token
reasoning_tier: standard
context_scope: mcp_sign_in_refresh
implementation_surfaces:
  - Plans/MCP_Integration.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "wholeplan lane 2026-12-24: the row system.mcp.oauth-refresh had no command"
preserved_exact_tokens:
  - "MI-067"
  - "cmd.mcp.server.refresh_sign_in"
  - "system.mcp.oauth-refresh"
  - "compare-and-swap"
negative_constraints:
  - "Do not delete a token because a refresh failed."
owner_hints:
  - Plans/MCP_Integration.md
```

ContractRef: ContractName:Plans/MCP_Integration.md#MI-013, ContractName:Plans/MCP_Integration.md#MI-066, ContractName:Plans/UI_Command_Catalog.md#UCC-253

### MI-068 - Remove An MCP Server

```yaml
plan_unit_id: MI-068
unit_type: command_contract
status: accepted
owner_doc: Plans/MCP_Integration.md
canonical_text: >-
  Remove server in the details of a server sends cmd.mcp.server.remove. It takes the server off the list for good. Off, the
  switch, keeps it on the list.
  The question before it names the server, where it applies, how many tools go with it, and each project, Persona and skill
  that names it. The request carries expected_revision and the users the person saw in seen_user_refs. When either has
  changed since, nothing happens and the new question is shown.
  After the yes the handler first saves the server as switched off and ends the connection and the program it started. Then a
  key that the person typed for it is deleted from the credential store, unless another server uses the same one, and a saved
  sign-in that no other server uses is signed out in the order of MI-066. One that is shared stays for the others. The record
  of the server goes last, with its tools, its switch and the difference of every project. So no key is ever left behind that
  nothing names any more.
  A call that is running gets no answer any more and its tool result says that the server was removed. Projects, Personas
  and skills stay and show that a server is missing.
  It uninstalls no program and changes nothing in the list of another program that the server was imported from.
  A server that a plugin brings has no Remove server. Its details lead to the plugin. A server whose reach is profile or
  external is read-only here and has none either.
  An agent needs the person's yes in the same window. When Puppet Master ends in the middle, the record is either whole and
  switched off or gone, and Remove server can be pressed again.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [MI-065, MI-066]
unblocks: []
acceptance_criteria:
  - "A server that two projects use is removed: the question named both, and in both it is gone from the list. Wrong: one project still starts it."
  - "Two servers share a key and one is removed: the other still connects. Wrong: its key is gone."
  - "The program of the server runs: it is ended. Wrong: it runs on without an owner."
  - "The server was imported from Codex: the list of Codex is as before. Wrong: it is removed there too."
  - "A third project begins to use it while the question is open: nothing is removed and the question names three. Wrong: the old yes counts."
  - "Puppet Master ends right after the key was deleted: the server is still in the list, switched off, and Remove server ends the work. Wrong: the server is gone and its key lies in the credential store."
  - "A server of a plugin: no Remove server. Wrong: it is removed and comes back with the next start."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: remove_takes_a_shared_key_or_leaves_a_process
reasoning_tier: standard
context_scope: mcp_server_remove
implementation_surfaces:
  - Plans/MCP_Integration.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "wholeplan lane 2026-12-25, reading round 1: the page has Remove server and the plan had no command for it"
preserved_exact_tokens:
  - "MI-068"
  - "cmd.mcp.server.remove"
  - "seen_user_refs"
  - "expected_revision"
negative_constraints:
  - "Do not uninstall a program with this button."
  - "Do not delete a key or a sign-in that another server uses."
owner_hints:
  - Plans/MCP_Integration.md
```

ContractRef: ContractName:Plans/MCP_Integration.md#MI-065, ContractName:Plans/MCP_Integration.md#MI-066, ContractName:Plans/UI_Command_Catalog.md#UCC-253
