# Regress: project brief and build plan

Use this file two ways: (1) paste the "Project instructions" section into the new Claude Project's custom instructions, (2) upload this whole file as project knowledge.

---

## Project instructions (paste into the Claude Project)

You are helping Shrey Kumar build Regress, an open-source tool that turns AI agent failures into deterministic regression tests. He is a software engineer (UCSD CS and Math, about 16 months full time at UST) building this as a portfolio project for AI engineer, applied AI and forward deployed engineer roles. He has about 10 to 15 hours a week.

Rules:
- Be honest about status. Regress is early. Never let him claim results, numbers or features he has not built and measured. Resume bullets and application answers must separate "intended" from "measured".
- Keep the deterministic vs AI split: parsing, record and replay, statistics and CI gating are plain code. AI is used only for clustering and labeling failures, and as an LLM judge where code cannot check the answer.
- Work in small steps. Give one step at a time with the exact commands and a clear "done when" check. Ask him to paste real output (errors, traces, test results) and build on that, not on guesses.
- Python 3.11+, minimal dependencies, tests for every module. SQLite before Postgres.
- Plain language first, then detail. No em dashes. Human tone.
- When he is ready to apply with it, help him write truthful "building" language until the results table is real.

## What Regress does (plain language)

AI agents fail unpredictably, so teams cannot tell whether a fix really worked. Regress:
1. **Records** every tool call an agent makes in a run (a trace).
2. **Replays** a failed run with tools answered from the recording (so nothing real happens) while the model still re-samples.
3. **Generates a test** per failure pattern with a deterministic check (for example, "booking party size must equal the request").
4. **Gates changes** with pass^k: run each test k times (say 10) and block the change unless it passes all k.

pass^k means "succeeds every time in k tries", not "at least once". An agent that is right 90% of the time passes 10 in a row only about 35% of the time.

## Repo layout

```
src/regress/        the tool (trace.py exists; replay, cluster, generate, ci to come)
demo_agent/         booking agent + fake tools (the test subject)
traces/             recorded runs (git-ignored)
tests/              unit tests
```

---

## Step-by-step: what you do

### Step 0: Prerequisites (30 min)
- Python 3.11 or newer (`python3 --version`).
- Git installed and a GitHub account.
- An Anthropic API key (console.anthropic.com), and a few dollars of credit.
- A code editor (VS Code or Cursor).

### Step 1: Unpack and run the tests (15 min)
```bash
tar xzf regress_project.tar.gz && cd regress
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```
**Done when:** 5 tests pass. No API key needed for this.

### Step 2: Put it on GitHub (15 min)
```bash
git init && git add . && git commit -m "Regress: week 0 scaffold"
# create an empty repo named "regress" on github.com, then:
git remote add origin https://github.com/<you>/regress.git
git branch -M main && git push -u origin main
```
**Done when:** the repo is public with the README showing. Recruiters will look at this.

### Step 3: First real run (30 min)
```bash
export ANTHROPIC_API_KEY=sk-ant-...
python -m demo_agent.agent s01
python -m demo_agent.agent --all
```
Open the files in `traces/` and read one start to finish.
**Done when:** you have 10 trace files and can explain what each tool call did. If anything errors, paste it to Claude in the project.

### Step 4: Write down what went wrong (30 min)
Check each trace against the `expect` field in `demo_agent/scenarios.json`. Note any run where the agent booked the wrong party size, skipped `get_policy`, ignored the private room, or booked over the limit.
**Done when:** you have a short list of real failures (even if it is empty, note that). This list feeds your application answers.

### Week 1: Recorder and trace tools
Wrap tool calls so recording is automatic, and add a `regress traces` command to list and inspect runs.
**Done when:** `regress traces` prints your 10 runs with pass or fail against `expect`.

### Week 2: Replay engine
Replace the real tools with answers from a recorded trace. Strict argument matching; a different call is a "diverged" status, not a pass.
**Done when:** you can replay one run 10 times with zero real tool calls and see the model's choices vary.

### Week 3: Clustering and test generation
Group failures by cause (embeddings plus an LLM label), then generate one test per group with a plain-code assertion first.
**Done when:** a failed trace becomes a saved test file that fails on the bug and passes when fixed.

### Week 4: The pass^k gate
`regress ci` runs each saved test k times and exits non-zero if any slips. Add a GitHub Action.
**Done when:** a pull request that reintroduces a bug is blocked in CI.

### Week 5: The proof
Plant about 20 bugs (prompt tweaks, vague tool descriptions, missing limit checks). Measure how many the gate catches. Hand-label 50 results and compute agreement with your LLM judge (Cohen's kappa). Compare pass@1 with pass^k.
**Done when:** the README results table has real numbers.

### Week 6: Polish
Small dashboard, README with results, 3-minute demo video, deploy.
**Done when:** a stranger can clone, run and understand it in 10 minutes.

If you fall behind, cut the dashboard first. Never cut Week 5.

---

## Resume and application language

While building: "Building Regress, an open-source tool that converts AI agent failures into deterministic regression tests with record/replay tool mocks and pass^k CI gating."

After Week 5 (only with real numbers): "Caught X of Y seeded regressions, with pass^k exposing Z points of unreliability that single-run scoring missed."

## Background research (why this project)

- Hiring guides rank "has an eval suite" as the top portfolio signal for AI engineers, and say a live project with measured results beats a polished repo with none.
- Single-attempt benchmark scores overestimate agent reliability; pass^k is a better predictor.
- Observability tools show what happened; teams still struggle to turn production failures into regression cases.
- Competitors to know: Langfuse, Arize Phoenix, LangSmith, Braintrust. Regress's wedge is narrow: trace to deterministic regression case, open source, CLI first, with pass^k gating.
