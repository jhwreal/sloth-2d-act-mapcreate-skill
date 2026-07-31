# Game context, grunt roster, and Boss synthesis

Use this reference before generating cells. The level must be an original consequence of the target game's world, player verbs, ordinary enemies, and Boss—not a classic-game layout wearing different art.

## Contents

1. Authority map
2. Context synthesis
3. Player verbs
4. Grunt-role matrix
5. Boss-to-level backpropagation
6. Classic inspiration translation
7. Automatic candidate constraints
8. Unknowns and exceptions

## 1. Authority map

Trace active runtime and current design authority for:

```text
world / narrative
  -> ACT purpose and location progression
player controller / combat
  -> reliable verbs and geometry envelope
grunt scenes / scripts / data
  -> roles, warnings, counterplay, and supporting terrain
Boss scenes / scripts / design
  -> phases, arena requirements, and foreshadowing
classic research
  -> abstract teaching, rhythm, topology, and risk principles
```

Record source paths or `user_brief:<topic>` provenance for every branch. Treat old documents and unused scenes as hypotheses until runtime references confirm them.

## 2. Context synthesis

Summarize the background into level-authoring decisions:

- Why the player enters this ACT.
- What changes from entrance to climax.
- Which locations form a plausible continuous route.
- Which two to four landmarks communicate progress.
- Which story events can occur through traversal, encounter, recovery, and payoff.
- Which surfaces and hazards belong to this world.
- Which visual ideas must remain decoration rather than playable geometry.

Use narrative to motivate topology. A collapsing observatory might justify tilted paths and exposed vertical shafts; it does not justify unreadable collision or arbitrary falling debris.

For every cell, write one `environment_story_beat`. It may be quiet, but it must explain why this gameplay space belongs to the target game. Use `landmark` only when the cell reveals, approaches, transforms, or pays off a meaningful landmark.

## 3. Player verbs

List only verbs present in the active build or explicitly authorized for implementation:

- traversal: run, variable jump, wall jump, dash, climb, grapple;
- combat: ground attack, air attack, guard, parry, ranged option, combo displacement;
- interaction: switches, carrying, breaking, riding, hiding;
- recovery: checkpoint, heal, fall anchor, assist behavior.

Separate:

- `known`: already learned before this ACT;
- `introduced`: safely taught in this ACT;
- `examined`: required by the climax or Boss;
- `optional`: used only for reward or mastery routes.

Do not invent a player verb to rescue a candidate. If the desired level needs an absent verb, stop before implementation and report the dependency.

Before showing the HTML preview, map every tutorial instruction to one of these verified verbs. If the beat instead teaches an enemy or Boss behavior, name it as an enemy warning-and-counterplay lesson. Never describe `guard-counter`, `parry`, `dash`, or another enemy action as something the player performs merely because the animation or code uses that name.

## 4. Grunt-role matrix

Treat the selected `grunt_roster` as a design kit. Read real behavior before assigning a role.

For each grunt record:

| Field | Question |
| --- | --- |
| role | What attention, space, timing, or priority does it create? |
| locomotion | Which surfaces and directions can it actually use? |
| attack pattern | What is the actionable cycle, range, and recovery? |
| telegraph | What does the player see or hear before commitment? |
| counterplay | Bypass, reposition, interrupt, wait, punish, or resource trade? |
| terrain synergy | Which approach, cover, height, width, or escape space makes the role legible? |
| introduction | Where is the role first seen with low collateral pressure? |
| combination | Which learned verb or second role creates a new decision? |
| exam | Where is mastery checked without adding an untaught rule? |

Useful role categories include:

- space holder;
- approach tax or ranged denial;
- vertical interceptor;
- chaser or forward-pressure source;
- guard-break or timing check;
- support or priority target;
- area denial;
- recovery-window punish.

Categories describe function, not copied enemy archetypes. Use the target game's actual enemy behavior and expression.

An enemy placement is valid only when:

1. its supporting surface fits its movement and attack;
2. its warning appears before the last reversible player frame;
3. a clear counterplay exists;
4. knockback does not convert a fair hit into an untelegraphed pit death;
5. it creates a decision beyond “kill the thing blocking the only landing.”

Do not force every project enemy into one ACT. Select the smallest roster that supports the mastery arc. If no existing grunt can serve a needed function, revise the candidate first; propose new enemy work only when the user authorized that scope.

## 5. Boss-to-level backpropagation

Read the Boss before laying out the route. Extract:

- phase sequence and transition conditions;
- attack and movement mechanics;
- warnings and safe responses;
- arena width, height, layers, walls, anchors, and camera needs;
- spawn, lock, checkpoint, defeat, and release lifecycle;
- which player verbs the fight examines;
- which rules must be foreshadowed earlier in the ACT.

Backpropagate from the fight:

```text
Boss exam
  <- pre-Boss recovery and readable arena reveal
  <- variation using the same response under lower stakes
  <- combination with one learned grunt or terrain rule
  <- isolated test
  <- safe show
```

Foreshadow the response principle, not the Boss's distinctive animation or full attack. For example, a wide Boss sweep may be prepared by an original environmental warning that teaches “leave the lit lane,” while the Boss keeps its own authored expression.

Use the HTML preview to test this distinction before Godot work. A separate full-Boss duplicate, mandatory observation gate, or text-only explanation is not automatically valid foreshadowing. The preview must show what the player actually sees, decides, and does with existing verbs.

Mark one cell `boss_encounter: true` when the ACT includes the Boss. Every item in `foreshadowing_requirements` must appear in at least one earlier cell's `boss_foreshadowing`. Do not introduce a mandatory Boss rule for the first time during a lethal phase.

If the ACT deliberately has no Boss, record why and define the alternative climax.

## 6. Classic inspiration translation

For each reference, record:

- source or supplied research note;
- abstract principles extracted;
- the target-game system that will realize each principle;
- elements explicitly forbidden from copying.

Valid translations:

- teaching order;
- pressure/recovery cadence;
- route-topology category;
- camera communication;
- risk/reward structure;
- relationship between an enemy function and terrain;
- checkpoint and retry philosophy.

Invalid translations:

- traced rooms or world maps;
- recognizable obstacle chains or spawn sequences;
- copied enemy lineups, art, palette, story, music, names, or UI;
- changing only theme labels on a classic layout.

Generate topology from the target context first. Use classics to critique and organize that topology, not to supply its outline.

## 7. Automatic candidate constraints

Generate three structurally different candidates from the same context:

1. clarity-led;
2. spatial/exploration-led;
3. balanced.

Every candidate must show:

- the same ACT narrative purpose and destination;
- a deliberate subset of the selected grunt roster;
- a complete Boss-foreshadowing chain when a Boss is required;
- a player-verb mastery arc;
- original landmarks and route topology;
- pressure, recovery, checkpoint, and retry rhythm;
- production risks and evidence gaps.

Score world fit and roster/Boss integration alongside fairness, teaching, decisions, rhythm, space, and target-player fit. Reject a candidate regardless of score when it ignores active enemy behavior, needs an absent player verb, contradicts Boss arena/lifecycle requirements, or copies protected expression.

## 8. Unknowns and exceptions

Do not silently invent missing lore, attack timing, enemy behavior, or Boss phases.

- For a plan-only request, mark unknowns and keep geometry provisional.
- For automatic implementation, resolve unknowns from active sources and runtime tests.
- Use an explicit rationale for a grunt-free or Boss-free ACT.
- Keep contradictory sources in the context report and state which authority won.
- Treat a user prompt as a source by labeling it `user_brief:<topic>` rather than pretending a repository file exists.
