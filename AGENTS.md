# Ownership

This repository packages an agent skill for subject tutoring, project learning and interview practice.
Keep the learning loop opt-in (an explicit prompt request or a project opt-in) and
confined to the main interactive agent. Optimize for learning efficiency: scale
teaching to novelty and demonstrated knowledge. Never block development, except
for one design question per milestone when the user asks to learn while building.
Use Markdown for teaching judgment and Python's standard library for local state.
Keep project data outside checkouts. Use synthetic examples in public files.

Run `python3 -m unittest discover -s tests` from the repository root.
The tests use temporary homes. Running the helper directly uses real local state.
The role flag is supplied by the calling agent. Preserve the early worker exit
and the atomic cooldown check when changing the helper.

Keep the shared teaching loop and helper contract in `ownership/SKILL.md`.
Put only activity-specific decisions in `ownership/references/`. Keep guides
independent so a walkthrough need not load every exercise. Check the context
cost of both the entry file and a typical lesson when expanding guidance.

Test subject, walkthrough and build paths. “Use Ownership” should start a
lesson without a menu. Keep speech and text usable across hosts. Draw when
helpful. The bundled experiment is self-contained and never writes progress.

Separate subject keys from Git and working directories. Keep decision maps
in session, outside the ledger. Preserve legacy general records. Review follows
the work unless scheduling is requested. Test migrations and time boundaries
with synthetic state.
