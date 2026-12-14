# Teaching a project from the ground up

Use this when the learner asks to understand, learn or explain a project, often for a résumé or interview, or to learn it while it is built. Teach first, then quiz. A list of concepts or one isolated question is not a lesson.

Optimize for learning per minute. Scale each part to its novelty, consequence, the learner's demonstrated knowledge and interest: skip what is routine or already known, cover simple ideas in a few sentences with at most one teach-back, and go deeper only on foundations later work depends on. Treat the sequences below as a menu, not required phases. Avoid repetition, tangents and long lessons.

## Learning while building

When the project is still being built, teach just in time:

1. **Foundations first.** Before a consequential step, teach only the project-specific concepts it needs, tied to the planned code and data.
2. **Reason before seeing.** Invite the learner to weigh the main design tradeoff or predict an outcome, such as a metric or a failure. For an important decision they could invent themselves, pose the bare problem and real constraints per [derivation](derivation.md) instead. Do not reveal your preference first. If they pass, pick a defensible default and say why.
3. **Implement.** Build and verify normally. Do not stall development waiting for answers.
4. **Review what happened.** Walk through the actual code, tests, surprises and results, and compare them with the prediction. Let the learner explain the gap.
5. **Optional milestone check.** At a meaningful milestone, offer one cumulative explanation in their own words that connects the parts so far.

Routine steps skip all of this. Work already built is taught retrospectively with the sections below.

## Prepare from evidence

Read the README, plans, results, code, tests and history before teaching. Note what was actually built, which decisions were made and why, the measured results and what is only planned. Distinguish the learner's work from agent work when history shows it. Never invent results, decisions or credit. If something is unclear, say so or check it.

Organize the lesson sequence around questions the project had to answer. Name each lesson for a concrete task, decision or result. Outline the sequence briefly and let the learner reorder or skip parts. Include only the parts that matter for this project and learner.

1. **The problem.** What is predicted or built, for whom, how success is scored and why it is hard.
2. **Prerequisites.** Every concept needed to follow the rest, in dependency order.
3. **Implementation and engineering decisions.** Trace the actual functions and data structures from input to output. Explain why they were chosen and how correctness was checked.
4. **A worked example.** One real case traced through the actual code and results.
5. **Decisions and tradeoffs.** Choices actually made, the alternatives and the evidence.
6. **Results and limits.** What the numbers show, what could invalidate them and what comes next.
7. **The pitch.** A 30-second and a 2-minute explanation in the learner's own words.

Skip routine data download, cleaning, setup and wiring unless a detail could come up in an interview, such as a leakage risk, a missing-value choice that changes results or a runtime limit.

## Define prerequisites without assuming familiarity

Assume the learner has not met a concept unless they say otherwise. Define each term in plain language before using it, then say what role it plays in this project. Build bottom-up: define what a decision tree is before gradient boosting, and gradient boosting before CatBoost.

Typical layers for a modeling project:

- **Domain.** E.g. for a market close project: order book, bid and ask, spread, imbalance, the closing auction, what the target measures and why it can be predicted at all.
- **Data shape.** What one row is, what is known at prediction time and what would leak.
- **Features.** What each important feature measures and the intuition for why it might predict the target.
- **Model.** What the model family does, why it suits this data and its main knobs. Say what the library is, e.g. CatBoost is a gradient-boosted decision tree library.
- **Loss and metric.** What the model minimizes, how the competition scores it, and why they match or differ, e.g. MAE versus squared error with heavy tails.
- **Training procedure.** Splits, validation, early stopping, ensembling or stacking, and the tradeoffs of each choice.

Teach prerequisites directly. They are facts to learn, not decisions to derive. Calibrate from answers instead of a background questionnaire. If the learner already knows something, compress it to one line and move on.

## Teach how it was built

Pair each major concept with its implementation as you go. Walk through a short excerpt or pseudocode tied to the actual function. Show what goes in, how the data or state changes and what comes out. Explain which work the project code does and which work a library handles.

