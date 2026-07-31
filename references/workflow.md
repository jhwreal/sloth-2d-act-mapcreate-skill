# Workflow and stage gates

## Contents

1. Delivery modes
2. Phase 0 — authority and scope
3. Phase 1 — runtime discovery
4. Phase 2 — measurement
5. Phase 3 — game-context synthesis and optional current-map audit
6. Phase 4 — candidate generation and selection
7. Phase 5 — authored package
8. Phase 6 — interactive HTML design preview and user approval
9. Phase 7 — protected greybox
10. Phase 8 — runtime proof
11. Phase 9 — adversarial review
12. Phase 10 — scene dressing
13. Write boundaries and stop conditions

## 1. Delivery modes

Determine the highest authorized phase before writing:

| User request | Highest default phase | Runtime edits |
| --- | --- | --- |
| Explain or advise | Phase 0 summary | No |
| Audit or diagnose | Phase 3 | No |
| Generate/design or redesign plan | Phase 6 | HTML/design artifacts only |
| Rebuild, implement, or greybox | Phase 6 until explicit preview approval; then Phase 9 | Only after approval, in protected redesign files |
| Dress, polish, or finish visuals | Phase 10 | Yes, after an approved and passed greybox |

“Automatic” means discover the target game's world/player/grunt/Boss inputs, make routine design choices, score candidates, recommend one, and produce its interactive HTML preview without asking routine questions. It always stops for explicit user approval of the current preview hash. It does not authorize overwriting a formal scene, changing the controller, publishing, modifying a host project, inventing missing gameplay behavior, importing unlicensed reference content, or self-approving the design.

For a strict read-only audit, do not run the scaffold command or write a Markdown report. Return findings in the response. Validate an existing manifest without `--report` only when reading that file is within scope. Do not launch Godot or an importer when it would create project caches or logs under a strict no-write request.

## 2. Phase 0 — authority and scope

Record:

- project root and Godot version;
- requested ACT or challenge;
- task mode: `generate` for a new ACT or `redesign` for an existing formal level;
- delivery mode;
- current formal scene and data when present, plus the protected generated/redesign output;
- whether the request concerns one slice, one ACT, or a campaign;
- whether “current” means the default launch, a selected chapter/ACT, or every campaign chapter;
- whether the preview needs the long-level review profile because it contains multiple named stages or more than roughly six viewports;
- target player age and accessibility constraints;
- world/background, grunt, and Boss source authority;
- reference materials and their provenance;
- protected files and unrelated user changes;
- commands required by project instructions.

Resolve conflicts in this order:

1. current user instruction;
2. nearest applicable `AGENTS.md`;
3. active runtime references and tests;
4. current authoritative project design document;
5. older audits, sessions, and historical implementations;
6. generic Skill defaults.

Do not use a historical score or old scene name as proof of current completeness.

## 3. Phase 1 — runtime discovery

Trace rather than guess:

1. Locate `project.godot`.
2. Find the main scene or runtime shell.
3. Trace the challenge registry or factory to the requested ACT.
4. Find the loaded `.tscn`, root script, and level-data provider.
5. Trace the active world/narrative sources and ACT destination.
6. Trace the active player controller and state machine.
7. Trace camera, damage, knockback, checkpoint, spawn, grunt, and Boss code/data.
8. Find project-prescribed test wrappers and existing contracts.
9. Identify rejected or historical paths that remain in the repository.

Create a short authority map:

```text
project entry
  -> runtime/registry
    -> active challenge scene
      -> active challenge script
        -> world/player/camera/grunt/Boss/data/checkpoint sources
```

Mark every link with a file reference or runtime observation.

## 4. Phase 2 — measurement

Create a small deterministic measurement harness in the target project only when implementation or test-file writes are authorized. Otherwise audit the existing tests and report which measurements remain unverified.

Use fixed physics ticks and public input actions. Exercise at least:

- stationary short jump;
- stationary held jump;
- running jump from stable speed;
- running jump with early release;
- left/right air-control corrections;
- coyote-time input;
- buffered input before landing;
- wall jump and dash when present;
- attack from idle, run, air, and combo states actually available;
- damage and knockback from both directions;
- camera follow, reversal, vertical transition, and lock release.

