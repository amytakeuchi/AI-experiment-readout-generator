# Experiment Readout Report
_Generated 2026-07-24_

Automated significance testing + AI-drafted summaries for all experiments that reached their target sample size this cycle. Conversion metrics are evaluated with a two-proportion z-test; continuous metrics are evaluated with Welch's t-test.

---

## Checkout Button Color Test
**Hypothesis:** Changing the checkout button from gray to green will increase click-through to payment.
**Test used:** Two-proportion z-test

| Metric | Control | Variant | Abs. Lift | Rel. Lift | p-value | Significant? |
|---|---|---|---|---|---|---|
| click-through rate to payment page | 8.40% | 9.58% | +1.18pp | +14.0% | 0.0012 | Yes |

### AI-Generated Readout
## Checkout Button Color Test — Readout

**1. Result**
Significant win

**2. Summary**
The green checkout button meaningfully outperformed the gray one, driving more users through to the payment page. We're over 99% confident this improvement is real and not due to chance. The green button lifted payment page visits by roughly 14% — translating to about 118 additional conversions per 10,000 visitors.

**3. Recommendation**
**Ship it.** The effect is statistically convincing, the confidence interval is entirely positive, and the magnitude of the lift is commercially meaningful.

**4. Caveats**
While this test is clean, monitor downstream metrics (completed purchases, revenue per visitor) post-launch to confirm the click-through gains translate into actual revenue rather than unqualified traffic.

---

## Onboarding Email Subject Line Test
**Hypothesis:** A personalized subject line (using first name) will increase email open rate.
**Test used:** Two-proportion z-test

| Metric | Control | Variant | Abs. Lift | Rel. Lift | p-value | Significant? |
|---|---|---|---|---|---|---|
| email open rate | 22.00% | 22.30% | +0.30pp | +1.4% | 0.3069 | No |

### AI-Generated Readout
## Onboarding Email Subject Line Test — Readout

**1. Result**
Not significant (inconclusive)

**2. Summary**
The personalized subject line nudged open rates up by 0.30 percentage points (22.0% → 22.3%), but we don't have enough confidence this reflects a real effect — the range of plausible outcomes spans both a small improvement and a small decline. With 80,000 emails sent, this result is likely a reliable signal that the true impact is minimal.

**3. Recommendation**
Kill it and try a different approach. The lift is too small to matter commercially, and personalization alone isn't moving the needle — consider testing stronger hooks like urgency, curiosity-driven copy, or benefit-led subject lines.

**4. Caveats**
The confidence interval includes zero, meaning this could be a true null effect, so further runtime is unlikely to change the conclusion without a fundamentally different variant.

---

## New User Feature Walkthrough Test
**Hypothesis:** Adding an interactive product walkthrough on first login will increase 7-day retention.
**Test used:** Two-proportion z-test

| Metric | Control | Variant | Abs. Lift | Rel. Lift | p-value | Significant? |
|---|---|---|---|---|---|---|
| 7-day retention rate | 29.00% | 33.00% | +4.00pp | +13.8% | 0.0 | Yes |

### AI-Generated Readout
## A/B Test Readout: New User Feature Walkthrough

**1. Result**
✅ Significant Win

**2. Summary**
Users who received the interactive walkthrough on first login were retained at a 33% rate after 7 days, compared to 29% for those who didn't — a 4 percentage point improvement. We have very high confidence this lift is real and not due to chance, with the true benefit likely falling between 2.2 and 5.8 points. This represents a meaningful ~14% relative improvement in early retention.

**3. Recommendation**
🚢 **Ship it** — The walkthrough drives a substantial, reliable retention gain that justifies full rollout immediately.

**4. Caveats**
Results reflect a single cohort of new users, so monitor retention trends post-launch to confirm the effect holds across different acquisition periods and user segments.

---

## Pricing Page Layout Test
**Hypothesis:** A simplified 3-tier pricing layout will increase upgrade conversion vs. the current 5-tier layout.
**Test used:** Two-proportion z-test

| Metric | Control | Variant | Abs. Lift | Rel. Lift | p-value | Significant? |
|---|---|---|---|---|---|---|
| upgrade conversion rate | 3.80% | 3.93% | +0.13pp | +3.5% | 0.6413 | No |

### AI-Generated Readout
## Pricing Page Layout Test — Readout

**1. Result**
Not significant (inconclusive)

**2. Summary**
The simplified 3-tier pricing layout showed a very small increase in upgrade conversions, but we don't have enough confidence to conclude it's a real effect — the result could easily be due to random chance. The range of plausible outcomes actually includes scenarios where the new layout *hurts* conversions, which tells us this test didn't land cleanly in either direction.

**3. Recommendation**
Hold and keep it running — the directional signal is mildly positive, but the confidence interval is too wide to act on; gathering more data will clarify whether this lift is real or noise.

**4. Caveats**
The observed lift is quite small (under 0.2 percentage points), so even if a longer test confirms significance, consider whether the business impact justifies a full rollout.

---

## Free Shipping Threshold Test
**Hypothesis:** Lowering the free-shipping threshold from $75 to $50 will increase average order value.
**Test used:** Welch's t-test

| Metric | Control Mean | Variant Mean | Abs. Lift | Rel. Lift | p-value | Significant? |
|---|---|---|---|---|---|---|
| order value ($) | 67.44 | 73.19 | +5.75 | +8.5% | 0.0 | Yes |

### AI-Generated Readout
## Free Shipping Threshold Test — A/B Readout

**1. Result**
Significant win

**2. Summary**
Lowering the free-shipping threshold to $50 meaningfully increased average order value by ~$5.76 (8.5%). We are virtually certain this lift is real and not due to chance — the confidence interval suggests the true benefit falls between $4.64 and $6.87 per order. With 3,000 customers per group, the result is highly reliable.

**3. Recommendation**
Ship it — the lift is substantial, consistent, and observed across a large sample, making this a clear improvement worth rolling out broadly.

**4. Caveats**
Before launching, confirm that the margin gained from higher order values outweighs any added shipping cost absorbed by lowering the threshold, as profitability impact was not measured in this test.

---

## Homepage Video Autoplay Test
**Hypothesis:** Autoplaying a product video on the homepage will increase average session duration.
**Test used:** Welch's t-test

| Metric | Control Mean | Variant Mean | Abs. Lift | Rel. Lift | p-value | Significant? |
|---|---|---|---|---|---|---|
| session duration (seconds) | 141.67 | 142.53 | +0.86 | +0.6% | 0.6059 | No |

### AI-Generated Readout
## Homepage Video Autoplay Test — Readout

**1. Result**
Not significant (inconclusive)

**2. Summary**
The autoplaying video produced virtually no change in how long visitors stayed on the site — less than one second of difference on average. We don't have enough confidence to attribute even this tiny lift to the video itself; the result is well within the range we'd expect from random chance. With 2,200 users per group, the test was well-powered, making it unlikely we're missing a meaningful effect.

**3. Recommendation**
Kill it and try a different approach. The feature didn't move the needle on engagement, and autoplay carries real risks (accessibility concerns, ad-blocker conflicts, user annoyance) that aren't justified by a near-zero gain.

**4. Caveats**
The confidence interval includes small positive *and* negative values, so we can't rule out a slight harm to experience — worth monitoring bounce rate if autoplay is reconsidered in future iterations.

---
