# Regress

Turn every agent failure into a deterministic regression test, and gate CI on pass^k instead of a single lucky run.

**Status:** work in progress. Week 0 done: demo agent and trace format.

## The idea

1. **Record** every tool call an agent makes in a run (a *trace*).
2. **Replay** a failed run with the tools unplugged and answered from the recording, while the model re-samples.
3. **Gate** changes: run each saved test k times and block the change unless it passes all k (pass^k).

## Repo layout

- `src/regress/` the tool itself (trace format now; replay, clustering, CLI next)
- `demo_agent/` a small booking agent with fake tools, used as the test subject
- `traces/` recorded runs (git-ignored)
- `tests/` unit tests

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest                                   # no API key needed
export ANTHROPIC_API_KEY=...
python -m demo_agent.agent s01           # one scenario
python -m demo_agent.agent --all         # all ten
```

## Results

Filled in after the evaluation. No numbers are claimed until they are measured.

| Metric | Value |
|---|---|
| Seeded bugs caught by the gate | TBD |
| Grader agreement with human labels (Cohen's kappa) | TBD |
| pass@1 vs pass^k gap on the demo agent | TBD |