Export:

```text
player_movement_metrics.md
jump_envelope.csv
combat_spacing_metrics.md
```

Include source script, test command, engine version, physics tick, input timeline, seed, run count, observed variance, and confidence. Keep theory and observation in separate columns.

Gate: do not author final geometry until the measured running-jump envelope, collider size, attack reach, viewport, and camera look-ahead are known. If these are unavailable, produce a provisional plan labeled `unmeasured` and stop before claiming a playable greybox.

## 5. Phase 3 — game-context synthesis and optional current-map audit

Read `game-context-and-roster.md` and create:

```text
game_context.md
roster_boss_matrix.csv
```

Record:

- world state, ACT purpose, plausible location progression, landmarks, and narrative payoff;
- known, introduced, optional, and examined player verbs;
- the selected grunt roster's real locomotion, attack, warning, counterplay, and supporting terrain;
- Boss phases, examined verbs, arena/camera/lifecycle requirements, and mechanics that must be foreshadowed;
- each classic source's abstract principles, target-game translation, and explicit no-copy boundary;
- contradictions, missing evidence, and provenance.

Gate: do not generate candidates until every branch has source evidence or an explicit exception. A grunt-free or Boss-free ACT needs a rationale. Missing source facts remain unknown; do not silently invent behavior.

For `generate`, proceed directly to candidate generation after context synthesis and measurement. An existing map is not required.

For `redesign`, also cut the current level into continuous cells of roughly one to two viewports. Use stable IDs such as `ACT01-CELL01`.

For every cell record:

- start/end world coordinate and viewport coverage;
- current purpose;
- current player decision;
- primary and supporting mechanics;
- terrain form and route choice;
- enemy/hazard relationship;
- checkpoint, reward, secret, and recovery;
- camera preview and exit cue;
- likely failure cause;
- whether the cause is visible and understandable before commitment;
- pressure level and relationship to adjacent cells;
- issue severity and evidence.

Check specifically for:

- flat traversal with no decision;
- random platform or enemy spacing;
- new mechanics combined before introduction;
- blind jumps or hidden landing points;
- unavoidable damage;
- enemies on mandatory landing points;
- off-screen activation or attack;
- excessive independent threats;
- repeated fixed-room locks;
- empty travel with no new information;
- no recovery after pressure;
- camera that hides the next action;
- checkpoints that repeat mastered content;
- soft locks, return-path failures, and spawn loops;
- a scrolling claim unsupported by actual world/camera movement.

Export:

```text
current_act_audit.md
current_act_cells.csv
```

Redesign gate: every P0/P1 must cite a cell, coordinate, runtime behavior, screenshot, trace, or code path.

Missing, stale, or hash-mismatched evidence is a validation blocker, not automatically a map P0/P1. Record it in a separate evidence-blocker section and withhold the affected score or claim.

## 6. Phase 4 — candidate generation and selection

Generate three candidates from the same measured envelope and scope:

- clarity-led: strongest teaching and recovery;
- spatial-led: strongest vertical layering and route choice;
- balanced: teaching skeleton plus space and brief pressure.

Keep the three structurally different. Changing only names, art themes, or enemy skins is not an alternative.

For each candidate define:

- world/location progression and landmark payoff;
- core mechanic and mastery arc;
- cell count and world length;
- cell purposes and decisions;
- route topology and convergence;
- selected grunt/terrain/hazard relationships, introduction, combination, and exam;
- pressure/recovery rhythm;
- checkpoints and retry cost;
- rewards and secrets;
- Boss foreshadowing chain, arena transition, and exam;
- camera plan;
- production and validation risks.

Use `review-rubric.md`, retain raw scores, and choose the highest viable candidate. Repair a critical weakness explicitly; do not average three plans into an incoherent fourth plan.

Reject a candidate regardless of score when it treats the background as a cosmetic skin, ignores active grunt behavior, requires a nonexistent player verb, contradicts Boss arena/lifecycle needs, introduces a mandatory Boss response only in the lethal fight, or copies recognizable reference-game expression.

