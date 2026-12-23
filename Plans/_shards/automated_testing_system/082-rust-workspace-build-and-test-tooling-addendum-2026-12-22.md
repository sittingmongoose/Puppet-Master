# Shard 082: Rust workspace build and test tooling addendum (2026-12-22)

Source: `Plans/Automated_Testing_System.md`

Source lines: L17139-L17491

Source SHA256: `9f081dc37a8f61fd97b8306d677276026bdfd912e5ebe6b598540d9d61f468cd`

---

## Rust workspace build and test tooling addendum (2026-12-22)

ATS-411 to ATS-415 are the build units for the rule in INV-028 and AI-070. The rule stays in `Plans/Architecture_Invariants.md`. These units say what is built for it, where it lives and how a wrong and a right example are told apart. The checks live in one workspace tool crate, `crates/workspace-checks`, which no shipped program depends on. Each check is one command, `cargo run -p workspace-checks -- <check>`, that exits non-zero on a finding and names the file and the item. DL-2622 keeps the outside owners: tools-lead for `fleet-build`, worknode-lead for the checks of the WorkNode format, and pm-build-coord for the workspace skeleton that these units fill.

ContractRef: ContractName:Plans/Architecture_Invariants.md#AI-070, ContractName:Plans/Architecture_Invariants.md#INV-028, ContractName:Plans/Decision_Log.md#DL-2622

### ATS-411 - Workspace test profile, test program layout and their check

```yaml
plan_unit_id: ATS-411
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Build the profile and test layout parts of AI-070 into the Puppet Master Cargo workspace, with the check that
  keeps them there.

  In the workspace root Cargo.toml, set the dev and test profiles that ordinary tests and lints build with to the
  values AI-070 allows, apart from the release profile. Give each crate with integration tests one default test
  program at crates/<crate>/tests/<program>/main.rs. That root holds registration lines only, and the tests live in
  its modules. Another program exists only for a test that needs a process of its own. Its root is
  crates/<crate>/tests/<target>.rs, with its own [[test]] entry where its harness needs one, and the entry of
  crates/workspace-checks/test-programs.toml for it names that test, why it needs its own process and the WorkNode
  that added it.

  The profiles check resolves the effective settings of every profile that an ordinary test or lint uses. It reads
  the manifests, the Cargo configuration files, the CI files and the repository's build and test scripts. It reports
  a release profile, or one that inherits from it, chosen by flag, by profile name or by a configuration or
  environment override. It accepts a release build of a shipped program and no other release command. ATS-414 adds the
  commands of its speed budget file. The test-programs check reads every crate's test targets and their roots. Both
  checks run in CI and in the landing run.

  cargo run -p workspace-checks -- test-run <crate> <module>::<check_id> runs one test through the default program with
  the exact Cargo command of INV-028. It fails when any other number of tests than one ran, although Cargo itself ends
  with zero when no test has that name.
gui_related: false
gui_classification_reason: Defines workspace manifests and a command-line check without a visible surface.
depends_on: [AI-070]
unblocks: [ATS-412, ATS-413, ATS-414, ATS-415]
acceptance_criteria:
  - "Run the profiles check on the workspace. It passes and prints each ordinary profile with its link-time optimization, codegen unit and debug values. In a copy, add --release to one ordinary test script. The check fails and names that script and line. In a second copy, set codegen-units = 1 on the test profile. The check fails and names the profile."
  - "In a copy, turn on fat link-time optimization for ordinary tests through an environment override in a CI file. The check fails and names that file. The release build of a shipped program still passes."
  - "Run the test-programs check on the workspace. It passes and lists one default program per crate with integration tests. In a copy, put a test function in a default program's root. The check fails and names the root. In a second copy, add a second program with no entry in test-programs.toml. The check fails and names the program. With an entry that names the test and its reason, the same second program passes."
  - "Run one test with cargo run -p workspace-checks -- test-run <crate> <module>::<check_id>. Exactly one test runs and the command passes. Remove its registration line in a copy. The same command reports that no test ran and fails."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
  - "cargo run -p workspace-checks -- profiles"
  - "cargo run -p workspace-checks -- test-programs"
  - "cargo run -p workspace-checks -- test-run <crate> <module>::<check_id>"
risk_class: build_throughput_and_host_neutrality
reasoning_tier: medium
context_scope: rust_workspace_build
implementation_surfaces:
  - Plans/Automated_Testing_System.md
  - future root Cargo.toml
  - future crates/workspace-checks
  - future crates/<crate>/tests/<program>/main.rs
node_compile_hint: {mode: rust_workspace_build_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Architecture_Invariants.md#AI-070, acceptance items 1 and 3"
  - "Plans/Decision_Log.md#DL-2622"
preserved_exact_tokens:
  - "crates/<crate>/tests/<program>/main.rs"
  - "<module>::<check_id>"
  - "crates/workspace-checks"
  - "test-programs.toml"
negative_constraints:
  - "Do not restate AI-070's allowed values in a second rule. The check holds them once, in code."
  - "Do not let an unread manifest, script or CI file count as a pass."
  - "Do not count a command that ran no test as a passed test."
owner_hints: [Plans/Automated_Testing_System.md, Plans/Architecture_Invariants.md]
```

