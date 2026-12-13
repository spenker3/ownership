# Ownership

A coding agent skill for learning to defend the systems you build with AI.
Keep working while the agent asks one short question about a consequential choice.

> We selected the best result out of 200 backtests. What evidence would make you trust it on new data?

Before a major design decision, the agent can ask you to reason from constraints
while it works on independent tasks. Otherwise it can ask after verification.
Routine changes get no question. An answer earns brief feedback grounded in
the project. Ignoring a question never blocks work.

## Visual practice

Try “show me how an order moves through this project” or “let me vary the fee
before revealing net returns.” In T3 the agent can draw a diagram or render an
interactive experiment inline. Simple prompts stay in text. Visual instructions
load on demand and automatic questions share the existing cooldown. Controls
work locally in the diagram. Answer in chat for feedback and review scheduling.

## Install locally

Requires Python 3.9+, Git and a host that reads agent skills. From this checkout,
copy the skill into an unused user skill directory. For example on Linux or macOS:

```sh
mkdir -p ~/.agents/skills
test ! -e ~/.agents/skills/ownership && cp -R ownership ~/.agents/skills/
```

For Claude Code, use `~/.claude/skills` instead. To enable automatic use, put
the following in your user-level agent instructions and start a fresh session:

> In every project, the main interactive agent should load the installed
> ownership skill and run its init at startup unless the project opts out.
> Follow it through design, implementation and feedback. Delegated agents,
> swarm workers and background tasks must skip the skill and its storage entirely.

## Use

Ask naturally or use the host's skill invocation, e.g. `$ownership review`.

| Request | Effect |
| --- | --- |
| init --focus "quant development" | Set a project focus. Defaults to inferred context. |
| hint / skip | Get a clue or pass on this question. |
| status | See concepts and review dates. |
| review | Practice up to three concepts. |
| interview | Defend project claims through adaptive follow-ups. |
| pause / resume | Disable or re-enable this project across sessions. |

The agent chooses when a question is worthwhile. The local helper reserves
automatic prompts at least 15 minutes apart per project. Strong answers advance
through 1, 3, 7 and 21 days. Reviews happen when you work or ask, with no timer service.

## Privacy and scope

The helper uses SQLite under `~/.local/state/ownership/`, keyed by a hash of the
Git common directory's parent for standard repos, or the current project directory
outside Git. Linked worktrees share progress. Moving or recloning a project can
start fresh, including opt-outs. Reusing a path can reuse old state.

Local records include focus, labels, short evidence notes, outcomes and dates.
They are unencrypted. The helper makes no network calls. Your coding agent still
processes the context under its normal provider settings. Keep sensitive details
out of notes. Deleting the state directory resets all progress and opt-outs.

Startup and role selection rely on the agent following instructions. The helper
does not detect the host's thread hierarchy. It exits without storage for worker
invocations. No Git hooks, background services or changes to target repositories.