When current movement, combat, damage, or camera evidence is missing or tied to stale source hashes:

- mark every total `provisional`;
- award no point whose required evidence is absent;
- select only a structural direction;
- do not freeze coordinates or claim fairness;
- refresh scores after measurement and before greybox implementation.

## 7. Phase 5 — authored package

Run `act_map_tool.py init` in a project-owned design-output directory. Fill:

```text
act_manifest.json
act_redesign_plan.md
act_validation_rules.md
beat_sheet.csv
candidate_scorecard.md
combat_spacing_metrics.md
current_act_audit.md
game_context.md
jump_envelope.csv
player_movement_metrics.md
playtest_log.csv
roster_boss_matrix.csv
scene_preview_data.json
scene_preview.html
```

Keep the manifest as the machine-checkable summary and project-native data or `Resource` files as runtime truth. Do not force the generic manifest into runtime if the project already has a stronger schema.

After completing context synthesis, the source audit when `task_mode` is `redesign`, all three candidate scores, selection, rationale, and synchronized beat sheet, set `plan_evidence.authored` to true and fill every associated evidence path. Do not set it true on the generated placeholder.

Keep `plan_evidence.score_status` as `provisional` while measurement is absent or stale. Set it to `measured` only after refreshing the selected candidate and scorecard against current runtime traces. Preview, greybox, and dressed gates require `measured`.

Gate:

```bash
python3 <skill-dir>/scripts/act_map_tool.py validate \
  --manifest <package>/act_manifest.json \
  --phase plan \
  --report <package>/validation_report.md
```

The untouched scaffold must fail with `plan.scaffold_incomplete`. An authored plan may warn that measurement is pending, but it must have no structural error. Warnings do not authorize preview fidelity or greybox geometry claims.

## 8. Phase 6 — interactive HTML design preview and user approval

Read `html-preview-gate.md`. For multiple chapters/stages or a route longer than roughly six viewports, also read `campaign-html-preview.md`. Author `scene_preview_data.json` from the selected candidate and measured player envelope, then render the standalone preview:

```bash
python3 <skill-dir>/scripts/act_map_tool.py preview \
  --data <package>/scene_preview_data.json \
  --output <package>/scene_preview.html
```

Optionally add `--player-sprite <small-authorized-image>` to embed a static review
proxy. This does not replace measured collider or movement data.

The selected candidate preview must cover every cell and simulate:

- traversal geometry;
- camera and landing visibility;
- main, optional, reward, and return routes;
- pressure/recovery pacing;
- checkpoints and recovery;
- world landmarks and scene silhouette;
- selected grunt encounters when present;
- Boss arena and response loop when present.

For a long or campaign preview, also require:

- one-click chapter selection, automatic main-route tour, selectable speed, and in-chapter scrubbing;
- active-chapter overview rather than an unreadably compressed whole-campaign view;
- a distinct traversal `form`, palette, landmark, scene note, review focus, and available-ability state for every chapter;
- exact one-time assignment of every selected cell to a chapter;
- browser exercise of chapter switching, tour, speed, scrubber, candidate reset, static-player/fallback rendering, and console output.
- browser exercise of the structured audit worksheet: same-position candidate comparison, checks, notes, conclusions, next-unreviewed navigation, feedback export, local persistence when available, and approval-copy blocking while the recommended candidate remains incomplete.

Set `design_preview.authored` true, `status` to `ready_for_review`, fill the selected candidate, cell IDs, simulated systems, paths, and preview-data SHA-256, and keep user approval false. Validate:

```bash
python3 <skill-dir>/scripts/act_map_tool.py validate \
  --manifest <package>/act_manifest.json \
  --phase preview \
  --report <package>/preview_validation_report.md
```

Inspect the HTML, present it to the user, and stop. Ask the user to use the worksheet or
return equivalent candidate/chapter-specific feedback. Treat copied review feedback as
changes requested, not as approval. Do not create or modify Godot scene/data/runtime
files in the same turn that first presents a preview revision.