ContractRef: ContractName:Plans/Architecture_Invariants.md#AI-070, ContractName:Plans/Decision_Log.md#DL-2622, ContractName:Plans/Automated_Testing_System.md#ATS-414

### ATS-412 - Slint border check over the crate graph

```yaml
plan_unit_id: ATS-412
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Build the check that keeps the Slint side of AI-070 apart from the rest of the workspace.

  crates/workspace-checks/crate-sides.toml gives every workspace crate one side: core, runtime, storage, provider,
  service, interface model, UI command, shared library, application, web client, tool, Slint or patched Slint. The
  application crate is the only one that may join the Slint side and the core. The slint-border check compares that
  file with the crate graph from cargo metadata, with every feature and target enabled and with build, development
  and renamed dependencies included. It also lists each .slint file with the crate that holds it. A finding names the
  crate, the dependency path that breaks AI-070 and the rule it breaks. A crate without a side is a finding. The check
  runs in CI and in the landing run.
gui_related: false
gui_classification_reason: Checks crate dependencies and file placement without changing a visible surface.
depends_on: [AI-070, ATS-411, F3-582, F3-583]
unblocks: []
acceptance_criteria:
  - "Run the slint-border check on the workspace. It passes and prints each crate with its side. In a copy, add slint as a dependency of a storage crate. The check fails and prints the path from that crate to slint. Repeat with slint-build as a build dependency and with slint under another name. Both fail."
  - "In a copy, make a Slint crate depend on a storage implementation crate through one crate in between. The check fails and prints the whole path. The same Slint crate depending on the interface-model crate and the command crate passes."
  - "In a copy, make a patched Slint crate depend on a Puppet Master crate, and in a second copy move one .slint file into a service crate. The check fails in both and names the crate or the file."
  - "In a copy, add a workspace crate with no side in crate-sides.toml. The check fails and names it. Give it the service side and no Slint dependency. The check passes."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
  - "cargo run -p workspace-checks -- slint-border"
risk_class: build_throughput_and_host_neutrality
reasoning_tier: medium
context_scope: rust_workspace_build
implementation_surfaces:
  - Plans/Automated_Testing_System.md
  - future crates/workspace-checks
node_compile_hint: {mode: rust_workspace_build_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Architecture_Invariants.md#AI-070, acceptance item 4"
  - "Plans/Decision_Log.md#DL-2622"
preserved_exact_tokens:
  - "slint"
  - "slint-build"
  - "crate-sides.toml"
negative_constraints:
  - "Do not decide a crate's side from its name."
  - "Do not check direct dependencies only."
owner_hints: [Plans/Automated_Testing_System.md, Plans/Architecture_Invariants.md, Plans/FinalGUISpec.md]
```

