# Shard 014: PMConcept7 Cozy Shelves Integration Addendum - 2026-07-28

Source: `Plans/UI_Wiring_Rules.md`

Source lines: L711-L717

Source SHA256: `1825e7e5610c29ee4021788a7b4c9102cbadc53d18f7b3d1d75f68ca2188b52f`

---

## PMConcept7 Cozy Shelves Integration Addendum - 2026-07-28

§0.1 update: `Concepts/PMConcept7.html` remains the primary concept input for wiring review, now carrying the integrated Cozy Shelves rail panels (File Manager, Search, Source Control, GitHub Actions, Docker, Testing, Agents, Runtime Artifacts per `Plans/FinalGUISpec.md` F3-497) and the Debug & Run panel with its fleshed bottom Debug tab (Run & Debug Revival, F3-482..F3-495). The historical 2026-07-29 integrated-panel census (CozyShelves_PM7_Control_Reconciliation, dated 2026-07-28 in `Plans/UI_Command_Catalog.md` UCC-143; the file was never committed to Plans/ or kept on the evidence share, so the pointer was removed in the 2026-11-28 spec completeness repair) is not currentness evidence after the PM6/PM7 rebaseline; a true re-census is required before restoring any 100% command-coverage claim. The concept-phase census CozyShelves_Control_Reconciliation of the source-lineage `Concepts/rail-concepts/**` files was never committed to Plans/ or kept on the evidence share, so its pointer was removed in the 2026-11-28 spec completeness repair and its currency at the relocated `QwenRailConcepts/**` paths cannot be checked. Independently of the deferred PM7 census, the catalog and wiring rows retain the named command dispositions: the `cmd.run_debug.*` family is registered in the Run & Debug Revival Addendum and wired in `Plans/Wiring_Matrix.production.json` (rows `catalog.run_debug_*`), and `cmd.chat.open` is recorded as a compatibility alias of `cmd.chat.open_thread` (exclusions-registered, no second primary row). This note creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

§0.1 update 2026-10-09 (`Plans/Decision_Log.md#DL-162`, `#DL-163`): `Concepts/PMConcept7.html` remains the primary concept input for wiring review. Its rail panels and bottom Debug tab now carry the Polish design (`Plans/FinalGUISpec.md` F3-618 to F3-625), shown as a skin over the same shell panels: every shell control keeps its command id and its `data-demo-action` and `data-demo-arg`, and the Jujutsu view's five tabs (F3-623, F3-624) dispatch only existing `cmd.jujutsu.*`, `cmd.forge.review.*`, `cmd.file.open` and `ui.source_control.backup_history.open` ids, so the skin adds no wiring row and changes no census disposition. `Concepts/LeftRailPMConcept7.html` is the comparison copy (concepts A, B, C and "Original", the rail before Polish) and is not a wiring input. This note creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

Amended 2026-10-09 (`Plans/Decision_Log.md#DL-180`): Home has no bottom zone, so the bottom Debug tab that the two §0.1 updates above name is now the `debug_console` tab kind, opened in any panel and revealed wherever it is by `cmd.run_debug.console.reveal` (`Plans/Commands_System.md#CS-101`). The census of Home controls is `UIW-040`'s.
