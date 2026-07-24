"""
generate_experiments.py

Generates synthetic (mock) A/B test experiment data.
In a real environment, this module would be replaced with a SQL query
pulling actual experiment exposure + conversion data from a warehouse
(e.g., Snowflake/BigQuery). For this portfolio project we simulate
realistic experiment results so the pipeline can run end-to-end
without needing production data access.

Two experiment shapes are supported, matching the two most common
metric types analysts deal with in real experimentation work:

- "conversion" experiments: binary outcome per user (clicked / didn't,
  retained / didn't). Evaluated with a two-proportion z-test.
- "continuous" experiments: a numeric outcome per user (order value,
  session length, revenue). Evaluated with Welch's t-test.
"""

import random
import numpy as np


def generate_experiments(seed: int = 42):
    """
    Returns a list of mock experiment dicts, each representing
    a completed A/B test with a control and variant arm. Each dict
    has a "metric_type" field of "conversion" or "continuous" that
    determines which statistical test is applied downstream.
    """
    random.seed(seed)
    rng = np.random.default_rng(seed)

    experiments = [
        {
            "name": "Checkout Button Color Test",
            "hypothesis": "Changing the checkout button from gray to green will increase click-through to payment.",
            "metric": "click-through rate to payment page",
            "metric_type": "conversion",
            "control_size": 12500,
            "control_conversions": 1050,   # ~8.4%
            "variant_size": 12480,
            "variant_conversions": 1195,   # ~9.6%
        },
        {
            "name": "Onboarding Email Subject Line Test",
            "hypothesis": "A personalized subject line (using first name) will increase email open rate.",
            "metric": "email open rate",
            "metric_type": "conversion",
            "control_size": 40000,
            "control_conversions": 8800,   # 22.0%
            "variant_size": 40000,
            "variant_conversions": 8920,   # 22.3%
        },
        {
            "name": "New User Feature Walkthrough Test",
            "hypothesis": "Adding an interactive product walkthrough on first login will increase 7-day retention.",
            "metric": "7-day retention rate",
            "metric_type": "conversion",
            "control_size": 5000,
            "control_conversions": 1450,   # 29.0%
            "variant_size": 5000,
            "variant_conversions": 1650,   # 33.0%
        },
        {
            "name": "Pricing Page Layout Test",
            "hypothesis": "A simplified 3-tier pricing layout will increase upgrade conversion vs. the current 5-tier layout.",
            "metric": "upgrade conversion rate",
            "metric_type": "conversion",
            "control_size": 9000,
            "control_conversions": 342,    # 3.8%
            "variant_size": 9050,
            "variant_conversions": 356,    # 3.9% -- likely NOT significant, tests the "no clear winner" case
        },
        {
            # Continuous metric example #1: clear, significant lift
            "name": "Free Shipping Threshold Test",
            "hypothesis": "Lowering the free-shipping threshold from $75 to $50 will increase average order value.",
            "metric": "order value ($)",
            "metric_type": "continuous",
            # Simulate ~3000 orders per arm. Variant has a real, moderate lift.
            "control_values": np.round(rng.normal(loc=68, scale=22, size=3000), 2).tolist(),
            "variant_values": np.round(rng.normal(loc=73, scale=22, size=3000), 2).tolist(),
        },
        {
            # Continuous metric example #2: no real difference (tests the "inconclusive" case for t-test too)
            "name": "Homepage Video Autoplay Test",
            "hypothesis": "Autoplaying a product video on the homepage will increase average session duration.",
            "metric": "session duration (seconds)",
            "metric_type": "continuous",
            "control_values": np.round(rng.normal(loc=142, scale=55, size=2200), 1).tolist(),
            "variant_values": np.round(rng.normal(loc=144, scale=55, size=2200), 1).tolist(),
        },
    ]

    return experiments


if __name__ == "__main__":
    for exp in generate_experiments():
        print(exp["name"], "-", exp["metric_type"])