ContractRef: ContractName:Plans/Architecture_Invariants.md#AI-070, ContractName:Plans/Decision_Log.md#DL-2622, ContractName:Plans/FinalGUISpec.md#F3-582, ContractName:Plans/FinalGUISpec.md#F3-583

### ATS-413 - Core clock and the workspace clock scan

```yaml
plan_unit_id: ATS-413
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Build the clock that AI-070 names and the scan that keeps tests off the real one.

  crates/puppet-master-core/src/clock.rs holds the Send + Sync trait Clock with now_utc_z and monotonic_millis,
  SystemClock for the running product and FixedClock for tests. A test sets FixedClock and moves it forward by hand.
  Its elapsed time never runs backward. Code that mints a timestamp, measures elapsed time, waits, times out or backs
  off takes a Clock from its caller. SystemClock is created once, where a program starts. Slint's own animation and
  timer paths stay outside it, as AI-070 says.

  The trait keeps the two methods AI-070 names and gets no third one for waiting. Code that waits works out its
  deadline and the time left from the Clock it was given and hands the time left to the timer of the async runtime. When
  the timer ends, it reads the Clock again and decides by that reading. It never sleeps a thread. A test pauses the
  runtime's timer and moves it and FixedClock by the same step through one shared helper of the crate's default test
  program.

  The clock-scan check reads the syntax tree of every workspace crate. It resolves imports, renames and glob imports.
  In application code it reports a direct read of the real clock or a thread sleep outside clock.rs. An async timer is
  allowed there. In tests, benchmarks
  and test-only modules it reports the same calls and an async timer that is not paused. The timed function of a check
  listed in ATS-414's speed budget file is the only place in tests where it accepts them. For the build of a WorkNode,
  the clock scan of the WorkNode format stays the gate step and worknode-lead owns it. The script named next is not in this repository yet, and worknode-lead brings it. Until then this check alone covers the code of a WorkNode too. Its command is
  python3 scripts/pm-worknode-compile.py clock-scan <worknode file> --checkout <folder>. It ends with 0 when it finds
  nothing, with 2 when it finds a call and with 1 when the scan itself fails. This check covers the whole workspace,
  code that no WorkNode wrote included. Both scans give the same verdict on the example files in
  crates/workspace-checks/tests.
gui_related: false
gui_classification_reason: Defines a core time interface and a source check without a visible surface.
depends_on: [AI-070, ATS-411]
unblocks: []
acceptance_criteria:
  - "Test one timeout with FixedClock. Just before the limit the operation is still waiting. Move the clock and the paused timer to the limit with the shared helper. The operation reports its timeout. The test never sleeps. In a copy that ignores the given Clock and reads the real one, the same test fails. In a second copy that trusts the timer and does not read the Clock again, a timer that ends one step early makes the test fail."
  - "Set FixedClock to a known moment. now_utc_z returns that moment in UTC with nine fraction digits and an uppercase Z, also when the moment has no fraction. Move the clock forward. monotonic_millis grows by exactly that step. Set the UTC reading back by an hour. monotonic_millis does not go back. A copy that writes three fraction digits fails, and a copy that takes elapsed time from the UTC reading fails."
  - "Run the clock-scan check on the workspace. It passes. In a copy, call the real clock from an ordinary test through a renamed import. The check fails and names the file, line and call. Repeat with a real sleep in a test-only module and with an async timer that is not paused. Both fail. The same async timer in paused time passes."
  - "In a copy, mint a timestamp in application code from the system time directly. The check fails and names the line. The same timestamp from now_utc_z passes, and so do the real reads inside SystemClock."
  - "Read the real clock inside the timed function of a listed speed check. The scan passes. Move the same read to a helper test beside it. The scan fails."
  - "Run the clock scan of the WorkNode format, with an example WorkNode that names the shared example files, and this check on the same files. Their verdicts agree on every file. A scan that ends with 1 counts as no verdict and fails the comparison."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
  - "cargo run -p workspace-checks -- clock-scan"
  - "cargo test -p puppet-master-core"
risk_class: build_throughput_and_host_neutrality
reasoning_tier: high
context_scope: rust_workspace_build
implementation_surfaces:
  - Plans/Automated_Testing_System.md
  - future crates/puppet-master-core/src/clock.rs
  - future crates/workspace-checks
node_compile_hint: {mode: rust_workspace_build_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Architecture_Invariants.md#AI-070, acceptance item 5"
  - "Plans/Decision_Log.md#DL-2622"
  - "pm-mail 1208175627-7be6 (pm-build-coord, 2026-12-08): the clock seam with SystemClock and FixedClock"
preserved_exact_tokens:
  - "puppet_master_core::clock::Clock"
  - "SystemClock"
  - "FixedClock"
  - "now_utc_z"
  - "monotonic_millis"
  - "clock-scan"
  - "scripts/pm-worknode-compile.py clock-scan"
negative_constraints:
  - "Do not add a second clock interface to a crate."
  - "Do not let a file the scan cannot parse count as clean."
  - "Do not lower or drop a speed budget because its test moved to FixedClock. ATS-414 keeps the budget."
owner_hints: [Plans/Automated_Testing_System.md, Plans/Architecture_Invariants.md]
```

