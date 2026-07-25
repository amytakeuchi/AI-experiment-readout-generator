"""
llm_readout.py

Takes the raw statistical output for an A/B test and uses an LLM
(Claude, via the Anthropic API) to draft a plain-English, stakeholder-ready
readout: what happened, whether it's significant, and what to do next.

Handles both metric types:
- "conversion" experiments (two-proportion z-test results)
- "continuous" experiments (Welch's t-test results)

If no ANTHROPIC_API_KEY is set in the environment, falls back to a
deterministic template-based readout so the pipeline still runs
end-to-end for demo/offline purposes.
"""

import os

SYSTEM_PROMPT = """You are an analytics partner who writes clear, decision-ready
A/B test readouts for non-technical business stakeholders (e.g., a product
manager or VP). Given the experiment context and statistical results, produce
a concise readout with exactly these sections:

1. **Result** — one line: Significant win / Significant loss / Not significant (inconclusive)
2. **Summary** — 2-3 plain-English sentences explaining what happened, avoiding jargon like "p-value", "z-score", or "t-statistic" where possible (translate into "confidence" language instead).
3. **Recommendation** — one clear action: Ship it / Hold and keep it running / Kill it and try a different approach. Justify in one sentence.
4. **Caveats** — 1 sentence noting any limitation (e.g., sample size, borderline result, external factors to watch).

Keep the total readout under 150 words. Do not repeat the raw statistics back verbatim; interpret them."""

def validate_llm_output(result: dict, generated_text: str) -> str:
    """
    Checks whether the LLM output is consistent with statistical results.

    Prevents obvious interpretation errors such as:
    - calling a significant result "not significant"
    - calling a positive lift a "loss"
    """

    text = generated_text.lower()

    if result["is_significant"] and "not significant" in text:
        return (
            "WARNING: LLM interpretation conflicts with statistical result. "
            "Please review.\n\n"
            + generated_text
        )

    if result["absolute_lift"] > 0 and "loss" in text:
        return (
            "WARNING: LLM interpretation conflicts with positive lift. "
            "Please review.\n\n"
            + generated_text
        )

    if result["absolute_lift"] < 0 and "win" in text:
        return (
            "WARNING: LLM interpretation conflicts with negative lift. "
            "Please review.\n\n"
            + generated_text
        )

    return generated_text

def _build_user_prompt(experiment: dict, result: dict) -> str:
    """Builds the LLM prompt, branching on metric_type since conversion
    and continuous experiments carry different statistical fields."""

    if experiment["metric_type"] == "conversion":
        return f"""Experiment: {experiment['name']}
Hypothesis: {experiment['hypothesis']}
Primary metric: {experiment['metric']} (conversion/proportion metric)
Statistical test used: two-proportion z-test

Results:
- Control: {experiment['control_conversions']} / {experiment['control_size']} ({result['control_rate']*100:.2f}%)
- Variant: {experiment['variant_conversions']} / {experiment['variant_size']} ({result['variant_rate']*100:.2f}%)
- Absolute lift: {result['absolute_lift']*100:.2f} percentage points
- Relative lift: {result['relative_lift_pct']}%
- 95% CI on difference: [{result['ci_95_low']*100:.2f}%, {result['ci_95_high']*100:.2f}%]
- p-value: {result['p_value']} (alpha = {result['alpha']})
- Statistically significant: {result['is_significant']}

Write the readout now."""

    else:  # continuous
        return f"""Experiment: {experiment['name']}
Hypothesis: {experiment['hypothesis']}
Primary metric: {experiment['metric']} (continuous/numeric metric)
Statistical test used: Welch's t-test

Results:
- Control: mean = {result['control_mean']}, std = {result['control_std']}, n = {result['control_n']}
- Variant: mean = {result['variant_mean']}, std = {result['variant_std']}, n = {result['variant_n']}
- Absolute lift: {result['absolute_lift']}
- Relative lift: {result['relative_lift_pct']}%
- 95% CI on difference: [{result['ci_95_low']}, {result['ci_95_high']}]
- t-statistic: {result['t_statistic']} (df = {result['degrees_of_freedom']})
- p-value: {result['p_value']} (alpha = {result['alpha']})
- Statistically significant: {result['is_significant']}

Write the readout now."""


