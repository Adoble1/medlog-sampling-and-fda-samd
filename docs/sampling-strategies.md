# MedLog Sampling Strategies Playbook

## Goal
Enable continuous real-world monitoring of medical AI while controlling storage, privacy exposure, network load, and cost.

## Core Strategies

### 1. Risk-based / Uncertainty Sampling
- Always capture: predictions with low confidence, high-stakes specialties, predicted adverse events, or cases routed to human review.
- Down-sample routine high-confidence cases (e.g., 5%).
- Implementation: score each inference for risk; use a Bernoulli or reservoir sampler conditioned on the risk score.

### 2. Stratified Sampling
- Dimensions: site, device/vendor, demographic strata, time-of-day, model version.
- Guarantee minimum sample size per stratum so subgroup performance and bias can be estimated.
- Useful for supporting FDA expectations around subgroup analysis and multi-site evidence.

### 3. Outcome-linked Oversampling
- When a clinical outcome later becomes available (lab result, margin status, readmission, etc.), ensure the original inference record is retained or re-sampled at 100%.
- Supports prospective process and outcome measurement.

### 4. Drift-triggered Adaptive Sampling
- Monitor input distributions or performance proxies.
- Temporarily raise sampling rate when shift is detected (scanner change, weather event, population shift).
- Matches observed MedLog pilot findings (weather-related degradation).

### 5. Minimal Mode
- Header + Model + Output only.
- Local cache + later sync.
- Suitable for low-resource or intermittent-connectivity settings (as designed in the MedLog protocol).

### 6. Full-trace Sampling for Agentic / Multi-stage Workflows
- Capture Artifacts (reasoning traces, intermediate AI-to-AI calls).
- Sample complete traces at a lower base rate or on risk triggers.
- Helps transparency and failure-mode analysis for generative systems.

## Retention and Privacy
- Longer retention for high-risk, outcome-linked, and override records.
- Tokenize or hash identifiers where full PHI is not required for the monitoring use case.
- Document the sampling and retention policy as part of the quality system / risk management file.

## Integration with Gates
- External validation runs: log at 100%.
- Human-in-the-loop overrides: always capture in Feedback field.
- Workflow process metrics: derive from the sampled stream.

These strategies keep the MedLog audit trail useful for both internal operational gates and external regulatory evidence.
