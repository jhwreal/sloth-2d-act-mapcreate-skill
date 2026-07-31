---
name: sloth-2d-act-mapcreate-skill
description: Design, generate, redesign, audit, preview, greybox, and validate Godot 4 side-scrolling 2D ACT levels and campaigns from the target game's world/background, measured player verbs, grunt roster, Boss mechanics, and abstract classic-game grammar. Use for new or weak stages, long levels, chapters, campaign maps, or reusable map-review templates; turning enemy and Boss behavior into terrain and encounters; learning teaching, pacing, and spatial principles from Mega Man, Castlevania, or Ninja Gaiden without copying protected expression; measuring movement, combat, and camera constraints; creating cell beat sheets; rendering rapidly reviewable offline HTML with chapter jump, auto-tour, scrubber, static player proxy, per-scope checklists, notes, feedback export, and hash-bound user approval before Godot; building protected data-driven greyboxes; collecting playtest evidence; or checking reachability, fairness, originality, pacing, and visual readability. Includes a Star Tide Battle (`age10_ninja_gaiden`) adapter.
---

# Sloth 2D ACT Map Creator

Automatically create an original new or redesigned Godot 2D ACT by synthesizing the target game's world, player abilities, grunt functions, and Boss exam with abstract lessons from classic levels. Always turn the selected design into an interactive HTML scene preview, show it to the user, and stop for explicit user approval before writing a Godot greybox. Admit an approved greybox to scene dressing only after runtime evidence passes.

## Choose the delivery depth

Match the workflow to the user's request:

- For a new-level request, use greenfield generation: discover game context and runtime systems, then generate and select original candidates without requiring an existing source map.
- For an audit, stop after discovery, measurement, and the prioritized current-map report.
- For a design or redesign plan, continue through context synthesis, candidate generation, scoring, the selected beat sheet, and the HTML preview; do not modify the runtime.
- For a greybox build, stop after producing and presenting the HTML preview unless the user has explicitly approved that exact preview revision. After approval, complete every gate through independent review and P0/P1 repair.
- For scene dressing, require a previously accepted greybox and preserve its gameplay geometry.
- When the user asks for automatic design, infer routine choices, score three candidates, recommend the strongest viable one, and build its preview without asking the user to select from prose. Automatic mode still stops at the HTML approval gate; silence, a prior ACT approval, or the agent's recommendation is not approval.

Do not begin Godot scene/data implementation in the same turn that first presents a new preview. If the user requests changes, revise the design and HTML, invalidate the old hash, and ask again. Treat the preview as a mandatory Skill gate rather than a suggestion.

Do not reinterpret a review-only request as permission to edit files.

For a strict read-only audit, do not run `init`, create reports, launch an importer, or execute a project command that writes caches. Return findings in the response. An existing manifest may be validated without `--report` because that prints to stdout; missing runtime evidence remains a gate blocker, not permission to create files.

## Load only the references needed

- Read [workflow.md](references/workflow.md) for the complete phase gates, artifacts, and write boundaries.
- Read [game-context-and-roster.md](references/game-context-and-roster.md) before turning world/background, player verbs, grunts, and Boss mechanics into a level.
- Read [classic-act-grammar.md](references/classic-act-grammar.md) when using classic games as design coordinates.
- Read [measurement-and-validation.md](references/measurement-and-validation.md) before deriving geometry or claiming playability.
- Read [artifact-contract.md](references/artifact-contract.md) before creating or validating the design package.
- Read [html-preview-gate.md](references/html-preview-gate.md) before generating a new level, redesign, greybox, or implementation package.
- Read [campaign-html-preview.md](references/campaign-html-preview.md) when the scope contains multiple chapters/stages or a continuous route longer than roughly six viewports.
- Read [review-rubric.md](references/review-rubric.md) before comparing candidates or running adversarial review.
- Read [star-tide-adapter.md](references/star-tide-adapter.md) whenever the target is 《星潮之战》, `age10_ninja_gaiden`, or the `godotforadventure` project.

## Establish authority and the actual runtime path

