# E14 recovery

Base 9147989125ff879a34247eeea8ffbfb8c89350a8. The E14 local worktree had no commit beyond E13 and no E14 remote ref. This checkpoint preserves work in progress before resuming implementation.

- Recovered terrain, vegetation, actor batching, projectile recycling and VFX settings, movement, camera, HUD and input edits, settings persistence, graphics controls, diagnostics and the pack catalog with eight local fixtures.
- Recovered tests for land, pools, graphics, diagnostics, content and profiling. The 32-check content log is present. Integration, tests and packaging are pending.
- The previous profiler saved wave, hero, clone, clone plus burst and two attribution measurements, then stopped while naming a scriptless node. Original raw log and three captures retained in before/. No complete benchmark or verified performance claim at this point.
- No original hero batching implementation, no E14 Android export, no readiness report at recovery. The earlier Marisa clone batch was already part of E12.

Recovery confirmed at bc7110e on the E14 branch. The source readout at recovery contains 32 pack assertions. The temporary HUD input reset in the E12 base referenced the E13 drive field and blocked parsing. The stale reference was removed before continuing. The diagnostic now names scriptless nodes safely and fixes the camera independently of follow damping. The incomplete raw data is retained for provenance only. Use baseline/ for the complete paired comparison taken on the isolated unmodified E13 copy.
