# Ownership

This repository packages an agent skill for subject tutoring, project learning and interview practice.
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
Keep review tied to current work. Only schedule by topic and ability after explicit opt-in. Keep legacy general
records untyped. Test migrations and time boundaries with synthetic state. Keep the decision
map in the session, never in a second store or the target repo.

Keep the teaching loop usable by speech or text without host-specific tools.
Use `subject.md` for standalone tutoring. Keep subject keys independent of Git
and working directories. Check all entry paths after teaching changes. “Use Ownership” alone should
start a guided lesson. With a build request, it should keep development moving.
Keep visual selection in SKILL.md and rendering details in the on-demand reference.
Explanatory diagrams never consume a question slot. The bundled experiment is
self-contained and controls never write to the recall ledger.
