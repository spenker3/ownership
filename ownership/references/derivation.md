# Deriving a design

Use this when the learner could plausibly invent an important decision from the problem and what they already know: how data moves, how state is kept, how a failure or leak is prevented, why a part is separate. Facts that reasoning cannot discover, such as domain mechanics, a library's API, a metric's definition or a model family, are taught directly per [teaching](teaching.md). Skip routine work and decisions the learner has already shown they understand. Offer derivation, never force it. A learner who wants the answer gets it.

## Decision map

Before the first problem, read the code, tests, results and history. Pick only the decisions worth deriving: a few for a whole project, usually one for a build step. For each, note privately:

- **Problem:** what has to work, without solution terms.
- **Given:** what exists at that point, and prerequisites to teach first.
- **Constraints:** one or two real ones from the project, in order, each with the naive design it breaks.
- **Decision:** the general technique name and where the code does it.
- **Evidence:** file, test, result or commit.
- **After:** the earlier decisions it builds on.

Order problems so each comes after the decisions it builds on. Do not show the map, list problems ahead or say how many there are. Keep the map in the session. Do not write it to the repo or anywhere else. Progress persists only through ledger labels (see below), and the map is rebuilt from evidence when needed.

## Run one problem

One question per turn. Keep messages short.

1. **Prerequisites.** Teach anything missing directly in a few sentences tied to the project.
2. **Bare problem.** State the problem and what is given in two to four sentences, as if the code did not exist. Ask how they would solve it.
3. **Constraints, one at a time.** "With <constraint>, your design causes <specific failure>. How would you change it?" Use at most two. Skip any their design already handles.
4. **Judge fairly.** If their design is as good or better, say so and why. If a project constraint explains the original, introduce it next. If none does, say theirs is better and note it. If the project's choice is weaker, say that too.
5. **Confirm.** When they reach the real design, say so right away, name the technique in general terms and note any difference that matters in one line.
6. **Stuck.** After "I don't know" or a second answer that fails the constraints so far, scaffold once: describe what the missing piece must do, or give two or three options with one-line tradeoffs and ask which fits. If that does not work, or they ask, explain the decision directly and briefly.
7. **Connect back.** Show where the decision lives in the actual code, which test or check protects it and which result it affected. Separate measured outcomes from inferred rationale.

A small decision can be a bare problem with no constraints. Stop when the learner moves on.

## Recall and memory

A derivation is the checkpoint for that decision. Never follow it with a teach-back or quiz on the same idea. If they needed help, one restatement of the repaired part in their own words closes it. Skip it if they already showed it.

Grade once with the existing ledger, `grade "<label>" <result> "<note>" --ability derive`. Constraints are part of the problem, not hints.

- **strong:** reached the design or a defensible better one independently. Note starts `derived:`.
- **partial:** needed the scaffold. Note starts `assisted:` and says where they got stuck.
- **weak:** needed the decision explained. Note starts `explained:`.
- **skipped:** explicit pass.

Add `after: <label>` for a dependency and `better: ...` for an improvement they proposed. Keep the note to one line with a code or test locator. No raw responses. Reuse the decision's stable label so teaching, review and interviews build on it. On return, `status` shows which decisions are settled. Reopen a settled design when a new constraint matters or review is requested. Change one condition and let the learner adapt it.

## While building

For an important discoverable decision before implementation, the bare problem can be the milestone's pre-implementation question. Run `ask` with `--ability derive` first, pose it without your preference, keep working and proceed with a defensible default if unanswered. Constraints follow in later turns of the same checkpoint. If the code lands first, finish as a retrospective derivation and connect back to the result. Explicit requests bypass automatic timing.
