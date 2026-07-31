# AGENTS.md

## Skill identity

`sloth-2d-act-mapcreate-skill` is a reusable Codex Skill for automatically generating new or redesigned Godot 4 2D side-scrolling ACT levels. It turns the target game's world/background, active player verbs, grunt roster, and Boss design into original terrain and encounter structure, using classic games only for abstract level grammar. Auditing an existing map is an optional entry path, not the Skill's primary identity. Its main project adapter targets 《星潮之战》 in the `godotforadventure` repository, while the core workflow must remain useful for other Godot ACT projects.

The source directory is the only development truth. The installed copy under `~/.codex/skills/sloth-2d-act-mapcreate-skill` is a deployment artifact.

## Required inputs

- A Godot project containing `project.godot`.
- The user's requested ACT, stage, scene, challenge ID, new-level brief, or redesign scope.
- Applicable project `AGENTS.md` files and their required documents.
- The active world/background sources and the ACT's narrative purpose.
- The active player, combat, damage, grunt, Boss, camera, checkpoint, and level-data runtime paths.
- Optional screenshots, annotated maps, playtest logs, and reference-game notes.

Do not guess the active scene or controller from filenames. Trace the actual registry, preload, scene entry, or factory references.

## Outputs

Depending on requested depth, produce:

- a measured movement/combat/camera envelope;
- a source-backed world/player/grunt/Boss context matrix;
- a cell-based current-map audit when a source level exists;
- three original generation/redesign candidates and a scored selection;
- an ACT manifest and beat sheet;
- a standalone interactive HTML scene simulation and preview-data approval hash, with rapid chapter navigation for long or campaign scopes;
- a separate generated/redesign greybox scene/data package;
- debug overlays and playtest telemetry;
- runtime screenshots, traces, and validation reports;
- an independent adversarial review and P0/P1 closure record;
- a dressing plan only after the greybox passes.

Do not store user media, copyrighted level captures, credentials, complete vendor responses, or generated project outputs inside this Skill repository.

## Domain invariants

1. Measure the active controller before deriving geometry.
2. Derive topology from the target game's world, player verbs, selected grunts, and Boss before applying classic grammar.
3. Preserve the formal level and do not begin Godot implementation until the user explicitly approves the current HTML preview revision.
4. Never change controller parameters merely to make authored geometry pass.
5. Treat classic games as abstract design coordinates, not layout or expression sources.
6. Give each cell one primary purpose, one meaningful player decision, and one target-world beat.
7. Safely show a new mechanic or enemy role before testing, combining, varying, or examining it.
8. Expose landing points, hazards, and unavoidable commitments through camera and visual language.
9. Keep enemies tied to their real movement, telegraph, counterplay, terrain, and decisions; do not scatter them as filler.
10. Foreshadow every required Boss response before the Boss exam and satisfy real arena/lifecycle needs.
11. Keep data, collision, hazards, spawns, checkpoints, camera zones, rewards, secrets, and decoration separately addressable.
12. Require real runtime evidence before setting pass fields in the manifest.
13. Use only one writing agent. Review agents remain read-only.
14. Do not call a partial slice, metadata assertion, or teleported test a playable full ACT.
15. Keep strict read-only audits free of scaffold, report, importer, cache, and project writes.
16. Label candidate scoring provisional until it is refreshed against current measured source/build evidence.
17. Treat the HTML preview as a blocking design gate: automatic mode may recommend and render, but only the user may approve.
18. Invalidate approval whenever preview data or its SHA-256 changes.
19. Map every tutorial to a real player verb or a real enemy warning-and-counterplay pair; never teach a nonexistent action.
20. For multi-chapter or long-level review, make any chapter reachable immediately through chapter jump and scrubbing; manual traversal must not be the only inspection path.
21. Give chapters distinct traversal silhouettes and scene semantics; reject repeated terrain skeletons disguised by palette, prose, props, or encounter swaps.
22. Make the HTML a structured audit worksheet: record per-candidate/per-scope checks, conclusion, notes, and exportable feedback without changing preview data or self-approving it.

## Implementation rules

