# Long-level and campaign HTML review

## Contents

1. When this profile applies
2. Review-speed contract
3. Three review scales
4. Chapter identity contract
5. Data shape
6. Static player proxy
7. Authoring and rendering
8. Browser acceptance
9. Structured audit worksheet
10. Approval boundary

## 1. When this profile applies

Use this profile when the requested scope contains multiple chapters, acts, stages,
or a continuous level too long to judge efficiently with ordinary camera-follow
controls. As a practical trigger, apply it when either condition is true:

- the preview represents at least two named chapters or stages;
- the selected route is longer than roughly six logical viewports.

This profile extends `html-preview-gate.md`; it does not weaken the measured-geometry,
approval-hash, originality, or Godot write gates.

The lesson from regression task `019fb6de-9319-7bb0-95db-1a5ba36cdec5` is that a
complete long-map HTML file can still be a poor review surface. The reviewer must be
able to reach any chapter immediately, watch the route quickly, and distinguish the
chapter's space without reading a separate design document.

## 2. Review-speed contract

A campaign preview must make slow manual traversal optional. Provide:

- one-click chapter selection;
- an automatic main-route tour;
- selectable review speeds, normally including `1`, `2`, `4`, and `6`;
- a scrubber for instant positioning inside the active chapter;
- camera-follow and active-chapter overview modes;
- visible chapter progress and the current chapter title;
- keyboard chapter navigation when practical.

The interaction target is:

- reach any chapter in no more than two deliberate interactions;
- begin or stop automatic review in one interaction;
- scrub to any point in the active chapter in one interaction;
- inspect one ordinary chapter in seconds rather than replaying the whole campaign.

Do not force the user to hold Right through tens of thousands of world units. Do not
fit an entire campaign into one unreadably compressed canvas and call that an overview.

## 3. Three review scales

Organize long-preview information at three scales:

1. **Candidate:** compare the distinct global campaign structures and recommendation.
2. **Chapter:** review one chapter's silhouette, palette, landmark, available abilities,
   encounter focus, scene direction, route, and progress.
3. **Cell:** inspect purpose, decision, teaching stage, pressure, enemies, hazards,
   rewards, camera communication, and failure readability.

The default canvas scope is the active chapter. Candidate switching preserves the
active chapter and relative route progress for direct A/B comparison. Chapter overview fits only the active chapter;
camera-follow shows the intended viewport. The chapter strip supplies campaign-wide
orientation without crushing all geometry into a single miniature.

Prefer one self-contained HTML file so candidate, chapter, and cell comparisons remain
coherent. Split files only when browser memory or project-native tooling makes one file
impractical, and provide an index with the same hash and chapter navigation.

## 4. Chapter identity contract

Every chapter must earn a distinct identity in gameplay space, not merely in prose or
background color. Record at least:

- `form`: the traversal silhouette or spatial skeleton;
- `motif` or explicit `backdrop_shapes`;
- `palette`: three to eight local `#RRGGBB` colors;
- `landmark`: the navigational anchor;
- `focus`: what the reviewer should judge;
- `scene_note`: composition and visual-guidance intent;
- `ability`: verbs available by this chapter, not imaginary tutorial actions;
- stable `start_x`, `end_x`, and assigned cell IDs.

For a campaign with four or more chapters, at least 75% of chapter `form` values must
be unique. A repeated flat corridor with different names, enemies, colors, or props is
not a distinct chapter. If two chapters deliberately reprise a form, vary the route
logic, vertical relationship, commitment pattern, encounter support surfaces, or Boss
arena function and explain the reprise.

The selected candidate's chapter assignments must cover every selected cell exactly
once. Chapter ranges may touch but must not overlap. The candidate world width must
cover the final chapter.

## 5. Data shape

Add `review` and `campaign` to ordinary scene-preview data:

```json
{
  "review": {
    "mode": "campaign",
    "auto_tour": true,
    "tour_speeds": [1, 2, 4, 6],
    "default_tour_speed": 6,
    "checks": [
      {
        "id": "route_readability",
        "label": "Entrance, routes, and exit are readable before commitment"
      }
    ]
  },
  "campaign": {
    "title": "Campaign design review",
    "review_only": true,
    "chapters": [
      {
        "index": 1,
        "title": "Tide Gate",
        "short": "Learn the rising route",
        "spark": "Gate wakes",
        "form": "rising_steps",
        "motif": "tide-gates",
        "palette": ["#0D2A45", "#16334C", "#55758A", "#D4AF68"],
        "landmark": "split moon gate",
        "focus": "Can the upper and lower routes be read before commitment?",
        "scene_note": "Frame the gate before the first irreversible jump.",
        "ability": "run, jump, sword attack",
        "start_x": 0,
        "end_x": 2560,
        "cells": ["CAMPAIGN-C01-CELL01", "CAMPAIGN-C01-CELL02"]
      }
    ]
  }
}
```

