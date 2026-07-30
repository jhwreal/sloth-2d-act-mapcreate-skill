# Candidate and adversarial review rubric

## Candidate scoring

Score each criterion from 0 to its listed maximum:

| Criterion | Weight | Full-score evidence |
| --- | ---: | --- |
| Readability and fairness | 20 | Necessary information appears before commitment; failure cause is legible; main route has measured margin |
| Teaching structure | 15 | New mechanics and grunt roles progress through show, test, combine, vary, and exam without overload |
| Player decisions | 15 | Cells contain understandable tradeoffs that alter route, timing, safety, or reward |
| Rhythm | 10 | Pressure, recovery, checkpoints, and climax form a deliberate sequence |
| Space and visual layering | 10 | Height, route topology, landmarks, and camera create readable spatial texture |
| World and narrative fit | 10 | Location progression, landmarks, surfaces, and story beats express the target game's ACT purpose |
| Grunt and Boss integration | 10 | Real grunt behaviors shape terrain; required Boss responses are foreshadowed; arena/lifecycle needs are satisfied |
| Target-player fit | 10 | Input burden, retry cost, threat concurrency, and optional mastery fit the intended audience |

Do not award points for:

- more cells, enemies, hazards, or decoration by themselves;
- copied reference-game resemblance;
- a classic layout with only target-game names or scenery substituted;
- invented enemy or Boss behavior unsupported by source authority;
- unmeasured claims;
- a metadata field that is not demonstrated at runtime;
- planned features that are not present in the candidate.

Keep a scoring table with evidence and risk for every row. A score without evidence is provisional.

If movement, combat, damage, or camera evidence is missing or tied to stale source hashes:

- mark the full scorecard `provisional`;
- award zero for each measurement-dependent claim that lacks evidence;
- use the result only to select a structural direction;
- do not freeze geometry or claim fairness;
- refresh the scorecard after current-runtime measurement.

Treat missing or stale evidence as a gate blocker, not as a map severity. Assign P0–P3 only to demonstrated map or runtime defects.

## Critical viability gates

A candidate is not viable regardless of score when it:

- requires changing the controller against scope;
- copies a recognizable protected layout or expression;
- contains an unavoidable main-route blind jump or damage state;
- cannot be represented by the project's runtime model without an unjustified rewrite;
- breaks host, checkpoint, save, or lifecycle boundaries;
- depends on missing assets or systems outside the user's authorized scope;
- treats the target world as cosmetic skin rather than a source of route and landmarks;
- ignores the selected grunt roster's real movement, telegraph, counterplay, or terrain needs;
- requires a player verb absent from the active controller;
- contradicts Boss arena/lifecycle requirements or first teaches a mandatory response in the lethal fight;
- uses a partial slice to claim a full ACT.

Repair the highest-scoring viable candidate. Do not select a higher numerical score that fails a critical gate.

## Severity

### P0 — invalid or unsafe

- scene cannot load;
- main route is unreachable;
- unavoidable damage or death;
- soft lock or unrecoverable checkpoint;
- corrupted host/save/lifecycle behavior;
- current formal scene overwritten without authorization;
- copied protected layout or unlicensed content.

### P1 — major experience failure

- primary mechanic not taught before combination;
- mandatory blind jump;
- camera hides a required threat or landing;
- repeated fixed-room wave design in a scrolling ACT;
- enemy placement blocks a precision landing without a fair answer;
- retry cost repeats a large mastered section;
- target player cannot reasonably parse concurrent demands;
- Boss exam relies on a rule not taught in the ACT.
- world, grunt, or Boss design is replaced by a recognizably reskinned classic structure.

### P2 — meaningful quality issue

- weak or fake decision;
- flat pressure rhythm;
- redundant cell;
- confusing exit cue;
- optional route has no tradeoff;
- minor geometry margin or camera comfort problem;
- telemetry indicates an intent/behavior mismatch.

### P3 — polish

- naming, annotation, debug-label, or presentation cleanup;
- nonblocking dressing inconsistency;
- minor optimization or maintainability improvement.

## Independent review protocol

### Pass A — first-time child player

Ask:

- Where would I move without reading a design document?
- Can I see the landing and danger before jumping?
- Is more than one new idea introduced?
- Can I tell why I took damage?
- Is retry fast enough to try again?
- Does an optional route look optional?
- Does camera or decoration resemble a threat or platform?

### Pass B — ACT designer

Ask:

- What is the cell's single purpose and decision?
- What is shown, tested, combined, varied, and examined?
- How does the world purpose determine route, landmarks, and payoff?
- Do terrain and enemies create a relationship?
- Does each selected grunt retain its real warning and counterplay?
- Does pressure change deliberately?
- Are recovery and checkpoints placed after learning, not before surprise?
- Does the climax use mastered verbs?
- Are Boss responses foreshadowed and arena/lifecycle requirements honored?
- Is the result original rather than recognizably imitative?

### Pass C — Godot technical QA

Ask:

- Are collision, one-way, hazard, spawn, and camera layers correct?
- Can the player soft-lock, fall outside recovery, or spawn inside danger?
- Can enemies activate or attack off-screen?
- Do cleared placements and checkpoints serialize safely?
- Are pause, resume, abort, retry, and scene unload stable?
- Does the test exercise public input and actual camera/world movement?
- Do screenshots and telemetry come from the tested build?
- Does content remain within performance and projectile/entity budgets?

## Closure

Merge duplicate findings but retain their independent evidence. Only the lead agent edits.

For each P0/P1 record:

```text
finding ID
cell or coordinate
evidence
root cause
repair
targeted regression
full validation command
closure artifact
```

Re-run the relevant review after repair. Marking an issue “accepted” does not close P0/P1; either fix it or explicitly stop as blocked by scope or user authority.
