# Ownership

Ownership teaches standalone subjects and helps you understand projects you build with AI.

## Learn any subject

Try **“Use Ownership to teach me probability from scratch.”** You can start
without a repository, textbook or background knowledge. The tutor chooses
a first example and adapts to your answers. If you already have experience,
it can use a few short problems to find the best starting point.

- “Use Ownership to practice conversational Spanish for a train trip.”
- “Use Ownership to quiz me on the causes of the French Revolution.”
- “Use Ownership to help me master linear algebra for machine learning.”

A course can end with a mixed assessment and a new problem that combines
skills. You can also stop after one lesson. Review scheduling stays off unless
you ask for it. Use the same subject name to resume from another folder on
the same machine. Different names and translations can start separate records.

## Learn while building

In a project, say **“Use Ownership.”** The agent starts from the project goal
and your previous work. It teaches one step, listens to your answer and picks
what comes next. You can reply in your own words throughout.

With a build request, try “Use Ownership while we add retries.” The agent
teaches alongside development. A project opt-in works the same way during
ordinary tasks. A saved pause stays in effect until you ask to resume.

> We selected the best result out of 200 backtests. What evidence would make you trust it on new data?

After verifying a change the agent explains what was built and may ask one short
question about its biggest risk. If you miss it, the agent explains the gap, asks
for your own explanation, then tries a new case. Reported bugs and “I’m lost”
come first. Routine changes get no question. Ignoring a question never blocks work.

Questions the agent holds back are saved. A later session starts with your open
gaps and unanswered questions when the work touches them.

## Learn a project

Try “teach me this project so I can explain it in an interview.” The agent reads
the code, plans and results, then walks through the problem, prerequisites, the
pipeline, one real example traced through the code, the decisions actually made
and what the results show. Each short step ends with a check, and later checks
build on earlier ones. Routine data gathering and cleaning are skipped unless
they matter in an interview. It ends with your own two-minute explanation.

Try “teach me as we build this.” The agent builds in small slices and
its first reply maps the moving parts. Before one important decision per milestone
it stops and asks how you would handle it. Answer, or say “skip” and it uses a
sensible default. It then reviews the actual code, tests and results with you.
Simple ideas take a few sentences. Routine work and
things you already know are skipped. Finished work is taught retrospectively.

## Derive a design

Try “let me design it” before an important step, or during a walkthrough. The
agent teaches any prerequisites you can't reason out, states the bare problem
and asks how you would solve it. Real project constraints then arrive one at a
time. A better idea than the project's counts as a win. If you're stuck, you get
one scaffold and then a direct explanation. It ends at the actual code, tests and
results. A successful derivation counts as that decision's recall, so it isn't
quizzed again in the same lesson. An interview can also run as a closed-book rebuild of the project.

## Practice what you want to own

For a research project, try “let me predict the result and interpret the numbers
first.” The agent checks the baseline, the measurement and what could invalidate
the conclusion. It gives you credit for sound reasoning even if the result
surprises you.

Try “let me implement the matching step.” You get the contract and an edge
case. The agent checks your attempt against the project and helps you fix one
gap at a time. It can keep working on unrelated parts.

Progress is separate for each topic and ability. For example, you might
explain why a retry can duplicate a payment, design a way to prevent it with
help, and have no evidence yet that you can implement it.

| Ability | What you demonstrate |
| --- | --- |
| Explain | Describe why a decision works |
| Derive | Design it from constraints |
| Apply | Perform a task using what you learned |
| Implement | Write logic that passes relevant checks |
| Transfer | Apply the idea in an unfamiliar situation |
| Defend | Support a claim against a challenge |

The agent judges your reasoning before hints. The helper records independent
work, assisted work or a gap to revisit. Explaining a miss correctly counts as
assisted. Solving a new case alone closes the gap. A later miss reopens it.
Pending questions and skips give no new evidence.

## Speak or type

