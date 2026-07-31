# Interactive HTML design-preview gate

## Contents

1. Purpose
2. Mandatory sequence
3. Preview fidelity
4. Scene-preview data
5. Interaction and presentation
6. Design-semantic checks
7. User approval contract
8. Revision and invalidation
9. Handoff checklist

## 1. Purpose

Use a cheap, editable HTML simulation to expose a bad level concept before Godot implementation makes it expensive and encourages defensive patching. The preview is the user's design-review surface for topology, pacing, encounter roles, Boss flow, camera communication, world identity, and visual hierarchy.

The HTML is not:

- a Markdown beat sheet;
- a static minimap;
- a screenshot of rectangles;
- a final-art promise;
- runtime or playability proof;
- permission to touch the formal Godot scene.

It must be a standalone interactive scene simulation that the user can open without installing dependencies or running a server.

## 2. Mandatory sequence

For every generation, redesign, rebuild, or greybox request:

1. Trace the active world, player, grunt, Boss, camera, and level runtime.
2. Measure the active controller and combat envelope.
3. Generate and score three structurally distinct candidates.
4. Select and explain the recommended candidate.
5. Author `scene_preview_data.json`.
6. Render `scene_preview.html` with:

   ```bash
   python3 <skill-dir>/scripts/act_map_tool.py preview \
     --data <package>/scene_preview_data.json \
     --output <package>/scene_preview.html
   ```

7. Set the manifest preview status to `ready_for_review`, validate with `--phase preview`, and inspect the HTML.
8. Give the user a clickable local HTML file and a short list of decisions to review.
9. Stop. Do not create or modify Godot scene/data/runtime files in the turn that first presents that revision.
10. If the user requests changes, revise the plan and preview, then repeat from step 5.
11. Begin the protected Godot greybox only after explicit approval of the current candidate and preview-data SHA-256.

“Automatic” authorizes steps 1–8 without asking routine questions. It never authorizes step 11.

## 3. Preview fidelity

Model design truth closely enough that approval is meaningful:

- use the measured collider, run speed, jump height/distance, wall jump, dash, attack reach, and camera viewport when present;
- represent every authored cell at its intended relative length and height;
- draw solid, one-way, wall-jump, hazard, fall, and recovery surfaces distinctly;
- show main, optional, reward, secret, and return paths;
- show camera framing, look-ahead, locks, landing visibility, and irreversible commitments;
- place checkpoints, fall anchors, rewards, landmarks, and exits;
- place selected grunts on their intended support surfaces and show activation, warning, attack, pursuit, and disengagement ranges;
- model the Boss arena dimensions, entry, lock, safe reset space, required response loop, defeat, and release;
- expose pressure/recovery rhythm and the selected teaching stage for every cell;
- use target-world nouns, color hierarchy, silhouettes, and landmark intent so the user can judge whether the level belongs to the game.

Proxy shapes and original placeholder art are acceptable. Generic boxes are not acceptable when they hide whether a “folded wall,” “roof route,” “archive court,” or other key scene idea has a readable silhouette.

The preview may simplify animation, damage, AI, and physics, but it must label each simplification. Do not claim that HTML proves Godot reachability.

## 4. Scene-preview data

Keep preview truth in `scene_preview_data.json`; regenerate HTML instead of hand-editing the rendered file.

Top-level fields:

```text
schema_version
act_id
title
revision
selected_candidate_id
player
camera
candidates
```

Each candidate contains:

```text
id
label
summary
world
cells
platforms
one_way_platforms
walls
hazards
enemies
bosses
checkpoints
rewards
routes
```

Include all three candidates when comparison remains useful. At minimum, simulate the selected candidate completely; do not offer two empty alternatives merely to satisfy candidate count.

Mirror every manifest cell ID in the selected candidate. Keep the manifest, beat sheet, preview data, and selected candidate synchronized.

## 5. Interaction and presentation

The bundled template provides:

- candidate switching;
- whole-map and camera-follow views;
- proxy movement, jump, and attack;
- cell, route, range, and label overlays;
- minimap progress;
- current-cell purpose, decision, teaching stage, pressure, story beat, and landmark;
- selected candidate and preview SHA-256;
- copyable approval text.

Extend the HTML when the level requires wall jump, dash, climb, moving platforms, switches, destructibles, water, gravity changes, escort behavior, or other design-critical interaction. A generic walk-and-jump preview is insufficient when it hides the main design risk.

Keep the preview offline:

- use no CDN, analytics, remote font, or external runtime dependency;
- embed preview data in the rendered HTML;
- do not include credentials, private media, vendor responses, or copyrighted reference maps;
- prefer a single HTML handoff unless local assets are essential.

## 6. Design-semantic checks

Before presenting the preview, verify:

- every teaching beat maps to an actual player verb or a real enemy warning-and-counterplay pair;
- no cell labels a Boss action as a player ability;
- Boss foreshadowing teaches a response principle without duplicating the complete Boss reveal;
- every optional route has a visible tradeoff in safety, time, reward, information, or mastery;
- tutorial text is not carrying information that the geometry, camera, enemy warning, or visual language should convey;
- the selected grunts produce different decisions, not only different coordinates;
- the user can identify entrance, playable surface, immediate decision, danger, landmark, and exit without reading the design documents;
- each region has a distinct gameplay silhouette, not only a different texture or background;
- the climax uses previously established verbs and rules;
- the post-climax route, exit, and narrative payoff are present.

If a reviewer or user asks “What is that object/action for?”, treat it as evidence of a design-communication failure. Revise the preview instead of explaining the ambiguity away.

## 7. User approval contract

The user approves a tuple:

```text
ACT scope
selected candidate ID
preview-data SHA-256
revision
```

Record it in:

```text
design_preview.status = "approved"
design_preview.user_approval.approved = true
design_preview.user_approval.approved_by = "user"
design_preview.user_approval.approved_candidate_id
design_preview.user_approval.approved_data_sha256
design_preview.user_approval.evidence
```

Valid evidence is an explicit user message or task-turn reference approving the presented revision. The agent cannot self-approve. A score, validator pass, reviewer result, previous ACT approval, silence, “automatic,” or authorization to edit the repository is not design approval.

When the user's response is ambiguous, remain at the preview gate and ask one concise approval question. Do not continue editing Godot while waiting.

## 8. Revision and invalidation

Any change to preview data changes the SHA-256 and invalidates approval, including:

- cell order, length, height, route, or geometry;
- enemy, hazard, checkpoint, reward, or Boss placement;
- camera behavior;
- player-envelope assumptions;
- teaching purpose or required response;
- selected candidate;
- scene identity or landmark plan that materially changes readability.

After a change:

1. set `status` to `changes_requested` or `ready_for_review`;
2. set `user_approval.approved` to false;
3. clear prior approval candidate, hash, and evidence;
4. regenerate HTML;
5. validate the preview phase;
6. present the new hash and stop again.

Minor copy edits outside preview data do not require a new approval. When uncertain, regenerate.

## 9. Handoff checklist

Before presenting:

- preview JSON renders without error;
- selected candidate matches the plan;
- every manifest cell appears;
- required systems are listed in `simulated_systems`;
- traversal uses measured metrics;
- no missing or fake player verb remains;
- CLI validation recomputes the JSON hash and confirms that the HTML embeds the current data rather than an older revision;
- preview-phase validation has zero errors;
- the HTML opens offline and controls work;
- the SHA-256 shown in the HTML matches the renderer output.

Present:

- the HTML link;
- the recommended candidate ID;
- three to five design decisions the user should inspect;
- known simplifications;
- an explicit statement that no Godot implementation will begin before approval.

After approval, keep the approved HTML and JSON as the baseline for Godot implementation. If the Godot greybox materially diverges, return to this gate rather than rationalizing the divergence.