Historical campaign preview data that already contains a valid `campaign` object but
no `review` object remains renderable; the template applies the default tour speeds.
New campaign packages should write `review.mode: campaign` explicitly.

Candidate geometry may tag platforms, routes, encounters, rewards, and other items with
`chapter_index`. If omitted, the renderer assigns scope from `x`, `start_x`, or the
first route point. Explicit tags are safer for elements that cross a chapter boundary.

Optional `backdrop_shapes` support simple original `rect`, `circle`, `polygon`, and
`polyline` scene motifs. They communicate silhouette and landmark intent; they are not
final art and must not reproduce protected level imagery.

## 6. Static player proxy

Use a small, already-authorized static player image when it makes scale, pose, facing,
or scene composition easier to judge. Animation is not required for the design gate.
The renderer accepts PNG, JPEG, or WebP and embeds it into the offline HTML:

```bash
python3 <skill-dir>/scripts/act_map_tool.py preview \
  --data <package>/scene_preview_data.json \
  --output <package>/scene_preview.html \
  --player-sprite <small-authorized-player-image.png>
```

Optionally set `visual_frame_width`, `visual_frame_height`, and `visual_scale` in the
player object. The collider remains visible as an overlay and remains the gameplay
authority. If no image is available, the template uses a human-readable geometric
proxy rather than blocking review.

Do not add private or unlicensed media to the Skill repository. Do not paste Base64
payloads into the conversation. The command prints the static sprite SHA-256 so the
review package can record provenance separately from the preview-data approval hash.

## 7. Authoring and rendering

For a long scope:

1. Establish the global candidate structures.
2. Divide the selected candidate into named chapter ranges.
3. Give each chapter a distinct form, scene direction, landmark, and ability state.
4. Assign every selected cell to exactly one chapter.
5. Tag chapter-local geometry and encounters where coordinate inference is ambiguous.
6. Render the self-contained HTML, optionally with a static player proxy.
7. Inspect candidate, chapter, and cell scales before presenting it.

Fast review controls do not excuse incomplete content. Auto-tour must follow the
authored main route, not a decorative line that bypasses encounters or geometry. The
scrubber is a review navigation tool and is not evidence that the route is playable.

## 8. Browser acceptance

Before presenting a campaign preview, exercise the actual rendered file in a browser:

- all expected chapter buttons exist in order;
- every button changes the active title, chapter card, geometry scope, and progress;
- automatic tour visibly advances the static proxy along the active main route;
- speed selection changes tour speed;
- the scrubber reaches the start, middle, and end of a chapter;
- camera-follow and chapter-overview modes remain legible;
- candidate switching preserves the chapter and relative progress without showing stale geometry;
- player image loads, or the fallback proxy remains readable;
- current-cell details change with position;
- the displayed data SHA-256 matches renderer output;
- the console has no new error and no unexpected warning;
- no HTTP request is needed for normal review.
- per-scope checks, notes, conclusions, next-unreviewed navigation, feedback copy,
  local reload persistence when supported, and incomplete-audit approval blocking work.

Browser acceptance proves the review interface works. It does not prove Godot physics,
AI, collision, or playability.

## 9. Structured audit worksheet

Review every candidate at campaign, chapter, and cell scales, but record conclusions at
the chapter scope so the feedback stays actionable. The bundled worksheet records:

- configurable checklist values;
- `pending`, `passed`, or `changes` conclusion;
- a concrete free-text issue/desired-change note;
- structure counts for cells, routes, enemies, Bosses, hazards, checkpoints, rewards;
- next-unreviewed navigation and current-candidate completion totals.

Records use `preview SHA-256 × candidate ID × chapter index` keys. They remain outside
`scene_preview_data.json`, so reviewing does not invalidate the design hash. Copy the
complete current-candidate feedback into the task before revising data. A chapter marked
`changes` must not be rationalized away during Godot implementation.

The “all confirmed” shortcut checks every criterion for the current scope and marks it
passed; it does not inspect the design automatically. Use it only after visually judging
the scope. The approval-text shortcut remains blocked until every scope of the
recommended candidate is passed.

## 10. Approval boundary

The user still approves the exact scope, candidate, revision, and preview-data SHA-256.
Fast traversal, polished scene motifs, successful browser QA, and the agent's preferred
candidate are not approval. Present the HTML and stop before any Godot greybox write.

If the user rejects a chapter in design review, change the candidate/beat sheet and
preview data first. Do not implement the rejected structure and attempt to repair it
inside Godot. Regenerate the HTML and hash, then request approval again.