def _fallback_template_readout(experiment: dict, result: dict) -> str:
    """
    Deterministic, non-LLM fallback so the project still runs end-to-end
    without requiring an API key (used for demo / offline mode). Branches
    on metric_type since conversion and continuous results use different
    field names.
    """
    is_conversion = experiment["metric_type"] == "conversion"

    if result["is_significant"] and result["absolute_lift"] > 0:
        verdict = "Significant win"
        rec = "Ship it — the variant outperformed control with high confidence."
    elif result["is_significant"] and result["absolute_lift"] < 0:
        verdict = "Significant loss"
        rec = "Kill it — the variant underperformed control with high confidence."
    else:
        verdict = "Not significant (inconclusive)"
        rec = "Hold and keep it running — there isn't enough evidence yet to call a winner."

    if is_conversion:
        summary = (
            f"The variant moved {experiment['metric']} from "
            f"{result['control_rate']*100:.1f}% to {result['variant_rate']*100:.1f}% "
            f"({result['relative_lift_pct']:+.1f}% relative change). "
            f"{'This difference is unlikely to be due to chance.' if result['is_significant'] else 'This difference could plausibly be due to chance given the sample size.'}"
        )
        large_sample = experiment["control_size"] > 8000 and abs(result["relative_lift_pct"]) > 5
    else:
        summary = (
            f"The variant moved average {experiment['metric']} from "
            f"{result['control_mean']:.2f} to {result['variant_mean']:.2f} "
            f"({result['relative_lift_pct']:+.1f}% relative change). "
            f"{'This difference is unlikely to be due to chance.' if result['is_significant'] else 'This difference could plausibly be due to chance given natural variation in the data.'}"
        )
        large_sample = result["control_n"] > 1500 and abs(result["relative_lift_pct"]) > 3

    caveat = (
        "Sample size and effect size are both reasonably large, so this read is fairly reliable."
        if large_sample
        else "Effect size is small and/or sample size is limited, so treat this result with some caution."
    )

    return (
        f"**Result:** {verdict}\n\n"
        f"**Summary:** {summary}\n\n"
        f"**Recommendation:** {rec}\n\n"
        f"**Caveats:** {caveat}"
    )


def generate_readout(experiment: dict, result: dict) -> str:
    """
    Generates the plain-English readout. Uses Claude via the Anthropic API
    if ANTHROPIC_API_KEY is set; otherwise falls back to a template so the
    pipeline is fully runnable without credentials.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")

    if not api_key:
        return _fallback_template_readout(experiment, result)

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=400,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": _build_user_prompt(experiment, result)}
            ],
        )
        text_blocks = [b.text for b in message.content if b.type == "text"]

        generated_text = "\n".join(text_blocks).strip()

        return validate_llm_output(result, generated_text)
        # text_blocks = [b.text for b in message.content if b.type == "text"]
        # return "\n".join(text_blocks).strip()

    except Exception as e:
        # Graceful degradation: if the API call fails for any reason
        # (rate limit, network, bad key), fall back rather than crash.
        fallback = _fallback_template_readout(experiment, result)
        return f"{fallback}\n\n_(Note: LLM call failed — showing template fallback. Error: {e})_"


if __name__ == "__main__":
    from generate_experiments import generate_experiments
    from stats_engine import analyze_experiment, analyze_continuous_experiment

    for exp in generate_experiments():
        if exp["metric_type"] == "conversion":
            res = analyze_experiment(exp)
        else:
            res = analyze_continuous_experiment(exp)
        print(generate_readout(exp, res))
        print("-" * 60)