1. Locate the Godot project root by `project.godot`.
2. Read every applicable `AGENTS.md`, then the project documents and commands those instructions require.
3. Trace the launched scene from the project entry, registry, preload, or runtime factory. Do not infer authority from filenames.
4. Identify the active world/narrative sources, player controller, state machine, camera, grunt behaviors, Boss phases, checkpoints, map data, tests, and host lifecycle.
5. Choose `generate` for a new ACT or `redesign` when a formal source map exists; record the exact output scope.
6. Record whether “current map” means the default launch, an explicitly selected chapter/ACT, or the complete campaign.
7. Inspect Git status and preserve existing user changes.
8. Record uncertain or conflicting sources. Prefer current runtime references and nearer project instructions over old design documents.

For Star Tide Battle, apply the adapter rather than treating the historical fixed-room wave implementation as the current level model.

## Synthesize the target game before designing

Create a source-backed context matrix:

- background: world state, ACT purpose, location progression, landmarks, environmental rules, and narrative payoff;
- player: known, introduced, optional, and examined verbs from the active controller;
- grunts: selected IDs, role, locomotion, attack pattern, telegraph, counterplay, supporting terrain, introduction, combination, and exam use;
- Boss: phases, attacks, warnings, arena/camera/lifecycle needs, examined player verbs, and mechanics to foreshadow earlier;
- classics: source notes, abstract principles extracted, target-game translation, and explicit no-copy boundaries.

Trace code/data rather than inventing behavior from names or concept art. Treat a user description as `user_brief:<topic>` provenance. If a needed verb or enemy function does not exist, revise the map candidate before proposing new gameplay scope.

Generate topology from this game context first. Use classic grammar to organize, critique, and improve it—not to provide a room outline.

## Protect the existing game

- In redesign mode, keep the current formal scene and level data as a comparison baseline.
- In either mode, create a separate generated/redesign data file and greybox scene unless the user explicitly authorizes replacing a formal level.
- Do not change movement, jump, attack, damage, knockback, or camera parameters merely to make new geometry pass.
- Keep collision, terrain, one-way platforms, hazards, enemies, triggers, checkpoints, camera zones, rewards, secrets, and decoration separately addressable.
- Keep source media, credentials, private materials, and complete vendor responses out of the Skill and repository.
- Learn teaching order, spatial rhythm, risk placement, recovery, and camera communication from references; never copy a recognizable room, route silhouette, enemy composition, art, name, music, or interface.

## Measure before designing

Derive values from the active code, then verify them with repeatable runtime input. At minimum measure:

- collider width and height;
- ground speed, acceleration, braking, and residual stop distance;
- stationary and running jump height, airtime, and horizontal envelope;
- variable-jump, air-control, coyote-time, and input-buffer behavior;
- wall jump, dash, or other traversal abilities actually present;
- attack reach, startup, active time, recovery, combo displacement, and safe approach space;
- damage stun and knockback distance;
- enemy activation, warning, attack, and pursuit ranges;
- logical viewport size, camera dead zones, look-ahead, and lock zones.

Do not substitute a ballistic formula for a controller that changes gravity, velocity, animation timing, root motion, or input state during the jump. Save the measurement source and trace alongside the resulting values.

## Model the ACT as cells

Use approximately one to two viewports per cell. Give every cell:

- one primary purpose;
- one meaningful player decision;
- a teaching stage: `show`, `test`, `combine`, `vary`, `exam`, or `recovery`;
- terrain, enemies, hazards, reward, recovery, camera behavior, and exit cue;
- an environment/story beat, selected grunt IDs, Boss foreshadowing, and a landmark only when meaningful;
- explicit failure causes and the information available before commitment;
- stable world coordinates and IDs.

Use the default family-friendly recipe only when the project has no stronger direction:

- 60% teaching clarity and fair mastery progression;
- 25% vertical layering, route texture, and terrain-enemy relationships;
- 15% brief forward pressure and climax.

Treat these as abstract weights, not quotas for copying any particular game.

## Generate and select alternatives

Create three structurally distinct candidates:

1. clarity-led;
2. space-and-exploration-led;
3. balanced teaching, spatial layering, and short pressure.

Score all candidates with the rubric. If the highest score contains a critical flaw, repair it with a clearly identified element from another candidate. Record both raw scores and the final selection; do not silently choose by taste.

