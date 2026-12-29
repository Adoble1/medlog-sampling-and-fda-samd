# Mapping MedLog Sampling and CAIRIL-style Gates to FDA PCCP

## PCCP Components (Final Guidance)
1. Description of Modifications
2. Modification Protocol
3. Impact Assessment

## How the System Supplies Each Component

| PCCP Component | Evidence Source from MedLog + Gates | Notes |
|----------------|-------------------------------------|-------|
| Description of Modifications | Planned changes (retraining data window, threshold map, limited fine-tune) documented at gate exit | Must remain within intended use and be specific/bounded. |
| Modification Protocol | External validation results, local recalibration procedure, performance evaluation criteria logged as MedLog records | Data management, training methodology, and acceptance criteria come directly from the External Validation & Recalibration Gate. |
| Impact Assessment | Outcome-linked and stratified MedLog samples; override rates; process metrics (time, additional tests, margin status); drift alerts | Benefit-risk evaluation uses real-world data collected under the continuous audit stream. |

## Operational Flow
1. Initial marketing submission includes a PCCP that references the monitoring plan (MedLog schema + sampling policy).
2. Post-market, the continuous MedLog stream (risk-based + outcome-linked sampling) generates the data needed to confirm that any executed modification stayed inside the authorized bounds.
3. When a new modification is contemplated, gate outputs become the content of an updated or supplemental PCCP section.
4. Human-oversight metrics (Feedback field) support residual-risk controls.

## Additional Alignment
- Special controls that require separate multi-site test sets and subgroup reporting are directly supported by stratified and external-cohort logging.
- ISO 14971 risk management is informed by the same event-level records that detect emerging hazards.
- For systems not regulated as devices, the same logging still provides the operational audit trail needed for internal quality and safety processes.

This mapping turns the MedLog audit layer into a practical generator of PCCP-ready evidence.