Use your preferred language. You can think aloud, change your mind mid-sentence
or dictate an answer without punctuation. The agent checks ambiguous details
before grading. It can explain a diagram aloud and ask a single short question.
An algorithm described aloud can show design ability. Implementation credit
requires checked work.

## Review when it helps

By default, earlier ideas return when the project needs them. A retry bug might
bring back a prior decision about duplicate payments. Nothing becomes due
because time passed. Asking for a review once keeps this default.

To opt in, say “space out my reviews” or “review after 2, 5 and 14 days.”
The first uses 1, 3, 7 and 21 days. Custom intervals replace that sequence.
The last interval repeats. Say “turn off scheduled reviews” to stop.
Changing the schedule restarts timing for existing topics and keeps their
grades. Upgrading clears old automatic dates. No background reminders run.

## Visual practice

The agent can draw a timeline to show overlapping events, trace a request
through components or plot how a parameter changes an outcome. It chooses a
drawing when the relationship is easier to see that way. Simple explanations
stay in words. You can ask for a drawing or text only at any point.

Drawings do not trigger extra quizzes. Interactive examples use local controls
where supported. Only work you share with the agent counts toward progress.

## Install locally

Use a host that can read the skill instructions. Local progress needs Python 3.9+.
Only project tracking needs Git. Without the helper, guided lessons can
use the current conversation. Voice support depends on the host.

From this checkout,
copy the skill into an unused user skill directory. For example on Linux or macOS:

```sh
mkdir -p ~/.agents/skills
test ! -e ~/.agents/skills/ownership && cp -R ownership ~/.agents/skills/
```

For Claude Code, use `~/.claude/skills` instead. The skill is off by default.
Enable it for one session by asking in your prompt, or for a project by adding
to its AGENTS.md or CLAUDE.md:

> Use the `ownership` skill for this project.

To make that rule hold, put the following in your user-level agent instructions:

> The ownership skill is off by default. Only the main interactive agent loads
> it, and only when the prompt or the project's AGENTS.md or CLAUDE.md opts in.
> Delegated agents, swarm workers and background tasks skip it and its storage.

## Optional shortcuts

Use these to steer the lesson whenever you want to change direction.

| Request | Effect |
| --- | --- |
| init --focus "quant development" | Set a project focus. Defaults to inferred context. |
| hint / skip | Get a clue or pass on this question. |
| teach | Learn the project step by step, then explain it back. |
| derive | Design one of the project's decisions from the bare problem. |
| status / progress | See demonstrated abilities and gaps. |
| let me implement it | Practice one piece with feedback from tests. |
| assess me | Check the agreed skills and solve a combined problem. |
| review | Practice up to three concepts. |
| interview | Defend project claims through adaptive follow-ups. |
| pause / resume | Disable or re-enable this project across sessions. |

The agent chooses when a question is worthwhile. The local helper reserves
automatic questions at least 15 minutes apart per project. Follow-ups, bugs you
report and lessons you ask for are not limited. This limit only
controls interruptions. It never schedules practice.

## Privacy and scope

The helper uses SQLite under `~/.local/state/ownership/`. Standalone lessons
use a hash of the subject name, ignoring case and extra whitespace. Each
subject has separate progress, pause settings and optional reviews.
Project progress uses a hash of the Git common directory's parent for standard repos, or the current project directory
outside Git. Linked worktrees share progress. Moving or recloning a project can
start fresh, including opt-outs. Reusing a path can reuse old state.

Local records include focus, labels, abilities, short evidence notes, outcomes and dates.
They are unencrypted. The helper makes no network calls. Your coding agent still
processes the context under its normal provider settings. Keep sensitive details
out of notes. Deleting the state directory resets all progress and opt-outs.

Startup and role selection rely on the agent following instructions. The helper
does not detect the host's thread hierarchy. It exits without storage for worker
invocations. No Git hooks, background services or changes to target repositories.
