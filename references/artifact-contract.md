# ACT design-package contract

## Contents

1. Scaffold
2. Manifest shape
3. Cell and jump rules
4. Validation evidence
5. Beat sheet
6. CLI behavior
7. Relationship to project-native data

## 1. Scaffold

`act_map_tool.py init` creates:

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

The command refuses to overwrite known files unless `--force` is passed. `--force` replaces only those known scaffold files in the exact output directory; it does not delete other content.

The untouched scaffold intentionally fails the plan gate. It becomes an authored plan only after game-context synthesis, the current-map audit in redesign mode, three candidate scores, selected candidate, rationale, and beat sheet are complete and recorded in `plan_evidence`.

`scene_preview_data.json` includes a `review` object. Ordinary ACT previews use
`mode: act`. Multi-chapter or long-level previews use `mode: campaign` plus a
`campaign` object whose ordered chapter ranges cover every selected-candidate cell
exactly once. Each chapter records a distinct traversal `form`, motif or backdrop
shapes, palette, landmark, focus, scene note, available abilities, and stable range.
Optional `review.checks` contains 1–12 objects with unique stable `id` and nonempty
`label`; the renderer supplies the general ACT audit checklist when omitted. Worksheet
results are browser-local review state, not preview data or manifest approval evidence.
See `campaign-html-preview.md` for the complete long-review contract.

## 2. Manifest shape

Schema version 1 uses this shape:

```json
{
  "schema_version": 1,
  "phase": "plan",
  "task_mode": "generate",
  "act_id": "moon_archive",
  "source_scene": "",
  "redesign_scene": "res://levels/moon_archive_greybox.tscn",
  "known_mechanics": ["move", "jump", "attack"],
  "design_recipe": {
    "teaching_clarity": 0.6,
    "spatial_layering": 0.25,
    "forward_pressure": 0.15
  },
  "originality": {
    "copies_specific_layout": false,
    "notes": "Only abstract teaching, spatial, and pacing principles are used."
  },
  "design_context": {
    "background": {
      "source_paths": ["docs/world/moon_archive.md"],
      "summary": "A moonlit archive is being rewritten by a mechanical binder.",
      "act_purpose": "Climb from public stacks to the sealed index and stop the rewrite.",
      "location_progression": ["public stacks", "catalog lift", "sealed index"],
      "landmarks": ["tilted moon dial", "hanging index bell"]
    },
    "player_verbs": ["run", "jump", "sword_attack"],
    "grunt_roster": [
      {
        "id": "shield_clerk",
        "source_paths": ["res://enemies/shield_clerk.gd"],
        "role": "front-facing space holder",
        "locomotion": "slow ground patrol",
        "attack_pattern": "guard then short counter",
        "telegraph": "raises a glowing ledger",
        "counterplay": "take the upper bypass or punish recovery",
        "terrain_synergy": "wide lower platform below an optional ledge"
      }
    ],
    "no_grunt_rationale": "",
    "boss": {
      "required": true,
      "id": "archive_binder",
      "source_paths": ["res://bosses/archive_binder.gd"],
      "phases": ["index sweep", "page lock"],
      "mechanics": ["horizontal sweep", "temporary route lock"],
      "arena_requirements": ["wide floor", "two safe upper shelves"],
      "foreshadowing_requirements": ["sweep_warning"],
      "not_required_rationale": ""
    },
    "classic_inspirations": [
      {
        "source": "classic action-platform teaching analysis",
        "abstract_principles": [
          "show a rule safely before combining it",
          "tie enemy roles to approach surfaces"
        ],
        "copies_specific_expression": false
      }
    ]
  },
  "plan_evidence": {
    "authored": true,
    "score_status": "provisional",
    "audit_path": "",
    "context_path": "docs/level_design/moon_archive/game_context.md",
    "beat_sheet_path": "docs/level_design/moon_archive/beat_sheet.csv",
    "candidate_scorecard_path": "docs/level_design/moon_archive/candidate_scorecard.md",
    "selected_candidate_id": "balanced",
    "selection_rationale": "The balanced candidate scored highest and passed all viability gates."
  },
  "design_preview": {
    "required": true,
    "authored": false,
    "status": "not_ready",
    "html_path": "docs/level_design/moon_archive/scene_preview.html",
    "data_path": "docs/level_design/moon_archive/scene_preview_data.json",
    "data_sha256": "",
    "selected_candidate_id": "",
    "covered_cell_ids": [],
    "simulated_systems": [],
    "uses_measured_metrics": false,
    "user_approval": {
      "approved": false,
      "approved_by": "",
      "approved_candidate_id": "",
      "approved_data_sha256": "",
      "evidence": ""
    }
  },
  "player_metrics": {
    "measured": false,
    "measurement_sources": [],
    "collider_width": 32.0,
    "collider_height": 48.0,
    "run_speed": 240.0,
    "max_run_jump_distance": 180.0,
    "max_jump_height": 64.0,
    "attack_reach": 72.0,
    "viewport_width": 640.0,
    "viewport_height": 360.0
  },
  "thresholds": {
    "normal_jump_ratio": 0.65,
    "hard_jump_ratio": 0.8,
    "min_landing_width_ratio": 1.5,
    "max_concurrent_threats": 2,
    "max_consecutive_high_pressure_cells": 2
  },
  "cells": [
    {
      "id": "MOON-ARCHIVE-CELL01",
      "order": 1,
      "purpose": "Establish direction and safely show the primary movement rule.",
      "decision": "Choose the safe main line or the optional upper reward line.",
      "primary_mechanic": "core_move",
      "teaching_stage": "show",
      "supporting_mechanics": [],
      "environment_story_beat": "The public stacks visibly bend toward the sealed index.",
      "landmark": "tilted moon dial",
      "enemy_roles": ["shield_clerk"],
      "boss_foreshadowing": ["sweep_warning"],
      "boss_encounter": false,
      "start_x": 0.0,
      "end_x": 640.0,
      "pressure": "low",
      "threats": [],
      "jumps": [],
      "camera_previews_action": true,
      "failure_readable": true,
      "recovery_after": true,
      "checkpoint": true,
      "exit_cue": "A lit opening frames the next cell.",
      "exception_rationale": ""
    },
    {
      "id": "MOON-ARCHIVE-CELL02",
      "order": 2,
      "purpose": "Examine learned positioning against the Archive Binder.",
      "decision": "Stay low for a direct punish or use the shelves for a safer reset.",
      "primary_mechanic": "core_move",
      "teaching_stage": "exam",
      "supporting_mechanics": ["attack"],
      "environment_story_beat": "The sealed index opens and the hanging bell starts the final rewrite.",
      "landmark": "hanging index bell",
      "enemy_roles": [],
      "boss_foreshadowing": [],
      "boss_encounter": true,
      "start_x": 640.0,
      "end_x": 1280.0,
      "pressure": "high",
      "threats": ["boss_sweep"],
      "jumps": [],
      "camera_previews_action": true,
      "failure_readable": true,
      "recovery_after": true,
      "checkpoint": false,
      "exit_cue": "The restored moon dial illuminates the exit.",
      "exception_rationale": ""
    }
  ],
  "checkpoints": [
    {
      "id": "moon_archive_start",
      "after_cell_id": "MOON-ARCHIVE-CELL01",
      "kind": "start"
    }
  ],
  "validation_evidence": {
    "runtime_load_passed": false,
    "main_route_passed": false,
    "test_commands": [],
    "screenshots": [],
    "movement_trace": "",
    "playtest_log": "",
    "independent_review": {
      "completed": false,
      "p0_open": 0,
      "p1_open": 0
    },
    "greybox_geometry_unchanged": false,
    "visual_readability_review": false
  }
}
```