Reject any candidate that treats the world as a cosmetic reskin, ignores active grunt behavior, requires an absent player verb, contradicts the Boss arena/lifecycle, fails to foreshadow a required Boss response, or copies recognizable classic expression.

If active movement, combat, damage, or camera measurements are missing or stale, label every candidate total `provisional`, award no measurement-dependent points without evidence, and do not use the winner to authorize geometry. Refresh the score after measurement before the greybox gate.

## Preview and confirm before Godot

After selecting a candidate, create `scene_preview_data.json` and render a standalone `scene_preview.html` with the bundled template. Simulate every cell, main and optional routes, measured traversal envelope, camera visibility, checkpoints/recovery, landmarks, selected grunt placements and ranges, and the Boss arena/response loop. Use simple original proxy art; the preview is for design truth, not final asset approval.

For a multi-chapter or long-level scope, make the preview fast to judge: provide chapter jump, automatic main-route tour, selectable speed, in-chapter scrubbing, and an active-chapter overview. Give every chapter an explicit traversal `form`, scene direction, landmark, ability state, and distinct gameplay silhouette; reject a campaign that merely repeats one terrain skeleton with new colors or nouns. A small authorized static player image is sufficient when it communicates scale and composition better than a generic proxy. Follow [campaign-html-preview.md](references/campaign-html-preview.md).

Treat the bundled HTML as an audit worksheet, not only a viewer. Keep the reviewer at the same chapter and relative position while switching candidates; show per-scope structure counts; capture checklist state, conclusion, and concrete notes for each candidate/chapter; persist them locally under the preview-data hash when the browser permits; and export a complete text feedback report. These review records never alter preview data and never count as final approval. Allow the template to copy the approval statement only after every scope of the recommended candidate is marked passed; explicit user approval must still name the current candidate and hash.

Validate the preview package with `--phase preview`, show the HTML to the user, identify the recommended candidate, and stop. Record approval only when the user explicitly approves the current candidate and preview-data SHA-256. Never infer approval from “automatic,” from no reply, from approval of an older revision, or from a validator pass. See [html-preview-gate.md](references/html-preview-gate.md).

## Use read-only parallel review when available

For full automatic generation or redesign, use three independent read-only reviewers when the runtime supports subagents:

- Reviewer A: world/ACT purpose, current-map evidence when present, cell pacing, readability, and failure causes.
- Reviewer B: player controller, combat, damage, camera, and measured geometry.
- Reviewer C: grunt/Boss behavior, classic-ACT abstraction, originality boundary, and structural alternatives.

Only the lead agent writes project files. After the greybox, run a second independent review:

- first-time child-player readability and input burden;
- expert ACT teaching, decision, rhythm, and fairness;
- Godot collision, camera, checkpoint, spawn, soft-lock, lifecycle, and performance risk.

Give reviewers raw project artifacts and the task, not the intended answer or the lead agent's diagnosis. If independent reviewers are unavailable, perform three explicitly separated passes and disclose that independence was reduced.

## Create and validate the package

Initialize a design package with:

```bash
python3 <skill-dir>/scripts/act_map_tool.py init \
  --output <project-output-dir> \
  --act-id <act-id> \
  --mode generate \
  --output-scene <res://new_greybox_scene.tscn> \
  --viewport-width <logical-width> \
  --viewport-height <logical-height>
```

For an existing-map redesign, use `--mode redesign --source-scene <res://current_scene.tscn>` with the same `--output-scene`.

Fill the generated game context, roster/Boss matrix, source audit when applicable, metrics, jump envelope, beat sheet, manifest, validation rules, and playtest log. The untouched scaffold intentionally fails the plan gate; set `plan_evidence.authored` true only after context synthesis, any required audit, three-candidate scoring, selection, rationale, and beat sheet are complete. Keep `plan_evidence.score_status` as `provisional` until scoring has been refreshed against active measurements. Keep claims such as `measured`, `runtime_load_passed`, and `main_route_passed` false until real evidence exists.

Validate the design:

```bash
python3 <skill-dir>/scripts/act_map_tool.py validate \
  --manifest <project-output-dir>/act_manifest.json \
  --phase plan \
  --report <project-output-dir>/validation_report.md
```

