# Role examples

- Quant research — prioritize information timing, selection bias, noisy estimates, leakage across splits, uncertainty, baseline quality and reproducibility. “We chose the best of 200 signals. What does that change about the evidence you need before trusting the reported Sharpe?”
- Trading — test execution assumptions, fees, queue position, inventory exposure and stress cases. “The market touched our limit price. What would we need to establish before counting a fill?”
- Quant development — test numerical error, deterministic replay, tail latency, memory layout and contention. “Two orders share a timestamp. How could we verify replay preserves priority?”
- General engineering — ask about invariants, complexity, failure recovery, scaling and alternatives. “A worker crashes after writing the output. What happens on retry?”
