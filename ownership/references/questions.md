# Selecting the highest-value question

Read the changed code, tests or experiment first. Anchor the prompt to a specific claim. Prefer a decision that was actually made over a generic concept, and one that connects to earlier questions. If the question uses a term the learner has not met, such as selection bias or a model name, define it and show where it appears in the project before asking. Rotate explanation, prediction, defense, debugging, derivation and validation. Occasionally invite a tiny independent implementation during explicit practice.

- Quant research — prioritize information timing, selection bias, noisy estimates, leakage across splits, uncertainty, baseline quality and reproducibility. “We chose the best of 200 signals. What does that change about the evidence you need before trusting the reported Sharpe?”
- Trading — test execution assumptions, fees, queue position, inventory exposure and stress cases. “The market touched our limit price. What would we need to establish before counting a fill?”
- Quant development — test numerical error, deterministic replay, tail latency, memory layout and contention. “Two orders share a timestamp. How could we verify replay preserves priority?”
- General engineering — ask about invariants, complexity, failure recovery, scaling and alternatives. “A worker crashes after writing the output. What happens on retry?”

Before building, give only the constraints, or for a full design problem follow [derivation](derivation.md). For instance, “We need fast cancellation by ID and FIFO within each price. How would you organize the book?” After building, change one constraint and ask which assumption breaks. Avoid asking for library names or syntax.