Use `--phase greybox` only after implementation and actual runtime tests. Use `--phase dressed` only after visual work and geometry-drift checks. Treat a nonzero exit as a failed gate.

Author and render the design preview:

```bash
python3 <skill-dir>/scripts/act_map_tool.py preview \
  --data <project-output-dir>/scene_preview_data.json \
  --output <project-output-dir>/scene_preview.html \
  --player-sprite <optional-small-authorized-player-image.png>

python3 <skill-dir>/scripts/act_map_tool.py validate \
  --manifest <project-output-dir>/act_manifest.json \
  --phase preview \
  --report <project-output-dir>/preview_validation_report.md
```

Omit `--player-sprite` when the fallback proxy is sufficient. Copy the renderer's SHA-256 into `design_preview.data_sha256`. Before approval, use `status: "ready_for_review"` and keep `user_approval.approved` false. After the user approves that exact revision, use `status: "approved"`, `approved_by: "user"`, and record the matching candidate ID, SHA-256, and approval-message evidence. Any preview-data change invalidates approval.

## Implement the greybox

Enter this phase only after the exact HTML preview revision has explicit user approval. Treat absent, ambiguous, stale, or agent-authored approval as a hard stop.

Prefer the project's existing data or `Resource` model. Extend it minimally only when it cannot express the selected beat sheet.

- Author cells and stable IDs in data before generating or wiring the scene.
- Keep main-route geometry within measured thresholds.
- Show a new mechanic safely before testing or combining it.
- Place enemies to create a decision with terrain, not to fill empty space.
- Use only selected roster IDs, introduce each role readably, and preserve its real telegraph and counterplay.
- Backpropagate required Boss responses through safe show, test, combination, and variation cells before the Boss exam.
- Reveal the landing point, threat, and irreversible consequence before commitment.
- Provide recovery after sustained pressure.
- Make ordinary encounters bypassable unless a justified authored lock is part of the design.
- Use real world coordinates and camera travel as evidence for a scrolling level.
- Add debug overlays for player envelopes, attack reach, activation zones, camera bounds, cell IDs, and route labels.
- Add telemetry for cell entry/exit, dwell time, damage source, death/fall position, retries, checkpoints, routes, secrets, and optional rewards.

## Prove the result

Run the project-prescribed validation command, targeted tests, and an actual main-route playthrough. Capture:

- load and parse success;
- movement traces used to validate authored jumps;
- start, representative cells, recovery, checkpoint, climax, and exit screenshots;
- grunt introduction/combination behavior and Boss foreshadowing-to-exam continuity;
- world-position and camera-position progression;
- damage, death, retry, fall, route, and checkpoint telemetry;
- soft-lock, blind-jump, unavoidable-damage, spawn, and return-path checks;
- independent P0/P1 review with all P0 and P1 issues closed.

Do not claim a complete ACT from a partial slice, a metadata flag, a teleported test character, or a run that never exercises required traversal mechanics.

## Dress only an accepted greybox

Lock gameplay geometry before scene dressing. Preserve collision, platform positions, encounter activation, checkpoints, and camera communication unless a new gameplay review explicitly reopens them.

Use consistent visual language for standable surfaces, decoration, hazards, rewards, and exits. Keep foreground and motion from obscuring the player, attack windows, warnings, or landing points. Validate that parallax, backgrounds, and decoration do not resemble interactive geometry or copied reference-game expression.

## Report the handoff

Report:

- target project, ACT, and active runtime path;
- task mode and the world/player/grunt/Boss sources used;
- delivery depth reached and gates passed;
- selected candidate and weighted score;
- source scene when present and generated/redesign scene/data paths;
- generated measurement, audit, beat-sheet, screenshot, telemetry, and validation artifacts;
- HTML preview paths, selected candidate, preview-data SHA-256, approval evidence, and whether approval is still current;
- tests and playthroughs actually run;
- P0/P1 closure status;
- installed or project integration status;
- remaining assumptions requiring human playtesting.

State clearly when evidence is partial. Never convert an internal checklist score into a release claim without the project's release gates and user review.
