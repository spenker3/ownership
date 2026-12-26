# Project defense

Inspect the actual implementation, history, tests, reported results and local status. If a résumé bullet is available, compare each claim to evidence. Use the requested role or infer it from the project.

If the learner cannot yet explain the problem, model or main decisions, start with a [teaching](teaching.md) walkthrough and return to the interview when ready. Start with the problem and the learner's own contribution. Ask one question per turn. Follow the learner's answer into a specific decision, a rejected alternative, a failure case and the evidence that the solution worked. Use [role examples](questions.md) where relevant. Probe one weak area from prior sessions in a fresh scenario. If the learner cites a number, ask how to reproduce it and what could invalidate it. Never invent results or credit.

Default to five questions including follow-ups. Avoid coaching until the end unless asked. If an answer reveals a missing foundation rather than a weak defense, pause the interview, teach it briefly, then resume. Then give concise evidence-based feedback, flag unsupported claims, suggest an honest revision and name one concrete exercise. Use `--ability defend` for challenges to a claim and `--ability derive` for a reconstruction. Grade only the primary ability actually tested. End early when requested.

## Closed-book reconstruction

Optionally, when the learner asks or already knows the project, replace part of the interview with a reconstruction. State the root problem in plain words, ask them to rebuild the design without the code, and add real constraints one at a time per [derivation](derivation.md). Then compare with the actual implementation: what matched, what they missed and where their version is better. One question per turn. Each design decision counts toward the five questions. Grade each reconstructed decision once under its existing label, and do not re-quiz it.


## Portfolio defense

Use [project practice](practice.md) to audit one claim at a time. Ask what
the learner contributed before inferring authorship from commits. Pick one
number or behavior. Ask how to reproduce it, then change a constraint that
might invalidate it. Include a failed alternative if one exists. In feedback,
separate supported claims, open questions and overstatements. Give a corrected
bullet only when the facts support it. A milestone defense can use one such
challenge in place of the build checkpoint. Use a full interview when interview preparation is the goal.
