# Drawing to teach

Identify what the learner should see. Draw when position, sequence, shape or
change makes a relationship easier to grasp. A short sentence often works
better for a definition, a single result or a straightforward decision.
Respect requests for a drawing or for text only. When speaking, describe the key relationship without requiring the learner to see or touch a control. No quotas. Reuse an existing
figure when it already shows the point.

## Choose the simplest useful representation

| What needs to be visible | Useful form |
| --- | --- |
| Event order, overlap, leakage or a race | Aligned timeline with the decision point marked |
| Ownership, dependencies or a request path | Boxes and labeled arrows tracing one real example |
| A bug or state transition | Before and after states with the first divergence marked |
| Exact values or a few alternatives | Small table with units and a shared baseline |
| A trend, distribution or geometric argument | Labeled plot or sketch with meaningful scales |
| How one input changes an outcome | Two worked cases, or an interactive control if exploration adds insight |

For example, a synthetic prediction uses only data available at the cutoff.
A timeline makes the overlap visible.

```text
seconds       0        10       20       30
              |--------|--------|--------|
observation   [========]
forecast               [=================]
                       ^ decision
```

The observation ends at 10 seconds. The forecast covers the next 20 seconds.
For a simple question about the length of that forecast, just say “20 seconds.”

## Fit the visual to the lesson

- **Explain.** Show the whole relationship. Give one short takeaway in words.
  No question, reveal button or cooldown check is necessary.
- **Derive or predict.** Show only the known parts and the constraint. Leave
  the missing step open. Ask once in the conversation or in the drawing. During interviews,
  defer solution diagrams until feedback. Never hide essential build findings.
- **Repair.** Point to the earliest mismatch between the learner's model and
  a checked trace. Change one input if it exposes the cause. Avoid repeating
  a diagram that already failed to help.
- **Explore.** Use interaction only when varying a parameter or stepping through
  events teaches more than a static view. Check a normal case and a boundary.
  Treat clicks as private. A reported reveal is help. Silence gives no evidence.

## Render and verify

Use the host's simplest reliable inline format. A compact text sketch works
well for a short flow. Use a native diagram, chart or self-contained SVG when
layout matters. On narrow displays simplify labels and reduce branches.
Use readable contrast and direct labels. Never rely on color alone. Check
arrow direction, event order, axes, units and values against the source.
Distinguish actual, proposed and synthetic examples. Inspect rendered output
when supported. Fall back to a labeled sketch if rendering fails or is costly.

For interactive predictions, adapt [the slider template](../assets/experiment.html)
in a temporary copy. It includes a synthetic fee example. Use available preview tools to check layout and controls. If the host cannot render interactive content, show two static cases.
Keep lessons self-contained. No external assets, network, tracking, storage,
private values or executable project content. Never change the installed asset,
target project or recall ledger from a visual. Clean up temporary previews.
