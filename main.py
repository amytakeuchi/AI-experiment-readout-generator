"""
main.py

End-to-end pipeline:
1. Pull (mock) experiment data — both conversion and continuous metrics
2. Run the appropriate statistical test on each:
     - conversion metrics -> two-proportion z-test
     - continuous metrics -> Welch's t-test
3. Generate an AI-drafted, stakeholder-ready readout for each
4. Compile everything into a single Markdown report

Run:
    python main.py

Optional: set ANTHROPIC_API_KEY as an environment variable to use
real Claude-generated readouts instead of the offline template fallback.
"""

from datetime import date

from generate_experiments import generate_experiments
from stats_engine import analyze_experiment, analyze_continuous_experiment
from llm_readout import generate_readout


def build_report() -> str:
    experiments = generate_experiments()
    sections = [
        f"# Experiment Readout Report",
        f"_Generated {date.today().isoformat()}_",
        "",
        "Automated significance testing + AI-drafted summaries for all experiments "
        "that reached their target sample size this cycle. Conversion metrics are "
        "evaluated with a two-proportion z-test; continuous metrics are evaluated "
        "with Welch's t-test.",
        "",
        "---",
        "",
    ]

    for exp in experiments:
        is_conversion = exp["metric_type"] == "conversion"
        result = analyze_experiment(exp) if is_conversion else analyze_continuous_experiment(exp)
        readout = generate_readout(exp, result)

        sections.append(f"## {exp['name']}")
        sections.append(f"**Hypothesis:** {exp['hypothesis']}")
        test_name = "Two-proportion z-test" if is_conversion else "Welch's t-test"
        sections.append(f"**Test used:** {test_name}")
        sections.append("")

        if is_conversion:
            sections.append("| Metric | Control | Variant | Abs. Lift | Rel. Lift | p-value | Significant? |")
            sections.append("|---|---|---|---|---|---|---|")
            sections.append(
                f"| {exp['metric']} | {result['control_rate']*100:.2f}% | "
                f"{result['variant_rate']*100:.2f}% | {result['absolute_lift']*100:+.2f}pp | "
                f"{result['relative_lift_pct']:+.1f}% | {result['p_value']} | "
                f"{'Yes' if result['is_significant'] else 'No'} |"
            )
        else:
            sections.append("| Metric | Control Mean | Variant Mean | Abs. Lift | Rel. Lift | p-value | Significant? |")
            sections.append("|---|---|---|---|---|---|---|")
            sections.append(
                f"| {exp['metric']} | {result['control_mean']:.2f} | "
                f"{result['variant_mean']:.2f} | {result['absolute_lift']:+.2f} | "
                f"{result['relative_lift_pct']:+.1f}% | {result['p_value']} | "
                f"{'Yes' if result['is_significant'] else 'No'} |"
            )

        sections.append("")
        sections.append("### AI-Generated Readout")
        sections.append(readout)
        sections.append("")
        sections.append("---")
        sections.append("")

    return "\n".join(sections)


if __name__ == "__main__":
    report = build_report()
    with open("sample_output.md", "w") as f:
        f.write(report)
    print(report)
    print("\n\nSaved full report to sample_output.md")