Top-level unknown keys are allowed so a project can add provenance and adapter metadata.

`task_mode` is `generate` or `redesign`. `source_scene` may be empty only for `generate`; `redesign_scene` is the protected output scene in both modes. Legacy schema-1 manifests without `task_mode` or `design_context` remain readable as redesign manifests and receive an upgrade warning.

## 3. Cell and jump rules

Required cell fields:

```text
id
order
purpose
decision
primary_mechanic
teaching_stage
environment_story_beat
landmark
enemy_roles
boss_foreshadowing
boss_encounter
start_x
end_x
pressure
threats
jumps
camera_previews_action
failure_readable
recovery_after
checkpoint
exit_cue
```

`teaching_stage` is one of:

```text
show
test
combine
vary
exam
recovery
```

Use `primary_mechanic: "none"` only with `teaching_stage: "recovery"`. A mechanic listed in `known_mechanics` may begin at `test`; a new mechanic must first appear at `show`. A mechanic's stage cannot regress.

`pressure` is `low`, `medium`, or `high`.

`enemy_roles` contains IDs from `design_context.grunt_roster`. Every selected grunt must appear in at least one cell. `boss_foreshadowing` contains IDs from `boss.foreshadowing_requirements`; every required item must appear before the Boss exam. A required Boss needs a cell with `boss_encounter: true`.

Each jump object uses:

```json
{
  "id": "jump_01",
  "distance": 84.0,
  "classification": "normal",
  "landing_width": 96.0,
  "landing_visible": true,
  "main_route": true,
  "exception_rationale": ""
}
```

`classification` is `normal`, `hard`, or `optional`.

- A normal main-route jump must stay within `normal_jump_ratio * max_run_jump_distance`.
- A hard main-route jump must stay within `hard_jump_ratio * max_run_jump_distance`.
- An optional jump beyond the hard ratio requires a rationale.
- A main-route landing must be visible.
- A main-route landing width must meet `min_landing_width_ratio * collider_width`.

`threats` contains independent attention categories, not raw enemy count. Three walkers with the same timing may be one threat category; a walker, moving platform, and off-axis projectile are three.

Exceeding the configured threat or pressure limit requires an exception rationale, and main-route safety still applies.

## 4. Validation evidence

For `phase: plan`:

- `plan_evidence.authored` must be true;
- `plan_evidence.score_status` must be `provisional` or `measured`;
- context, beat-sheet, scorecard, selected-candidate, and rationale fields must be nonempty;
- audit must be nonempty in `redesign` mode and may be empty in `generate` mode;
- background, player verbs, grunt selection or exception, Boss design or exception, classic abstractions, environment/story beats, roster use, and Boss foreshadowing must pass;
- structure and authored thresholds must pass;
- `measured: false` is a warning;
- runtime evidence may remain false or empty.

An initialized but untouched scaffold returns a plan-gate error. This distinguishes “files were created” from “a generation/redesign plan was authored.”

If active metrics are absent or stale, `score_status` must remain `provisional`. Greybox and dressed gates require `score_status: "measured"`, meaning the chosen candidate and scorecard were refreshed against current active-runtime measurements.

For `phase: preview`:

- measured player metrics and measured candidate scoring are required;
- `design_preview.authored` must be true;
- status must be `ready_for_review` or `approved`;
- HTML/data paths, selected candidate, data SHA-256, and every manifest cell ID must be present;
- simulated systems must cover traversal geometry, camera/visibility, routes/rewards, pacing, checkpoints/recovery, world landmarks, and any required grunt/Boss content;
- `uses_measured_metrics` must be true;
- CLI validation must find the referenced JSON and HTML, recompute the JSON SHA-256, and verify that the HTML embeds the current data, hash, selected candidate, and manifest cells;
- campaign preview data must cover the selected cells exactly once and pass the distinct chapter-silhouette rule;
- user approval may remain false while the artifact is being presented.

For `phase: greybox`:

- `measured` must be true;
- `measurement_sources` must be nonempty;
- the HTML preview must be approved explicitly by the user;
- approved candidate and preview-data SHA-256 must match the current preview;
- approval evidence must be nonempty;
- `runtime_load_passed` and `main_route_passed` must be true;
- test commands, screenshots, movement trace, and playtest log must be present;
- independent review must be complete;
- P0 and P1 open counts must be zero.

For `phase: dressed`, all greybox requirements apply, plus:

- `greybox_geometry_unchanged` must be true;
- `visual_readability_review` must be true.

A path or command string is evidence metadata, not proof that the file or test exists. The lead agent must verify artifacts in the target project before setting pass fields.

## 5. Beat sheet

Generated `beat_sheet.csv` uses:

```csv
cell_id,order,purpose,decision,primary_mechanic,teaching_stage,environment_story_beat,landmark,enemy_roles,boss_foreshadowing,boss_encounter,start_x,end_x,pressure,threat_count,checkpoint,recovery,exit_cue
```

Use `|` to separate multiple roster or foreshadowing IDs in a CSV cell. Keep the CSV and manifest synchronized. The validator reads the manifest; project-specific tests may consume either form.

Generated `roster_boss_matrix.csv` uses:

```csv
content_id,content_type,role_or_phase,source_path,player_decision,terrain_or_arena_synergy,telegraph,counterplay,introduction_cell,combination_cell,exam_cell,notes
```

## 6. CLI behavior

Initialize:

```bash
python3 scripts/act_map_tool.py init \
  --output <dir> \
  --act-id <id> \
  --mode generate \
  --output-scene <res://new_greybox.tscn> \
  --viewport-width 640 \
  --viewport-height 360
```

For an existing level, use `--mode redesign --source-scene <res://source.tscn>`. `--redesign-scene` remains an alias for `--output-scene`.

Render the standalone HTML scene preview:

```bash
python3 scripts/act_map_tool.py preview \
  --data <dir>/scene_preview_data.json \
  --output <dir>/scene_preview.html \
  --player-sprite <optional-small-authorized-player-image.png>
```

Omit `--player-sprite` when the fallback proxy is sufficient. The renderer validates
the preview JSON, embeds it and any optional PNG/JPEG/WebP proxy into the offline HTML,
prints the preview-data SHA-256 and separate static-sprite SHA-256, and never grants
approval. Preview, greybox, and dressed CLI validation then re-reads those files;
editing the JSON or leaving a stale HTML invalidates the gate even if the manifest was
not updated.

Validate:

```bash
python3 scripts/act_map_tool.py validate \
  --manifest <dir>/act_manifest.json \
  --phase plan \
  --report <dir>/validation_report.md
```

Options:

- `--strict`: fail on warnings as well as errors;
- `--phase`: override the manifest phase for this validation run;
- `--report`: write a Markdown report.

Exit codes:

| Code | Meaning |
| ---: | --- |
| 0 | no errors; warnings may exist unless `--strict` |
| 1 | validation errors, or warnings under `--strict` |
| 2 | CLI, filesystem, or JSON input error |

## 7. Relationship to project-native data

The manifest is a portable design and acceptance layer. It is not a replacement for a mature project schema.

When a project already uses GDScript dictionaries, JSON, tile data, custom `Resource` classes, or scene generators:

- keep project-native data authoritative for runtime;
- map stable IDs and metrics into the manifest;
- add project tests that compare the two;
- avoid introducing a parallel runtime system merely to satisfy the Skill;
- preserve JSON-safe checkpoints and host contracts.