ContractRef: ContractName:Plans/Architecture_Invariants.md#AI-070, ContractName:Plans/Decision_Log.md#DL-2622, ContractName:Plans/Automated_Testing_System.md#ATS-414

### ATS-414 - One speed check for each speed budget

```yaml
plan_unit_id: ATS-414
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Build the list of speed budgets, the check that each has its own speed check, and the receipt of a speed run.

  crates/workspace-checks/speed-budgets.toml has one row for each speed or latency budget the plans set. A row names
  the plan unit, quotes its budget and gives the statistic, the unit, the direction, the number of runs and the exact
  command. The gates of SP-338, SP-344, ATS-024 and ATS-086 are its first rows. While the timed work of a row does not
  exist, the row says not built and names the crate that will hold it, in place of a command. The speed-budgets check
  lists such a row as not built and never as passed, and the release gate that owns the budget stays blocked. A
  WorkNode whose check carries a speed budget adds its row or completes the waiting row in the same change.

  The check also reads the plan units that the WorkNodes of the workspace name and finds each number with a unit of
  time in them. Each one needs a row or an exemption in the same file. An exemption names the plan unit, quotes its
  text and says why it is no speed budget, for example because it is a timeout or a batch window. A time with neither
  fails the check. The check also prints how many plan units no WorkNode names yet.

  A speed check's test is marked ignored with its reason, or left out by the speed-mode selection of the WorkNode
  format that INV-028 also allows, so that every ordinary run skips it, the full landing run included.
  Its own run uses
  cargo test --release -p <crate> --test <program> <module>::<check_id> -- --exact --ignored,
  or one of the exact benchmark or custom-runner commands of the WorkNode format. It checks the result of
  the timed work as well as its time. It runs on a quiet host under the run-validity rules of ATS-024 and ATS-086. The
  release gate that owns the budget still requires the receipt. The profiles check of ATS-411 accepts the exact command
  of a row beside the release build of a shipped program.

  cargo run -p workspace-checks -- speed-run <row> is the program that judges a speed run. It runs the exact command of
  the row, writes the speed receipt and fails when the named test did not run.

  The speed-budgets check joins the rows, the plan text, the tests and the commands in both directions. The speed
  receipt records the row, the command, the commit, the profile, the named test that ran, each sample, the statistic,
  the load and noise readings and the verdict pass, fail or inconclusive. A run in which the named test did not run
  has no verdict and fails as a run.
gui_related: false
gui_classification_reason: Defines a budget list, a check and a receipt without a visible surface.
depends_on: [AI-070, ATS-024, ATS-086, ATS-411]
unblocks: []
acceptance_criteria:
  - "Run the speed-budgets check on the workspace. It passes and lists each budget with its plan unit and command. In a copy, delete the test of one row. The check fails and names the budget. In a second copy, add a WorkNode check with a speed budget and no row. The check fails and names that check. In a third copy, change the quoted number. The check fails because the plan unit does not hold that text."
  - "In a copy, add a WorkNode that names a plan unit with the budget 200 ms and give it neither a row nor an exemption. The check fails and names the unit and the text, also when the four first rows are there. A plan unit with a batch window of 50 ms that has a written exemption passes. Take the reason out of that exemption. The check fails."
  - "Put the exact command of a row in a script. The profiles check passes. Change one word of that command, so that no row holds it. The profiles check fails and names the script and line. The release build of a shipped program passes in both cases."
  - "Run the speed-budgets check before the storage crate exists. The rows of SP-338 are listed as not built, the check passes and the release gate of SP-344 stays blocked. In a copy, add the named crate and leave the row as it is. The check fails and names the budget. With the speed check and its command in the row, it passes."
  - "Run the ordinary tests of the whole workspace. Each speed check is shown as ignored and none runs. In a copy, remove the ignored mark from one. The speed-budgets check fails and names it. A speed check that only the speed mode of its runner selects passes without the mark."
  - "Run one row with cargo run -p workspace-checks -- speed-run <row>. Its receipt shows the release profile, that exactly the named test ran, its samples and its verdict. Misspell the test in the row of a copy. The same command fails with no test ran, although the test command itself exits with zero."
  - "Slow the timed work beyond its budget in a copy. The speed check fails on time. Replace the work with a stub that returns at once. It fails on the result. The unchanged work passes on the same quiet host."
  - "Run a speed check while the host is above the allowed load. The receipt says inconclusive, the check runs again, and the release gate stays blocked until a valid run passes."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
  - "cargo run -p workspace-checks -- speed-budgets"
  - "cargo run -p workspace-checks -- speed-run <row>"
risk_class: build_throughput_and_host_neutrality
reasoning_tier: high
context_scope: rust_workspace_build
implementation_surfaces:
  - Plans/Automated_Testing_System.md
  - future crates/workspace-checks
  - future crates/<crate>/tests/<program>
node_compile_hint: {mode: rust_workspace_build_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Architecture_Invariants.md#AI-070, acceptance item 2"
  - "Plans/Decision_Log.md#DL-2622"
  - "/mnt/Cursor/share/puppet-master/2026-12-03-worknodes/FORMAT.md, sections 3 and 9, SHA-256 adab4a0691408cf0da1700a20018c2b1fc215fad1a7ce2611d3e96b5d4607c5c"
preserved_exact_tokens:
  - "speed-budgets.toml"
  - "speed-run"
  - "--exact --ignored"
  - "inconclusive"
negative_constraints:
  - "Do not exempt a speed budget because its check is slow or fails."
  - "Do not widen, round or drop a budget to make its check pass."
  - "Do not run a speed check inside an ordinary test run or beside another build or test job."
  - "Do not report a run that executed no test as a pass."
owner_hints: [Plans/Automated_Testing_System.md, Plans/Architecture_Invariants.md, Plans/storage-plan.md, Plans/Release_Supply_Chain.md]
```

