# Star Tide Battle project adapter

This profile helps locate 《星潮之战》 in the repository commonly named `godotforadventure`. It is navigation context, not a substitute for the current repository's `AGENTS.md`, runtime references, or tests.

## Authority and identity

- Godot challenge ID: `age10_ninja_gaiden`.
- Product name: 《星潮之战》.
- Do not confuse it with `age10_gradius`, which is 《星潮》 and uses a scrolling-shooter grammar.
- The Godot repository is a companion runtime for a separate React/Electron host. Do not modify the host unless the user explicitly opens that integration scope.
- Use the current repository `AGENTS.md` and every document it requires before editing.

## Current navigation

Start from:

```text
project.godot
scenes/runtime_shell.tscn
data/challenges.json
core/challenge_runtime.gd
challenges/age10_ninja_gaiden/age10_ninja_gaiden.tscn
challenges/age10_ninja_gaiden/age10_ninja_gaiden.gd
```

Then trace current references to:

```text
challenges/age10_ninja_gaiden/star_tide_battle_chapter1.gd
challenges/age10_ninja_gaiden/star_tide_battle_chapter1_data.gd
challenges/age10_ninja_gaiden/star_tide_battle_chapter2_data.gd
challenges/age10_ninja_gaiden/star_tide_battle_scroll_campaign_data.gd
challenges/age10_ninja_gaiden/star_tide_battle_checkpoint.gd
challenges/age10_ninja_gaiden/star_tide_battle_character_registry.gd
```

Relevant design sources include:

```text
design/STAR_TIDE_BATTLE_SCROLL_LEVEL_DESIGN_V2.md
design/STAR_TIDE_BATTLE_6_STAGE_CAMPAIGN.md
design/audits/
```

Rediscover the active source every run. Historical fixed-room files remain for evidence and may not be authoritative merely because they still compile.

At the July 2026 profile point, the default launch resolves to chapter index 1 and `star_tide_battle_chapter1_data.gd`; other chapter selections use campaign or chapter data paths. Confirm this from current registry/runtime references and explicitly state whether the task covers the default chapter, a selected chapter, one paired stage, or the whole campaign.

## Star Tide context synthesis

Before generating or redesigning a chapter, build `game_context.md` and `roster_boss_matrix.csv` from current sources:

- derive chapter purpose, location progression, landmarks, and narrative payoff from the active chapter/campaign data and current design authority;
- derive Alice's usable verbs from the active controller and character registry rather than prose alone;
- follow every selected `enemyPlacements` type to its current behavior data/script and record role, locomotion, range, warning, counterplay, activation, bypass, and required supporting surface;
- follow `minibossNode` and `bossNode` to the current encounter/behavior implementation and record phases, arena/camera lock, checkpoint, defeat, release, and required response principles;
- map Boss response principles back into earlier original cells without copying Ninja Gaiden, Mega Man, Castlevania, or any other source layout.

Do not infer a grunt or Boss mechanic from an ID alone. If a placement references a missing or historical behavior, keep it unknown and exclude it from an automatically implemented candidate until authority is resolved.

For a new Star Tide chapter, use `task_mode: generate` and no source scene. For improving an existing chapter, use `task_mode: redesign`, preserve the active source data/scene, and write a separate generated/redesign path.

Before writing either path, render the complete chapter design as the Skill's interactive HTML preview and wait for explicit user approval of the current hash. The preview must use Alice's active verbs, current grunt roles, and actual Boss response loop. In particular, do not present a Boss `guard-counter` animation as an Alice guard/parry verb when the active controller has no such action. Teach “read the warning, evade, and punish recovery” through actions Alice really possesses.

## Project constraints to confirm

The July 2026 project profile uses:

- Godot 4.6.x and GDScript;
- `gl_compatibility`;
- 1280×720 host canvas;
- 640×360 logical gameplay space with nearest integer scaling;
- unified `ChallengeBase` / `ChallengeRuntime` lifecycle;
- JSON-safe checkpoint and result state;
- project wrappers for headless tests and Web export.

Read current files before relying on these values. Do not hardcode them into generic Skill logic.

## Current level identity

The intended game is a continuous side-scrolling sword-action platformer:

- world coordinates must extend beyond a viewport;
- ordinary traversal is continuous, not repeated clear-the-box waves;
- ordinary enemies are authored placements and are not universal door locks;
- local camera locks are reserved for authored miniboss/Boss nodes and release back into the same world;
- Alice uses the sword-focused active combat design; do not revive shooter-level bullet grammar;
- running, jumping, landing judgment, wall interaction, air repositioning, and close combat must shape the route;
- world travel, camera travel, landmarks, jumps, and wall jumps must appear in validation evidence;
- no black-screen room swap or player reset may masquerade as continuous travel.

Do not revive these rejected patterns:

- viewport coordinates used as the entire world;
- two fixed walls around every encounter;
- a reused five-platform box with changed background/enemies;
- player teleport to the start after ordinary enemies;
- all ordinary encounters locked until clear;
- tests that move only left/right and attack but claim platforming proof;
- final forms that only swap visuals in one unchanged room;
- shooter-density projectiles as ground-ACT difficulty.

