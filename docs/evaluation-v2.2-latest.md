# V2.2-Latest | Separate 100-Case Benchmark

[English overview](../README.md) · [中文](../README.zh-TW.md) · [Historical V2.1 evaluation](model-evaluation.md)

## Scope and reference labels

Two 50-case benchmark batches were compared by ComplaintID with the corresponding v2.2-latest results. The reference labels were AI-assisted and approved by a human reviewer. They are reference judgments of narrative interpretation, not verified bank outcomes or independently double-annotated ground truth. The benchmark was used during model iteration and selection. It is a descriptive benchmark, not a fully independent blind test.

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


### Why primary-friction agreement is lower

The 64.89% result should not be interpreted as a single, proven failure mode. Several measurement and classification factors plausibly contribute:

- **Forced single-label choice:** each case receives one primary friction, although narratives can contain several overlapping service problems. The reported metric gives no partial credit when a plausible issue is selected as secondary rather than primary; experimental multi-label scoring is excluded.
- **Overlapping category boundaries:** Lack of Transparency was overrepresented (18 AI cases versus 9 reference cases, in both batches), while Operational Error was underrepresented (14 versus 19). Resolution Failure totals were equal at 10 each, but only six cases matched, showing that similar aggregate counts can conceal case-level disagreement.
- **Reference-label ambiguity:** labels were AI-assisted and human-approved, not blind double annotation or verified bank outcomes. Disagreement may therefore reflect taxonomy or labelling ambiguity as well as model error.
- **Batch instability and small groups:** primary-friction agreement fell from 77.08% (37/48) in Batch 1 to 52.17% (24/46) in Batch 2. The available aggregate documentation does not establish whether case mix, narrative complexity or category prevalence explains the difference, and several friction groups are small.

A published confusion matrix and case-level error review would be required to identify the dominant confusion pairs and distinguish model errors from label-boundary disagreements. Until then, these are evidence-supported hypotheses, not established root causes.

## Business insight reliability

An offline analysis of the same 94 valid, ComplaintID-matched results tested whether aggregate insights remain useful despite 64.89% primary-friction agreement. No new model calls were made.

| Metric | All codes (F00–F10) | Substantive friction (F01–F10) |
|---|---:|---:|
| Top-3 overlap | 2/3 | 2–3/3 |
| Top-5 overlap | 4/5 | 3/5 |
| Spearman rank correlation | 0.840 | 0.786 |
| Total variation distance (TVD) | 15.96% | 20.54% |

F00 is insufficient evidence, not confirmed absence of a problem. For substantive TVD, distributions are normalized separately over 71 reference and 72 AI substantive labels. Spearman uses average ranks for ties across the fixed taxonomy. Top-k uses positive-count categories; where the kth position is tied, the overlap range covers all permissible selections. TVD measures distribution distance, not classification accuracy or business effectiveness.

| Friction code | Reference count | AI count | Reference repeat Yes | AI repeat Yes | Reference High urgency | AI High urgency |
|---|---:|---:|---:|---:|---:|---:|
| F00 | 23 | 22 | 5 | 5 | 2 | 0 |
| F01 | 2 | 2 | 0 | 0 | 0 | 0 |
| F02 | 9 | 18 | 8 | 10 | 1 | 5 |
| F03 | 6 | 10 | 4 | 8 | 1 | 2 |
| F04 | 6 | 6 | 5 | 5 | 0 | 1 |
| F05 | 8 | 4 | 5 | 2 | 0 | 0 |
| F06 | 10 | 10 | 8 | 7 | 1 | 2 |
| F07 | 19 | 14 | 10 | 7 | 2 | 1 |
| F08 | 0 | 2 | 0 | 2 | 0 | 1 |
| F09 | 4 | 1 | 2 | 0 | 0 | 1 |
| F10 | 7 | 5 | 2 | 1 | 0 | 0 |
| **Total** | **94** | **94** | **49** | **47** | **7** | **13** |

Each cross-field count comes from the original paired case-level export, not inferred from the published marginal pairs. Reference counts use reference friction and reference repeat/urgency labels; AI counts use their AI counterparts. Unknown is not confirmed negative.

| Metric | Batch 1 | Batch 2 |
|---|---:|---:|
| Valid outputs | 48/50 | 46/50 |
| Primary friction agreement | 37/48 (77.08%) | 24/46 (52.17%) |
| Substantive friction Top-3 overlap | 2/3 | 2/3 |
| Substantive friction Spearman | 0.599 | 0.733 |
| Substantive friction TVD | 22.19% | 26.13% |
| Repeat contact agreement | 46/48 (95.83%) | 44/46 (95.65%) |
| High urgency, reference / AI | 4 / 5 | 3 / 8 |