ContractRef: ContractName:Plans/Architecture_Invariants.md#AI-070, ContractName:Plans/Decision_Log.md#DL-2622, ContractName:Plans/Automated_Testing_System.md#ATS-024, ContractName:Plans/Automated_Testing_System.md#ATS-086, ContractName:Plans/storage-plan.md#SP-338, ContractName:Plans/storage-plan.md#SP-344, ContractName:Plans/Release_Supply_Chain.md#RSC-012

### ATS-415 - One build route without host names

```yaml
plan_unit_id: ATS-415
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Build the repository side of AI-070's build route: the scripts that hand jobs to fleet-build and the check that no
  other route exists.

  scripts/pm-build is the one entry for build, test, lint, speed and release jobs of the workspace. It calls
  fleet-build run --notes --repo <git folder> --commit <sha> -- <the exact Cargo command>, adds --exclusive for a speed
  run and --needs windows or --needs mac for a job that needs that platform. fleet-build 1.0.1 passes on the output and
  the exit code of the job, and with --notes it writes the path of the job record to the error output. The entry
  returns all three. It never chooses or names a host. fleet-build chooses the host, applies the cap of that host, runs
  the job in a fresh worktree at the commit and gives every job its own Cargo target folder. tools-lead owns that part.
  Not yet: fleet-build 1.0.1 refuses --exclusive for Windows and the Mac, because it has no load reading there. The
  entry then fails with that reason and does not send the speed run without --exclusive. CI files, gates and other
  scripts reach Cargo
  through this entry. The command in a WorkNode is the Cargo command the coordinator passes to it. A Cargo command that
  fleet-build itself starts on the chosen host is the job, not a second route.

  The build-route check reads the repository's scripts, CI files and build steps. It reports a Cargo build, test,
  lint, benchmark or run command outside this entry, a wrapper made for one host, a fixed target folder and a build
  host's name. In WorkNode files it reports the last three. It reads the host names from hosts[].names in the host
  table of fleet-build, which is hosts.json beside the program. fleet-build validate names that file and ends with 3
  when it refuses it, and then the check fails. Commands in this document and its siblings show the Cargo command that
  the entry passes on.

  This unit covers the build of Puppet Master itself. SIR-056 decides where the work of a person's Project runs.
gui_related: false
gui_classification_reason: Defines a build command and a source check without a visible surface.
depends_on: [AI-070, ATS-411]
unblocks: []
acceptance_criteria:
  - "Run the build-route check on the repository. It passes and lists the files it read. In a copy, call cargo test directly in one CI file. The check fails and names the file and line. In a second copy, put a build host's name in a build step, in other letter case. The check fails and names it. The same step through scripts/pm-build passes, and so does a WorkNode whose command is an exact host-neutral cargo test."
  - "Start two jobs at once through the entry. Their job records show two different Cargo target folders and both finish with the result of a job run alone. In a copy, set one fixed target folder for both. The check fails and names the setting."
  - "Send a job whose test fails. The entry returns the exit code of the test command, passes on its output with the name of the failed test and prints where fleet-build wrote the job record. In a copy that returns zero after a failed job, the same case fails. Send the same job with fleet-build absent. The entry fails with that reason and starts no local build in its place."
  - "Send a speed run for Linux. fleet-build gets --exclusive. Send one that needs Windows. The entry fails with the reason of fleet-build and starts nothing. In a copy that leaves --exclusive out for Windows, the same case fails. An ordinary test job with --needs windows runs."
  - "Make the host table unreadable in a copy of fleet-build. fleet-build validate ends with 3, and the check fails and says so. Restore it. The check passes again."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
  - "cargo run -p workspace-checks -- build-route"
risk_class: build_throughput_and_host_neutrality
reasoning_tier: medium
context_scope: rust_workspace_build
implementation_surfaces:
  - Plans/Automated_Testing_System.md
  - future scripts/pm-build
  - future crates/workspace-checks
node_compile_hint: {mode: rust_workspace_build_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Architecture_Invariants.md#AI-070, acceptance item 6"
  - "Plans/Decision_Log.md#DL-2622"
preserved_exact_tokens:
  - "fleet-build"
  - "fleet-build run"
  - "fleet-build validate"
  - "hosts[].names"
  - "--exclusive"
  - "scripts/pm-build"
negative_constraints:
  - "Do not keep a second list of build hosts in the repository."
  - "Do not fall back to a local build when fleet-build is absent or refuses."
owner_hints: [Plans/Automated_Testing_System.md, Plans/Architecture_Invariants.md]
```

ContractRef: ContractName:Plans/Architecture_Invariants.md#AI-070, ContractName:Plans/Decision_Log.md#DL-2622, ContractName:Plans/Shared_Integration_Runtime.md#SIR-056