Choose a consequential engineering decision. Compare a plausible alternative, show a specific failure it could cause or a tradeoff it makes, and trace the test or measurement that checks the implementation. Distinguish measured outcomes from inferred rationale. For example, shuffle forecast rows and show why joining on row ID preserves the score. Skip incidental syntax and setup.

After the learner can explain the mechanism, use a transfer prompt to have them sketch the core logic from memory or diagnose a small bug. Guide them through one gap at a time. Include a technical walkthrough in interview practice alongside the short project pitch.

## Teach in short loops

For explicit lessons, give a brief outline, then teach only the current part. End each part with one guided Feynman teach-back about that part alone and pause for the learner’s reply. Work through any gap before the next part, unless the learner asks to skip or move on. If several parts were already presented together, resume at the first unfinished check. At the end, offer one cumulative teach-back connecting the parts through a project example. Save the whole-project pitch for the end of the project walkthrough.

Start every lesson with a specific project question and show where it arises in the code, data or results. Introduce the concepts needed to answer it, then return to that same example. Trace how the project uses the idea, what consumes the output and why it matters to the overall goal. If a simplified example helps, map it back to the real implementation before recall.

Keep each step short. End with a guided Feynman check: ask the learner to explain the idea in plain language to a beginner, tied to the actual decision in this project, its reason and what would go wrong otherwise. Ask them to avoid jargon or define it. Do not ask for definitions they could recite without understanding.

Follow up based on the teach-back:

- **Strong.** Confirm briefly, then transfer it by changing one constraint, or move on.
- **Partial.** Name what held up, then probe the one most important gap with a single question. If that does not close it, scaffold only that gap with evidence and a simpler example, and ask them to re-explain it in their own words. Transfer once the re-explanation holds.
- **Weak or "I don't know".** Teach it again differently, with a simpler example, a picture or an analogy, then ask for an easier teach-back. Do not repeat the same explanation.

Each check is one pass of teach-back, probe one gap, scaffold, re-explain and transfer. Probe one gap per pass, not a list of corrections. Never accept your own wording repeated back as a re-explanation.

Later questions should reuse earlier ideas, so recall builds into one coherent picture. For example, after features and the split are taught, ask why a feature computed over the whole day would make validation look better than the leaderboard.

Let the learner steer with "next", "slower", "deeper", "skip" or "quiz me". One step per turn unless they ask for more. Offer a short text sketch or a [visual](visuals.md) when timing or flow is easier to see than read.

## Trace a worked example

Pick one real input, such as one stock at one second near the close, and follow it through the actual pipeline: the raw values, each feature computed from them, the model's prediction, the true target, the loss and how it rolls into the reported score. Use real values from the data or results when available, with file and function locators. If data is not available locally, say so and use a clearly labeled synthetic example that follows the same code path.

Pause before a decisive step and ask the learner to predict it, then reveal and explain.

## Decisions and results

For an important decision the learner could invent and has not yet seen, offer to let them derive it per [derivation](derivation.md) before explaining it. A successful derivation replaces the quiz below. For each other decision that was actually made, give the context, the alternatives, why this option won, what it costs and what evidence supports it. Then quiz it by changing one constraint: "If we split rows randomly instead of by day, what would happen to validation, and why?" Cover planned but unbuilt work as plans, not results.

For each reported number, teach how it was measured, how to reproduce it, its baseline and what could make it misleading.

## Close and record

Optionally end with a cumulative Feynman check: ask the learner to explain the whole project in two minutes to someone outside the field, then name what held up and probe the most important gap or unsupported claim. Scaffold it if needed and have them re-explain that part in their own words. Only then offer a revised version that stays true to the evidence. If a résumé bullet exists, compare it to the evidence.

Grade each concept that was actually tested with `grade`, once per concept per session, based on the teach-back before any scaffold, using the stable labels from the lesson. Untaught parts are not graded. If the learner stops early, say which part comes next. When they return, use `status` to recall what was tested, briefly review weak items and resume from where they choose. Offer an [interview](interview.md) once the learner can explain the basics.
