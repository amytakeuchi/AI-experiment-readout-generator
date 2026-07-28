# Experiment Readout Generator

An AI-powered automation tool that turns raw A/B test results into stakeholder-ready
decision readouts — automatically.

Analysts spend a lot of time doing the same thing after every experiment: run the
significance test, then hand-write a summary for a non-technical stakeholder explaining
what happened and what to do next. This project automates that last mile: it takes
experiment data, runs the statistics, and uses Claude (Anthropic's LLM) to draft a
clear, decision-ready readout — turning a manual, repetitive analytics task into a
self-serve automation.

## Why this project

Built to demonstrate the intersection of three skills:
- **SQL/analytical problem solving** — statistical logic (two-proportion z-test, confidence intervals) applied to experiment data
- **Experimentation** — proper A/B test evaluation methodology (significance testing, not just "which number is bigger")
- **AI/automation** — using an LLM pragmatically to eliminate a real manual step in the analytics workflow, not AI for its own sake

## Architecture

```
experiment-readout-generator/
    |
├── generate_experiments.py
|
|       Generates mock experiment data:
|       - conversion metrics
|       - continuous metrics
|
|       Production equivalent:
|       SQL / warehouse pipeline
|
↓

├── stats_engine.py
|
|       Performs statistical analysis:
|
|       Conversion metrics:
|       - Two-proportion z-test
|
|       Continuous metrics:
|       - Welch's t-test
|
↓

├── validation_layer.py
|
|       Validates analytical outputs before
|       sending results to the LLM.
|
|       Checks:
|       - required fields exist
|       - statistical results are consistent
|       - recommendation constraints
|       - prevents unsupported conclusions
|
↓

├── llm_readout.py
|
|       Uses Claude API to generate:
|       - experiment summary
|       - business interpretation
|       - recommendation
|       - caveats
|
↓

├── main.py
|
|       Pipeline orchestration:
|       - load experiment
|       - select statistical method
|       - validate outputs
|       - generate AI summary
|       - compile report
|
↓

└── sample_output.md
```

**Data flow:** mock experiment data → statistical engine (test selected by metric type) → LLM prompt → formatted readout → compiled report

## Which statistical test, and why

Experiments in this project fall into two categories, and the pipeline picks the test
based on which one applies — this mirrors how a real analytics team would evaluate
different experiment types, rather than forcing every result through one formula.

**Conversion metrics (click/no-click, retained/not-retained, opened/not-opened)**
are binary per-user outcomes, so they're evaluated with a **two-proportion z-test** —
the standard method for comparing two conversion rates. A regular t-test doesn't
apply here because it compares *means* of continuous data, not proportions; a
chi-square test would give a mathematically equivalent answer but doesn't cleanly
surface the lift size and confidence interval that stakeholders actually want to see.
Fisher's exact test is a better choice only at very small sample sizes (rule of
thumb: under ~30-50 per group) — these experiments all have thousands of users per
arm, so the z-test's normal approximation holds up fine.

One implementation detail worth calling out: the z-test uses two different standard
error formulas for two different purposes. The **pooled** standard error (assuming
no real difference between groups) is used for the p-value, since that's the
correct assumption when testing "is there a difference at all." The **unpooled**
standard error is used for the confidence interval, since estimating the *size* of
a real difference shouldn't assume there isn't one.

**Continuous metrics (order value, session duration, revenue per user)**
are numeric outcomes per user, so they're evaluated with **Welch's t-test** rather
than a standard Student's t-test. Welch's version doesn't assume the two groups
have equal variance — a safer default for real experiment data, where control and
variant essentially never have identical spread. The trade-off is a slightly more
complex degrees-of-freedom calculation (Welch–Satterthwaite), which the code
handles automatically.

| | Metric type | Test | Key assumption relaxed |
|---|---|---|---|
| Conversion metrics | Binary (click/no-click) | Two-proportion z-test | Pooled SE for p-value, unpooled SE for CI |
| Continuous metrics | Numeric (order value, duration) | Welch's t-test | Does not assume equal variance between groups |

## How to run

```bash
pip install -r requirements.txt

# Optional: use real Claude-generated readouts instead of the template fallback
export ANTHROPIC_API_KEY=your_key_here

python main.py
```

This generates `sample_output.md` — a full report across all experiments, each with
its stats table and AI-drafted readout.

## Design choices worth calling out

- **Test selection matches metric type** — two-proportion z-test for conversion outcomes, Welch's t-test for continuous outcomes — rather than forcing every result through the same formula. See "Which statistical test, and why" above for the full reasoning.
- **Graceful degradation**: if the API key is missing or the API call fails, the tool falls back to a deterministic template rather than crashing — a small but deliberate reliability choice for anything meant to run unattended.
- **Structured prompting**: the LLM is given raw stats (not asked to compute them itself) and constrained to a fixed output format, so results are consistent and reviewable rather than free-form.
- **Realistic test set**: includes a "no clear winner" case for each metric type (Pricing Page Layout Test for conversions, Homepage Video Autoplay Test for continuous metrics) on purpose, to confirm the tool doesn't just always say "ship it."

## Possible extensions

- Slack/email delivery of the readout when an experiment reaches its sample size
- Sequential testing / always-valid p-values, for teams that peek at results before the experiment officially ends
- A simple front-end for non-technical stakeholders to submit experiment results directly
