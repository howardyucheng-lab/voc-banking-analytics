# How reliable are the service themes?

[Overview](../README.md) · [繁體中文](../README.zh-TW.md) · [Results](../evaluation/comparison/results.csv)

## Decision

Use the prototype to find complaints worth reading. Keep a human analyst responsible for interpreting the pattern. In the 46 cases all versions completed, V2.1 flagged 15 possible resolution failures. Under rule B, six matched, nine had a different primary issue and one reference case was missed. Using the raw flag count as a failure rate would more than double the reference share (32.61% vs 15.22%). Neither number measures verified bank performance.

### Why the definition matters

A customer can dispute an outcome even when the bank explains it. Under B, a denied claim alone is insufficient for F06. Look for an explicit promise that fell through, a problem that returned after correction or a complaint response that left the central issue unaddressed. Select the most central supported problem. Keep a secondary code only for a separate observation.

| Illustrative narrative, paraphrased | Interpretation |
|---|---|
| The bank explained its denial and the customer disagreed. | F00 if the account gives no further evidence of a service problem |
| Staff promised to credit a refund by an agreed date. The customer reports no credit after the deadline. | F06, check the promised remedy and actual posting history |
| A clerk selected the wrong tax setting. The same deduction recurred after correction. | F07 for the original processing error and F06 for the failed remedy |

An AI-assisted review after inspecting model outputs changed 11 primary and four secondary labels across 50 records. Nine of the primary changes affected the matched 46. The original labels and B remain separate. B is a sensitivity analysis, subject to hindsight bias.

| Reference | Prompt | Correct | Accuracy | Macro F1 | F06 TP / FP / FN |
|---|---|---:|---:|---:|---:|
| Original | V1 | 26 | 56.52% | 40.54% | 7 / 11 / 1 |
| Original | V2 | 24 | 52.17% | 37.82% | 1 / 4 / 7 |
| Original | V2.1 | 22 | 47.83% | 39.78% | 2 / 13 / 6 |
| B | V1 | 27 | 58.70% | 46.21% | 7 / 11 / 0 |
| B | V2 | 30 | 65.22% | 49.92% | 3 / 2 / 4 |
| B | V2.1 | 31 | 67.39% | 53.86% | 6 / 9 / 1 |

V2.1 caught three additional F06 cases over V2 under B, at the cost of seven additional false positives. Four V2.1 false positives were service accessibility cases. Analysts should check whether customers struggled to reach assistance before concluding that a remedy failed.

## Reproduce the classification tables

Run from the repository root with Python 3.9+ and the standard library.

```sh
python evaluation/comparison/score.py > /tmp/voc-results.csv
diff -u evaluation/comparison/results.csv /tmp/voc-results.csv
```

[Aggregate pairs](../evaluation/comparison/pairs.csv) store reference and predicted labels with counts for each field. Macro F1 averages class F1 over the union of observed reference and predicted labels per task and version. The class sets can differ. TP, FP and FN use F06 as the positive primary class. The original [V1 scoring script](../evaluation/score.py) uses all 49 V1 completions, so it answers a different question.

## Workflow and operational checks

The separate **VoC 03 – Model Evaluation** flow reads a selected Excel batch. Its inputs are batch, prompt version and a positive integer count. Limits are 50 for Eval or Challenge and 150 for Holdout. The flow checks the returned row count, processes rows sequentially and looks up the complaint ID, batch and version together before calling AI. A repeat run skips an existing key, including a prior invalid result. Review exceptions separately before comparing runs.

Each version returns a prediction object. The flow reads the 13 analysis fields from structuredOutput and captures the model name, prompt and completion tokens, AI Builder credits and Copilot credits from the parent object. EvaluationResults holds 27 mapped fields. ProcessingErrors holds technical failures. Check the error log even when a run succeeds.

| Test | Observed outcome in development |
|---|---|
| RT12 / RT13 | A new V2 key wrote one row. Replaying it made zero additional AI calls and preserved the original row. |
| RT14 | V1 wrote a separate record for the same complaint. |
| RT15 | Invalid version, batch and zero count initially ended with a successful status. Retests after adding explicit termination returned InvalidEvaluationInputs before Excel or AI ran. |
| RT16 | In a test copy, a malformed key produced one error log. The loop continued to the second item. AI calls were blocked for this test. |
| RT17 | Five V2 inputs included one existing key. Four new rows consumed 33 AI Builder credits. |

These are historical test observations. The full suite has yet to be repeated against the final three-version configuration.

| Eval snapshot | Completed | Refused | Invalid | Flagged for review | AI Builder credits |
|---|---:|---:|---:|---:|---:|
| V1 | 49 | 1 | 0 | 31 | Unavailable |
| V2 | 49 | 1 | 0 | 27 | 450 |
| V2.1 | 48 | 1 | 1 | 31 | 475 |

Each row covers the same 50 IDs. V1 uses the historical analysis export. V2.1 includes a first invalid output costing nine credits and a subsequent 49-record addition costing 466 credits. These are usage units. No labor savings or financial return have been measured. The aggregate scoring files cannot reconstruct run costs, routing or cross-field counts.

## Next validation

Freeze the definitions before scoring fresh cases. Independently label the planned 150-case holdout, test difficult narratives separately and check whether the leading themes and category shares agree. Verify quotations against the source. A proposed V3 would capture customer-reported resolution status separately from service friction. It has no measured results yet.

## Field guide

| Code | Service friction | 中文 |
|---|---|---|
| F00 | Insufficient evidence | 證據不足 |
| F01 | Processing delay | 處理延遲 |
| F02 | Lack of transparency | 資訊不透明 |
| F03 | Inconsistent communication | 說法不一致 |
| F04 | Repeated customer effort | 客戶需反覆處理 |
| F05 | Service accessibility | 難以取得協助 |
| F06 | Resolution failure | 補救未落實 |
| F07 | Operational error | 作業錯誤 |
| F08 | Digital service failure | 數位服務故障 |
| F09 | Unexpected charges | 非預期費用 |
| F10 | Other service friction | 其他服務痛點 |

The seven classification fields are ProcessStage, Sentiment, PrimaryFriction, SecondaryFriction, RepeatContact, UnauthorizedTransaction and Urgency. Summary, FrictionEvidence, SecondaryEvidence, UrgencyEvidence, PotentialProcessGap and RecommendedAction provide context for review. Unknown preserves missing information. None indicates no separate secondary issue. F00 requires None as the secondary label.