If the user requests changes, set `status` to `changes_requested`, revise the plan and preview, regenerate the hash, reset approval, and present the new revision. Begin Phase 7 only when the user explicitly approves the current candidate and hash. Record `approved_by: "user"` plus the approval evidence. Silence, automatic mode, validator success, or the agent's own score is not approval.

## 9. Phase 7 — protected greybox

Create:

- a new generated/redesign scene or entry point;
- separate generated/redesign data;
- cell IDs and debug labels;
- collision and terrain layers;
- authored enemy placements and activation;
- authored environment/story beats and landmarks;
- selected grunt-role links and Boss-foreshadowing links;
- camera zones and constraints;
- checkpoints and fall anchors;
- optional routes, rewards, and secrets;
- debug overlays;
- telemetry hooks;
- targeted test contracts.

Do not:

- overwrite the formal level;
- modify controller constants to fit the map;
- use final art to conceal unreadable geometry;
- make every ordinary encounter a lock;
- teleport the player in the main-route proof;
- generate topology randomly;
- use a metadata claim in place of actual world travel.

Gate: all authored main-route geometry must validate against measured values, and the scene must load through the actual runtime path.

## 10. Phase 8 — runtime proof

Run the project-prescribed full check plus targeted tests. Then perform an actual main-route playthrough with public inputs.

Evidence must cover:

- scene load and parse;
- start-to-exit continuity;
- every required traversal mechanic;
- camera travel and preview;
- main-route jumps;
- checkpoint and fall recovery;
- enemy activation and deactivation;
- grunt telegraph/counterplay behavior and its supporting terrain;
- every required Boss response taught before the fight and exercised in the Boss cell;
- bypass or lock behavior;
- damage and death reasons;
- no blind jump, unavoidable damage, soft lock, or screen-edge spawn abuse;
- representative screenshots from different world coordinates;
- telemetry written from the same build.

Set manifest evidence fields only after the corresponding artifact exists.

Gate:

```bash
python3 <skill-dir>/scripts/act_map_tool.py validate \
  --manifest <package>/act_manifest.json \
  --phase greybox \
  --report <package>/validation_report.md
```

## 11. Phase 9 — adversarial review

Use independent read-only reviewers where available:

1. first-time child player;
2. expert ACT designer with world/roster/Boss integration focus;
3. Godot technical QA.

Each reviewer receives the greybox artifacts, runtime evidence, and task. Do not provide the selected candidate's target score, the lead agent's self-assessment, or suspected flaws.

Merge findings by severity. Only the lead agent repairs P0/P1. Re-run targeted tests, full checks, screenshots, playthrough, and manifest validation after repair.

Gate: `p0_open == 0` and `p1_open == 0`. P2/P3 may remain only with an explicit rationale and owner.

## 12. Phase 10 — scene dressing

Require a passed greybox or explicit user waiver. Freeze:

- collision and platform coordinates;
- encounter activation and critical approach surfaces;
- checkpoints and fall anchors;
- camera preview and locks;
- primary route topology.

Create a per-cell dressing plan with:

- landmark;
- foreground, middle, and background layers;
- lighting focus;
- environment motion;
- story information;
- interactive surface language;
- hazard language;
- entrance/focus/exit composition;
- transition to adjacent cells.

Reopen gameplay review if decoration changes visibility, apparent collision, timing, or navigation. Validate with `--phase dressed`.

## 13. Write boundaries and stop conditions

Stop and request direction only when:

- the requested ACT cannot be identified from project evidence;
- multiple active runtime paths conflict and choosing one would discard work;
- controller changes are necessary to meet the desired map;
- replacing the formal scene is required but not authorized;
- the current HTML preview has not received explicit user approval;
- the preview changed after approval and its SHA-256 no longer matches;
- a reference source is missing and a guess would materially change the design;
- the project requires external assets, licenses, credentials, or deployment authority;
- a P0/P1 cannot be resolved within the user's scope.

Continue with reasonable assumptions for reversible design details until the HTML preview is ready. The preview gate is intentionally blocking: present the artifact and wait rather than treating approval as a routine assumption.
