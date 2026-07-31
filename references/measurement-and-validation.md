# Measurement and validation

## Contents

1. Evidence hierarchy
2. Movement harness
3. Jump envelope
4. Combat and damage spacing
5. Camera and viewport
6. Default geometry guardrails
7. Reachability and runtime proof
8. Telemetry
9. Confidence and claims

## 1. Evidence hierarchy

Use, from strongest to weakest:

1. repeatable public-input runtime traces from the active scene;
2. targeted project tests using the active controller;
3. active runtime constants and state transitions;
4. theoretical calculation;
5. design-document values;
6. generic Skill defaults.

Do not present a weaker source as measured truth. When runtime and document values differ, report the mismatch and design against the active runtime unless project authority says otherwise.

## 2. Movement harness

Run the target project's supported Godot wrapper. Use a fixed physics tick, stable seed, and the same public input actions available to the player.

For each trial record:

- engine and build identifier;
- active scene and controller;
- physics tick;
- start position and grounded state;
- input action timeline;
- position and velocity per tick;
- state-machine transitions;
- collision contacts;
- camera position;
- landing surface and result;
- source test command.

Repeat inputs that can vary. Report median, minimum, maximum, and run count. Treat an input as reliable only when the required route succeeds across the project's accepted variance.

Do not directly assign the player position in the main-route proof. Teleportation is acceptable only for isolated unit checks that are not cited as end-to-end playability.

## 3. Jump envelope

At minimum sample:

- stationary tap;
- stationary hold;
- running tap after stable speed;
- running hold after stable speed;
- early and late direction release;
- maximum forward air control;
- reversal in air;
- coyote input;
- buffered landing input;
- wall jump, dash, double jump, or grapple when active.

Use this `jump_envelope.csv` header:

```csv
trial_id,input_profile,seed,tick_rate,start_x,start_y,apex_x,apex_y,landing_x,landing_y,airtime_s,apex_height,horizontal_distance,landing_success,collision_surface,trace_path,notes
```

Keep world-axis convention explicit. Store positive `apex_height` as rise above the start foot position.

Theoretical constant-gravity values may be useful as a sanity check:

```text
time_to_apex = abs(initial_vertical_speed) / gravity
apex_height = initial_vertical_speed^2 / (2 * gravity)
```

Do not use these equations as the envelope when the controller changes gravity, clamps fall speed, applies root motion, delays takeoff, blends animation and physics, or changes velocity by state.

## 4. Combat and damage spacing

Measure:

- player hurtbox bounds by relevant state;
- attack startup, active, and recovery time;
- attack reach and vertical coverage;
- combo root displacement and cancel windows;
- safe platform width for one attack and a full combo;
- enemy hurtbox and contact range;
- enemy warning, active, and recovery timing;
- enemy pursuit and activation range;
- player damage stun and knockback;
- pit proximity that turns one hit into a fall;
- projectile or hazard reaction window;
- camera visibility at the first actionable warning.
- every selected grunt's actual locomotion, activation, telegraph, attack, recovery, and bypass behavior;
- every required Boss phase's warning, response window, arena reach, lock/release, and examined player verb.

Use real overlap behavior. A drawn VFX boundary is not automatically the attack box, and an attack's nominal event frame is not automatically the full active window.

`combat_spacing_metrics.md` should distinguish:

| Category | Example |
| --- | --- |
| measured | runtime overlap begins at 91 px |
| authored threshold | ordinary approach surface provides 128 px |
| exception | Boss sweep needs 176 px and has 0.8 s warning |
| unknown | knockback near moving platform not yet traced |

## 5. Camera and viewport

Record logical and display resolutions separately. Measure:

- logical viewport width and height;
- player screen position inside dead zones;
- forward look-ahead;
- reversal delay;
- vertical follow conditions;
- camera speed and smoothing;
- world bounds;
- local lock zones and release behavior;
- the first frame each landing, enemy, hazard, and warning becomes visible.

For every mandatory commitment ask:

```text
What does the player know on the last reversible frame?
```

If a landing or lethal danger is absent then, the design needs a camera, route, or warning change.

## 6. Default geometry guardrails

Project-specific measured thresholds override these defaults.

Let:

```text
R = measured reliable maximum running-jump horizontal distance
W = player collider width
```

Use:

```text
ordinary main-route jump <= 0.65 * R
difficult main-route jump <= 0.80 * R
ordinary landing width >= 1.50 * W
```

Also:

- prohibit near-100% main-route jumps;
- prohibit mandatory blind jumps;
- keep a new mechanic's first test free of unrelated lethal pressure;
- keep ordinary cells at no more than two independent threat categories;
- place recovery after at most two consecutive high-pressure cells;
- keep enemies off precision landing points unless the threat is visible, taught, and has a safe response;
- make optional challenge routes the home for geometry above main-route thresholds.

Ratios describe design margin, not difficulty by themselves. A short jump can still be unfair because of camera, acceleration, knockback, input timing, landing width, or enemy pressure.

## 7. Reachability and runtime proof

Use layered validation:

1. schema and ID validation;
2. static geometry checks against measured thresholds;
3. collision and scene-load tests;
4. targeted traversal tests;
5. full public-input main-route playthrough;
6. reverse/return checks where intended;
7. checkpoint and fall recovery;
8. independent review;
9. human playtesting for readability, feel, and age fit.

Automated reachability must model the real controller or remain a conservative geometric check. A grid flood fill that ignores jump state, acceleration, one-way platforms, hazards, and camera cannot prove the ACT playable.

Required runtime evidence:

- player and camera world-coordinate progression;
- cell/landmark entry order;
- required jump/wall-jump/dash counts;
- source and redesign scene identity;
- no debug teleport or invulnerability in the cited run;
- exit or Boss completion from normal input;
- selected grunt roles exercised on their authored supporting terrain;
- required Boss responses foreshadowed earlier and exercised in the fight;
- representative screenshots from distinct world positions.

## 8. Telemetry

Use this `playtest_log.csv` header:

```csv
session_id,build_id,seed,cell_id,event_type,world_x,world_y,elapsed_s,source_id,checkpoint_id,route_id,retry_count,details_json
```

Recommended event types:

- `cell_enter`, `cell_exit`;
- `damage`, `death`, `fall`;
- `checkpoint`;
- `retry`;
- `route_enter`, `route_exit`;
- `secret_found`;
- `reward_collected`;
- `boss_enter`, `boss_clear`;
- `act_exit`.

Keep `details_json` JSON-safe. Do not log contact details, credentials, local absolute paths, or unrelated player data.

Summarize:

- median and outlier dwell time by cell;
- damage/death/fall clusters;
- retries by checkpoint;
- route selection;
- abandoned or bypassed encounters;
- rewards and secrets found;
- required mechanics actually used;
- mismatches between authored intent and behavior.

## 9. Confidence and claims

Use explicit states:

- `unmeasured`: inferred from code or document only;
- `measured`: repeatable active-runtime trace exists;
- `preview_ready`: the measured interactive HTML scene simulation is rendered and ready for user review;
- `preview_approved`: the user explicitly approved the selected candidate and current preview-data SHA-256;
- `greybox_passed`: runtime load, main route, evidence, and P0/P1 closure pass;
- `dressed_passed`: visual work passes without gameplay-geometry drift;
- `human_review_pending`: automation passes but feel/readability remains unconfirmed.

Never inherit a score from an earlier scene, prototype, or controller revision. Never call a partial chapter, slice, or room a complete ACT.