- Keep `SKILL.md` concise and route detailed material through direct references.
- Use Python's standard library only for `scripts/act_map_tool.py`.
- Keep the HTML preview offline and self-contained; use no CDN, analytics, remote font, or network runtime.
- Keep long-preview controls generic and data-driven: candidate, chapter, and cell scales; auto-tour; speed; scrubber; active-chapter overview; and an optional embedded static player proxy.
- Namespace local audit records by preview-data SHA-256 and keep them browser-local; never upload them, merge them into the approval hash, or treat them as approval evidence by themselves.
- Keep the manifest schema backward-compatible within schema version 1. Legacy manifests without `task_mode` or `design_context` must remain readable; new manifests must enforce the context contract. If a breaking change is necessary, increment the schema and update tests and references together.
- Reject unsafe overwrites by default. `init --force` may replace only the known scaffold files in the exact requested output directory and must not delete other files.
- Return nonzero exit codes for malformed input and validation errors.
- Keep generated examples original, generic, and free of proprietary layouts.
- Do not hardcode machine-specific absolute paths.
- Keep Star Tide project guidance in `references/star-tide-adapter.md`; current project instructions and runtime always override that profile.

## Dependencies

- Python 3.9 or newer; standard library only.
- A target project's own Godot version and validation wrappers for runtime work.
- No network service, plugin, model, or external Python package is required by this Skill.

## Validation

From the Skill source directory, run:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/act_map_tool.py --help
python3 <skill-creator-dir>/scripts/quick_validate.py .
git diff --check
```

For a release candidate, also:

- run the scaffold/validate round trip in a temporary directory;
- inspect `agents/openai.yaml` against `SKILL.md`;
- search for TODO markers, secrets, machine-specific paths, and generated caches;
- forward-test one greenfield generation request and one redesign/greybox-package request using read-only project access;
- forward-test a multi-chapter preview in a real browser, including chapter jump, auto-tour, speed, scrubber, same-position candidate comparison, audit worksheet state/export, static-player/fallback rendering, and console cleanliness;
- synchronize the validated source to the Codex install directory without `.git`, caches, tests' temporary outputs, or work directories;
- compare hashes of `SKILL.md`, `agents/openai.yaml`, and `scripts/act_map_tool.py` between source and install.

## Acceptance

The Skill is acceptable only when:

- the structure validator passes;
- all unit and contract tests pass;
- the CLI generates a complete scaffold without overwriting unknown files;
- greenfield `generate` mode works without a source scene, while `redesign` mode requires one;
- a valid plan manifest passes;
- a measured interactive preview passes the preview gate before approval;
- the greybox gate rejects a missing, ambiguous, agent-authored, or stale user approval;
- preview validation rejects changed JSON, stale HTML, mismatched candidates, and missing manifest cells in the on-disk artifacts;
- the preview renderer embeds authored JSON into a standalone HTML file and prints the exact SHA-256;
- campaign preview validation rejects incomplete chapter coverage and substantially repeated chapter `form` values, while its rendered UI supports fast chapter review without whole-campaign compression;
- an optional local PNG, JPEG, or WebP player proxy is embedded offline and reported with its own SHA-256 without changing collider authority;
- the review worksheet supports configurable stable check IDs, per-scope conclusions/notes, local persistence, next-unreviewed navigation, same-position candidate comparison, and text feedback export;
- an untouched scaffold fails until game context, source audit when applicable, candidate selection, rationale, and beat-sheet evidence are authored;
- an authored new manifest cannot omit background, player verbs, grunt selection/rationale, Boss design/rationale, classic abstractions, or their cell links;
- an unmeasured plan cannot claim measured candidate scoring;
- blind jumps, excessive jump distance, narrow landings, excessive threats, invalid teaching order, excessive pressure, source/greybox path collision, and missing runtime evidence are detected;
- all direct references named in `SKILL.md` exist;
- the bundled HTML template exists and contains no remote dependency;
- no sample claims measurement or playability without evidence;
- the Star Tide adapter reflects the continuous side-scroll runtime and does not revive fixed-room wave design;
- source and installed critical files match.

## Git and publishing

This directory is an independent Git repository. Do not commit, push, create a remote, or publish unless the user explicitly requests it. Before any commit, run the validation sequence and a sensitive-information scan.
