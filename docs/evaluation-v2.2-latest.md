# V2.2-Latest | 100-case evaluation

[English overview](../README.md) · [中文](../README.zh-TW.md) · [Historical V2.1 evaluation](model-evaluation.md)

## Scope and reference labels

Two 50-case Holdout batches were compared by ComplaintID with the corresponding v2.2-latest results. The reference labels were AI-assisted and approved by a human reviewer. They are reference judgments of narrative interpretation, not verified bank outcomes or independently double-annotated ground truth. The model and prompt were selected during iterative development. This is a descriptive benchmark rather than a blind independent validation.

All 100 unique complaint keys matched exactly once. The recorded model was `prod-gpt-6-chat`. The output schema has 13 analytical fields, with a primary friction and an optional separate secondary friction. This release retains that schema and reports single-field agreement; experimental multi-label scoring is excluded.

## Results

| Outcome | Count |
|---|---:|
| Attempted | 100 |
| Completed and valid | 94 |
| Invalid output | 6 |
| Refusal | 0 |
| AI Builder credits (recorded usage) | 667 |
| Copilot credits (recorded usage) | 0 |

The six invalid results had an invalid secondary friction code (F00 in the secondary field). All 100 are retained in the end-to-end denominator; no invalid result is counted as a correct classification.

| Field | Correct / completed | Agreement on completed | End-to-end agreement |
|---|---:|---:|---:|
| Process stage | 85/94 | 90.43% | 85% |
| Repeat contact | 90/94 | 95.74% | 90% |
| Unauthorized transaction | 89/94 | 94.68% | 89% |
| Urgency | 76/94 | 80.85% | 76% |
| Primary service friction | 61/94 | 64.89% | 61% |

Process stage groups the banking activity described in the complaint. Repeat contact detects narrative evidence of repeated customer-initiated contact. Unauthorized transaction is a customer-reported signal, not a finding of fraud. Agreement for primary friction remains substantially lower than for process stage, so friction counts are best used as exploratory leads and reviewed against source text. Overall urgency agreement does not establish high-urgency recall or safety for automated triage.

## Recalculate the published metrics

From the repository root, run Python 3.9+ (standard library only).

```sh
python evaluation/holdout-100/score.py
```

Compare stdout with [metrics.csv](../evaluation/holdout-100/metrics.csv). [pairs.csv](../evaluation/holdout-100/pairs.csv) contains aggregated reference/prediction counts for each field over the 94 completed cases. The counts permit exact agreement and class-level analysis, but cannot reconstruct individual cases, cross-field decisions, quotation fidelity or real service outcomes. Completion and usage counts come from the evaluation export.

## Operational acceptance and remaining limitations

- The earlier development suite verified duplicate skipping, separate prompt-version keys, rejection of invalid input, and per-item error logging and continuation. See the [historical test record](model-evaluation.md). These are not results of a full regression of the latest production configuration.
- In the separate production-analysis prototype (VoC 02B), the user reported one successful Scale case and a duplicate skipped on replay. A subsequent ten-case run skipped the existing case and logged nine quota-related failures. This does not establish production-scale throughput or completion.
- After the recorded benchmark, the user refined F04 to distinguish repeated customer effort from repeated bank-initiated contact. Prompt-level checks were reported, but a fresh full benchmark of that revision has not been completed because of AI quota limits. The table refers only to the recorded v2.2-latest export, not the later revision.
- The four-page dashboard is a separate, earlier 180-complaint snapshot. Its counts are not a scoring dataset for this 100-case benchmark. Neither snapshot establishes population-level bank performance, realized labor savings, or ROI.

The prototype is suitable for a portfolio demonstration of evidence-supported customer intelligence and operational exploration, with human review. It is not a validated autonomous complaint resolution or case-prioritization system.