## Data shape

Current authored chapter data demonstrates project-native fields such as:

```text
worldBounds
cameraTracks
segments
terrainPieces
oneWayPlatforms
wallJumpSurfaces
hazards
fallAnchors
enemyPlacements
activationZones
encounterLocks
checkpoints
minibossNode
bossNode
exitNode
landmarks
designBeats
```

Use the current function return shape as authority. Preserve stable placement IDs, supporting surfaces, sword-approach surfaces, activation positions, bypass routes, seed variation, and critical-exit flags when present.

Use `designBeats`, `landmarks`, `enemyPlacements`, `minibossNode`, and `bossNode` as context inputs, not as proof that their intended behavior is present. Cross-check each with runtime code and tests before setting manifest fields or candidate scores.

Topology must remain authored and deterministic. A seed may vary patrol phase, facing, or a permitted optional branch; it must not randomize the main route.

## Measurement caution

Do not reuse old document values without runtime verification. The project contains multiple generations of movement and animation behavior, including state-specific jump timing, velocity changes, camera dead zones, combo displacement, stopping behavior, and air-sword upgrades.

Tie measurement artifacts to current source hashes or another stable build identifier. A historical trace whose controller, chapter script, or data hash no longer matches is an evidence blocker; it is not proof of current playability and not automatically a map P1.

Measure the active `star_tide_battle_chapter1.gd` path and any current base-controller behavior. In particular:

- takeoff may include an animation-timed burst;
- stationary and forward jumps may use different fall acceleration and caps;
- wall jump may have its own launch speed;
- combo attacks may move the world root;
- attack and hurt boxes may be frame-specific;
- camera dead zones and look behavior affect whether landings are visible.

The generic 65%/80% ratios apply to the measured reliable maximum, not a historical theoretical jump.

## Project-specific validation

Use the repository wrappers:

```bash
./scripts/check.sh
./scripts/godot-headless.sh --path "$PWD" --script res://tests/<targeted_contract>.gd
```

Do not bypass the wrapper with a raw macOS Godot headless invocation. Run Web export only when the requested change enters that scope:

```bash
./scripts/export-web.sh
```

Look for and extend current contracts rather than creating an unrelated test framework. Relevant navigation usually includes:

```text
tests/age10_ninja_gaiden_playability_contract.gd
tests/star_tide_battle_first_stage_playability_contract.gd
tests/star_tide_battle_scroll_campaign_contract.gd
tests/star_tide_battle_chapter2_redesign_contract.gd
tests/star_tide_battle_round3_checkpoint_lifecycle_contract.gd
```

Test names and authority may change; discover current references.

## Greybox proof

For a Star Tide Battle redesign, require:

- separate redesign data/scene until replacement is approved;
- at least one full start-to-exit natural-input path for the requested scope;
- required jumps and wall interactions exercised;
- camera and player world-coordinate progression;
- ordinary placements that can be defeated or intentionally bypassed;
- local Boss lock and release;
- JSON-safe checkpoint/fall recovery;
- screenshots from distinct world coordinates;
- no debug teleport or inherited historical score;
- current full project check after targeted contracts.

A chapter slice proves only that slice. A full six-stage or twelve-chapter claim requires evidence for the full claimed scope.

The HTML preview is the first acceptance surface for a chapter. Include the continuous world silhouette, all cell boundaries, upper/lower routes, wall interactions, ordinary-enemy support surfaces, camera look-ahead, local Boss lock/release, checkpoints, and post-Boss exit. A static long-map image or a polished background over generic horizontal bars does not satisfy the preview gate.

For a six-stage or twelve-chapter Star Tide scope, apply `campaign-html-preview.md`.
Use Alice's small current static side-view image as the review proxy when authorized;
animation is unnecessary at this gate. The single offline HTML must provide chapter
jump, automatic route tour, `1×`–`6×` review speed, in-chapter scrubbing, and
active-chapter overview. Record each chapter's available Alice abilities, grunt/Boss
focus, landmark, scene direction, and distinct traversal `form`. The reviewer must not
need to hold Right through the entire campaign, and a chapter is not distinct merely
because its palette, enemy name, or narrative noun changed.

Use the built-in worksheet to return chapter-specific Star Tide change requests. Keep
the candidate, chapter number, unchecked criterion, concrete note, and preview hash
together; do not turn a vague “整体还行” into implementation permission.

## Art and sprite boundaries

This Skill owns map design and validation, not the production of character sprite animations. If new or repaired sprite work is required, follow the project's current sprite-routing rule and the separately installed sprite production Skill. Do not generate a new asset pipeline inside this Skill.

Do not copy Castlevania, Ninja Gaiden, Mega Man, or another reference game's castle outline, room geometry, enemy placement, palette, tiles, music, UI, or other recognizable expression. Keep Star Tide's original narrative, enemies, environments, and visual language.
