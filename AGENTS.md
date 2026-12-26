# Ownership

This repository packages an agent skill for project recall and interview practice.
Keep the learning loop opt-in (an explicit prompt request or a project opt-in) and
confined to the main interactive agent. Optimize for learning efficiency: scale
teaching to novelty and demonstrated knowledge, never block development.
Use Markdown for teaching judgment and Python's standard library for local state.
Keep project data outside checkouts. Use synthetic examples in public files.

Run `python3 -m unittest discover -s tests` from the repository root.
The tests use temporary homes. Running the helper directly uses real local state.
The role flag is supplied by the calling agent. Preserve the early worker exit
and the atomic cooldown check when changing the helper.

`ownership/SKILL.md` holds the always-loaded rules. Keep detailed procedures in
`ownership/references/` and load them on demand: `teaching.md` for ground-up
and learn-while-building lessons, `derivation.md` for design problems the learner
solves from constraints, `questions.md`, `interview.md` and `visuals.md` for the rest.
Teach before testing: recall prompts follow the guided Feynman loop in SKILL.md.
Use `practice.md` for evidence, hands-on work and cumulative assessment.
The ledger schedules each (topic, ability) separately. Keep legacy general
records untyped. Test migrations and time boundaries with synthetic state. Keep the decision
map in the session, never in a second store or the target repo.

Keep visual guidance in the on-demand reference. The bundled experiment is
self-contained and controls never write to the recall ledger.
