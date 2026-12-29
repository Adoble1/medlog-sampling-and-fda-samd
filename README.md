# MedLog Sampling Strategies and FDA AI/ML SaMD Guidance

This repository documents practical approaches to **MedLog** event-level logging for medical AI, with emphasis on risk-based sampling strategies, and maps these practices onto **FDA AI/ML Software as a Medical Device (SaMD)** guidance—particularly Predetermined Change Control Plans (PCCPs) and lifecycle management expectations.

It supports systems that need continuous real-world monitoring, external validation evidence, human-oversight tracking, and regulatory-ready audit trails (e.g., the Clinical AI Readiness & Integration Layer / CAIRIL pattern).

## MedLog Overview

MedLog (Nature, December 2026) is an open syslog-style protocol that creates one structured record every time a medical AI model is invoked. Each record has nine core fields:

1. **Header** — provenance, timestamps, event ID
2. **Model** — name, version, model card
3. **User** — calling process/workflow (and upstream human when available)
4. **Target** — patient, claim, or other entity (optional)
5. **Inputs** — features, prompts, images, structured data
6. **Artifacts** — intermediate results, reasoning traces, retrieved context
7. **Outputs** — what the clinician or downstream system saw
8. **Outcomes** — downstream clinical results (appended later)
9. **Feedback** — overrides, corrections, ratings (appended later)

Reference implementation: [mims-harvard/MedLog](https://github.com/mims-harvard/MedLog) (MIT license). Specification: [medlogprotocol.ai](https://medlogprotocol.ai/).

## MedLog Sampling Strategies

Full logging of every inference is often impractical due to volume, storage, privacy, and network constraints. MedLog explicitly supports **risk-based sampling**, lifecycle-aware retention, and write-behind caching.

### Recommended Sampling Approaches

| Strategy | When to Use | Implementation Notes |
|----------|-------------|----------------------|
| **Risk-based / uncertainty sampling** | Default for production | Sample 100% of high-confidence or high-risk cases (e.g., confidence < threshold, predicted adverse outcome, high-stakes specialty). Sample a lower fraction (1–10%) of routine low-risk cases. |
| **Stratified sampling** | Bias and subgroup monitoring | Stratify by patient demographics, site, scanner/vendor, time of day, or model version. Ensure minimum representation of under-represented groups. |
| **Outcome-linked oversampling** | Continuous performance monitoring | Always log cases that later have a linked clinical outcome (readmission, lab result, margin status, etc.). Use for prospective process and outcome tracking. |
| **Drift / anomaly triggered** | Real-time monitoring | Increase sampling rate when statistical process control or distribution-shift detectors fire (e.g., weather events, scanner change, population shift). |
| **Minimal mode** | Low-resource / intermittent network | Log only Header + Model + Output. Cache locally and sync later. Still sufficient for basic audit and override tracking. |
| **Full trace for agentic workflows** | Multi-step or LLM agent systems | Capture Artifacts for reasoning chains and AI-to-AI calls. Sample complete traces on a risk- or random basis. |

### Practical Controls
- **Retention**: Keep high-risk and outcome-linked records longer; age out routine samples according to a documented policy.
- **Privacy**: Hash or tokenize identifiers where possible; apply risk-based sampling to reduce PHI volume.
- **Placement**: Prefer an API gateway or LLM proxy so models themselves need no changes.
- **Metrics from samples**: Compute override rate, calibration drift, subgroup performance, and process metrics (time-to-report, additional tests) from the sampled stream.

These strategies were shown in the original MedLog pilots to surface real-world phenomena (performance degradation during severe weather, temporal bias from stale labs, increased testing after alerts) that offline benchmarks miss.

## FDA AI/ML SaMD Guidance Integration

### Predetermined Change Control Plan (PCCP)
Final guidance (December 2024 / August 2025 reissue) under Section 515C of the FD&C Act allows manufacturers to pre-authorize planned modifications to AI-enabled device software functions. Once authorized as part of the original 510(k), De Novo, or PMA, modifications executed exactly according to the plan generally do not require a new marketing submission.

A PCCP contains three components:
1. **Description of Modifications** — specific, bounded planned changes (retraining, threshold updates, etc.).
2. **Modification Protocol** — data requirements, training/validation methodology, performance evaluation criteria.
3. **Impact Assessment** — benefit-risk evaluation of each change and the collective set, including new hazards.

### How MedLog + Sampling Supports FDA Expectations
- **Real-world performance evidence**: Continuous MedLog records (especially outcome-linked and stratified samples) supply post-market data for the Impact Assessment and for demonstrating that a modification stayed within authorized bounds.
- **External validation & recalibration**: Gate results (domain-shift deltas, local recalibration weights) are logged as MedLog records and become the evidence package for a future PCCP Modification Protocol.
- **Human oversight**: Feedback field captures overrides and sign-offs; override-rate trends are directly usable for risk-control documentation.
- **Lifecycle management**: The same audit stream that feeds internal gates also generates the documentation regulators expect for iterative improvement under a PCCP.
- **Special controls alignment**: Many newer device classifications already require multi-site test data separate from training, subgroup analysis, and documented change plans—MedLog sampling strategies directly support these requirements.

### Additional Context
- Draft guidance on AI-Enabled Device Software Functions lifecycle management remains in draft (as of late 2026).
- Risk management should continue to follow ISO 14971 principles; MedLog provides the event-level data needed to detect emerging hazards.
- For generative or agentic systems, full artifact traces on a sampled basis help address transparency and failure-mode analysis.

## Related Projects

| Project | Description | Link |
|---------|-------------|------|
| **mims-harvard/MedLog** | Official reference implementation of the MedLog protocol (MIT). Schema, collector, OpenTelemetry support, and pilot code. | [GitHub](https://github.com/mims-harvard/MedLog) / [Docs](https://medlogprotocol.ai/) |
| **sekacorn/AIAuditLog** | Vendor-neutral, privacy-aware, tamper-evident audit logs for general AI systems | [GitHub](https://github.com/sekacorn/AIAuditLog) |
| **systima-ai/aiact-audit-log** | Structured audit logging aligned with EU AI Act Article 12 | [GitHub](https://github.com/systima-ai/aiact-audit-log) |
| **adagora/auditline** | Local proxy with redaction and hash-chained logs for LLM APIs | [GitHub](https://github.com/adagora/auditline) |
| **thehealthai/fda-risk-radar-mcp** | MCP server exposing FDA recalls, 510(k), and regulatory risk data | [GitHub](https://github.com/thehealthai/fda-risk-radar-mcp) |

This repository is complementary to the official MedLog project: it focuses on operational sampling playbooks and mapping to FDA PCCP evidence requirements.

## Suggested Repository Structure

```
.
├── README.md                  # this file
├── docs/
│   ├── sampling-strategies.md   # detailed sampling playbook
│   └── fda-pccp-mapping.md       # mapping CAIRIL-style gates to PCCP sections
├── examples/
│   ├── medlog-record-example.json
│   └── sampling_wrapper.py      # minimal risk-based sampling example
└── LICENSE
```

## References
- Noori et al., “A universal log for medical AI,” *Nature* (2026). DOI: 10.1038/s41586-026-11510-7
- FDA, “Marketing Submission Recommendations for a Predetermined Change Control Plan for Artificial Intelligence-Enabled Device Software Functions” (final guidance)
- MedLog protocol: https://medlogprotocol.ai/
- Reference implementation: https://github.com/mims-harvard/MedLog

This material is for educational and design-reference purposes and does not constitute regulatory advice.
