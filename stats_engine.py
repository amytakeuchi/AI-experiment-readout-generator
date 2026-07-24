"""
stats_engine.py

Core statistical logic for evaluating A/B test results.

Two tests are implemented, one per metric type:
- analyze_experiment(): two-proportion z-test, for binary conversion
  metrics (click/no-click, retained/not-retained).
- analyze_continuous_experiment(): Welch's t-test, for numeric metrics
  (order value, session duration, revenue per user).
"""

import math
import numpy as np
from scipy import stats


def analyze_experiment(experiment: dict, alpha: float = 0.05) -> dict:
    """
    Runs a two-proportion z-test on a single experiment and returns
    a dict of computed statistics used downstream by the LLM readout
    generator.

    Parameters
    ----------
    experiment : dict
        Must contain control_size, control_conversions,
        variant_size, variant_conversions.
    alpha : float
        Significance threshold (default 0.05 / 95% confidence).
    """
    c_n = experiment["control_size"]
    c_x = experiment["control_conversions"]
    v_n = experiment["variant_size"]
    v_x = experiment["variant_conversions"]

    p_c = c_x / c_n
    p_v = v_x / v_n

    # Pooled proportion for the standard error under H0 (no difference)
    p_pool = (c_x + v_x) / (c_n + v_n)
    se_pool = math.sqrt(p_pool * (1 - p_pool) * (1 / c_n + 1 / v_n))

    if se_pool == 0:
        z = 0.0
    else:
        z = (p_v - p_c) / se_pool

    # Two-tailed p-value
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))

    # Unpooled SE for the confidence interval on the difference
    se_diff = math.sqrt((p_c * (1 - p_c)) / c_n + (p_v * (1 - p_v)) / v_n)
    z_crit = stats.norm.ppf(1 - alpha / 2)
    diff = p_v - p_c
    ci_low = diff - z_crit * se_diff
    ci_high = diff + z_crit * se_diff

    absolute_lift = diff
    relative_lift = (diff / p_c) if p_c > 0 else float("inf")

    is_significant = p_value < alpha

    return {
        "control_rate": round(p_c, 4),
        "variant_rate": round(p_v, 4),
        "absolute_lift": round(absolute_lift, 4),
        "relative_lift_pct": round(relative_lift * 100, 2),
        "z_score": round(z, 3),
        "p_value": round(p_value, 4),
        "ci_95_low": round(ci_low, 4),
        "ci_95_high": round(ci_high, 4),
        "is_significant": is_significant,
        "alpha": alpha,
    }


def analyze_continuous_experiment(experiment: dict, alpha: float = 0.05) -> dict:
    """
    Runs Welch's t-test on a single continuous-metric experiment (e.g.
    order value, session duration) and returns a dict of computed
    statistics used downstream by the LLM readout generator.

    Welch's t-test (rather than Student's t-test) is used because it
    does NOT assume the two groups have equal variance -- a safer
    default for real experiment data, where control and variant
    almost never have identical spread.

    Parameters
    ----------
    experiment : dict
        Must contain control_values and variant_values (lists/arrays
        of per-user numeric outcomes).
    alpha : float
        Significance threshold (default 0.05 / 95% confidence).
    """
    control = np.array(experiment["control_values"], dtype=float)
    variant = np.array(experiment["variant_values"], dtype=float)

    mean_c = control.mean()
    mean_v = variant.mean()
    std_c = control.std(ddof=1)
    std_v = variant.std(ddof=1)
    n_c = len(control)
    n_v = len(variant)

    # Welch's t-test: equal_var=False is what makes this Welch's rather
    # than Student's t-test.
    t_stat, p_value = stats.ttest_ind(variant, control, equal_var=False)

    # Welch-Satterthwaite standard error + degrees of freedom, used for
    # the confidence interval on the difference in means.
    se_diff = math.sqrt((std_c ** 2) / n_c + (std_v ** 2) / n_v)
    df = ((std_c ** 2 / n_c + std_v ** 2 / n_v) ** 2) / (
        ((std_c ** 2 / n_c) ** 2) / (n_c - 1) + ((std_v ** 2 / n_v) ** 2) / (n_v - 1)
    )
    t_crit = stats.t.ppf(1 - alpha / 2, df)

    diff = mean_v - mean_c
    ci_low = diff - t_crit * se_diff
    ci_high = diff + t_crit * se_diff

    relative_lift = (diff / mean_c) if mean_c != 0 else float("inf")
    is_significant = p_value < alpha

    return {
        "control_mean": round(mean_c, 3),
        "variant_mean": round(mean_v, 3),
        "control_std": round(std_c, 3),
        "variant_std": round(std_v, 3),
        "control_n": n_c,
        "variant_n": n_v,
        "absolute_lift": round(diff, 3),
        "relative_lift_pct": round(relative_lift * 100, 2),
        "t_statistic": round(t_stat, 3),
        "degrees_of_freedom": round(df, 1),
        "p_value": round(p_value, 4),
        "ci_95_low": round(ci_low, 3),
        "ci_95_high": round(ci_high, 3),
        "is_significant": is_significant,
        "alpha": alpha,
    }


if __name__ == "__main__":
    from generate_experiments import generate_experiments

    for exp in generate_experiments():
        if exp["metric_type"] == "conversion":
            result = analyze_experiment(exp)
        else:
            result = analyze_continuous_experiment(exp)
        print(exp["name"], "->", result)