The reference top three substantive frictions were F07, F06 and F02; AI ranked F02 first, F07 second, and F03/F06 tied for third. F02 was overrepresented in both batches (reference 2/7, AI 5/13, first/second batch); F07 was underrepresented (10/9 vs 7/7). Equal F06 counts (10 each) conceal only six matching F06 cases. Repeat-contact mentions were close overall (49 vs 47), but only 29 of the 49 reference Yes cases matched both repeat contact and primary friction. For High urgency, 5 of 13 flags matched reference High (precision 38.46%), and 5 of 7 reference High cases were identified (recall 71.43%). With seven reference High cases and small per-friction groups, these are descriptive results only.

**Operational interpretation:** the AI can help shortlist investigation themes and identify repeated contact. Category-level volumes, cross-field rates and the ordering of operational priorities require verification against source narratives. Neither high rank correlation nor similar totals demonstrate reliable automated prioritization. The six invalid results remain excluded from the matched comparison; coverage is 94%. The reference labeling was AI-assisted and human-approved; generalization and realized business outcomes remain unmeasured.

The existing 180-case dashboard export was also matched against the 100 benchmark IDs: 180 unique reporting IDs, 100 unique benchmark IDs and zero overlap. The reporting export has no PromptVersion column, so exact historical per-case versions cannot be reconstructed from that export alone. It remains a separate development/pilot/early-evaluation snapshot rather than a validated output of v2.2-latest. The published aggregate pairs can reproduce individual-field distributions and agreement, but do not independently reconstruct the case-level cross-field or batch results above.

### 繁體中文摘要

這次離線分析以同一批 94 筆有效結果比較 AI 與 AI 輔助、經人工核可的參考標籤。排除 F00 並重新正規化後，Spearman 排名相關係數為 0.786、Top-3 重合 2–3/3、Top-5 重合 3/5、TVD 為 20.54%；1 − TVD 不是商業分析準確率。重複聯繫一致率在兩批均約 96%，主要痛點一致率則由 77.08% 降至 52.17%。High Urgency Precision 為 38.46%、Recall 為 71.43%，但參考標籤中的 High 僅 7 筆。100 筆評估曾用於模型迭代與選擇，不是完全獨立盲測；兩組樣本客訴編號無重複，早期 Dashboard 未以受評估配置重新分析。未重新呼叫 AI Builder，未新增 Credits。

## Recalculate the published metrics

From the repository root, run Python 3.9+ (standard library only). The legacy `holdout-100` directory name is retained for link stability; the sample is described as a benchmark because it informed model iteration and selection.

```sh
python evaluation/holdout-100/score.py
```

Compare stdout with [metrics.csv](../evaluation/holdout-100/metrics.csv). [pairs.csv](../evaluation/holdout-100/pairs.csv) contains aggregated reference/prediction counts for each field over the 94 completed cases. The counts permit exact agreement and class-level analysis, but cannot reconstruct individual cases, cross-field decisions, quotation fidelity or real service outcomes. Completion and usage counts come from the evaluation export.

## Operational acceptance and remaining limitations

- The earlier development suite verified duplicate skipping, separate prompt-version keys, rejection of invalid input, and per-item error logging and continuation. See the [historical test record](model-evaluation.md). These are not results of a full regression of the latest configured workflow.
- In the separate operational-analysis prototype (VoC 02B), the user reported one successful Scale case and a duplicate skipped on replay. A subsequent ten-case run skipped the existing case and logged nine quota-related failures. This does not establish operational-scale throughput or completion.
- After the recorded benchmark, the user refined F04 to distinguish repeated customer effort from repeated bank-initiated contact. Prompt-level checks were reported, but a fresh full benchmark of that revision has not been completed because of AI quota limits. The table refers only to the recorded v2.2-latest export, not the later revision.
- The four-page dashboard is a separate, earlier 180-complaint snapshot. Its counts are not a scoring dataset for this 100-case benchmark. Neither snapshot establishes population-level bank performance, realized labor savings, or ROI.

The prototype is suitable for a portfolio demonstration of evidence-supported customer intelligence and operational exploration, with human review. It is not a validated autonomous complaint resolution or case-prioritization system.
