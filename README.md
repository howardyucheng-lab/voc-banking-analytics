# AI-Powered Voice of Customer Analytics | From Complaint Narratives to Operational Insights

[繁體中文](README.zh-TW.md) · [Model evaluation](docs/evaluation-v2.2-latest.md) · [Workflow tests](docs/model-evaluation.md)

**Customer insight · Banking operations analytics · Microsoft Power Platform**

## 1. Project Overview

This prototype extracts service information that existing complaint categories do not capture, converting unstructured narratives into structured, evidence-backed fields for comparison by process stage, service friction, repeat-contact mentions and urgency. It supports human-led investigation; it does not automate complaint decisions, confirm root causes or determine improvement priorities on its own.

In the 180-case demonstration dataset, analysis was completed for 172 selected complaints and a primary friction identified in 151; Resolution Failure was largest, with 62 cases. A separate 100-case benchmark produced 94 valid analyses. Agreement with AI-assisted, human-approved reference labels was 95.74% for repeat contact but 64.89% for primary friction, so friction rankings require analyst verification.

> **Evidence boundary:** The 180 cases are a historical snapshot from development, pilot and early evaluation batches (Dev01: 10; Dev02: 20; Pilot: 100; Eval: 50). The 100 benchmark cases are different complaints, and ComplaintIDs were checked offline with zero overlap. The benchmark was used during model iteration and selection, so it is not a fully independent blind test. The earlier dashboard was not regenerated with the evaluated v2.2-latest configuration, and benchmark reliability cannot be transferred directly to its results. No cost reduction, time saving, ROI or customer-satisfaction improvement has been verified.

## 2. My Role & Design Decisions

My role covered business analysis, Power Platform automation, Power BI reporting and model evaluation, using human-in-the-loop analysis: AI organises evidence; analysts decide whether issues are substantiated.

Key decisions were to:

- retain the original complaint category and add service friction as a separate analytical dimension;
- require verbatim evidence for AI judgements so analysts can trace each label back to the narrative;
- include F00, Insufficient Evidence, and Unknown values instead of forcing a classification;
- flag refusals, invalid outputs and higher-risk cases for human review;
- separate benchmark records from reporting data so prompt and model versions can be compared without overwriting earlier results; and
- report agreement among valid outputs and across all submitted cases, keeping invalid outputs visible.

## 3. Business Problem

Existing categories record the banking activity involved, but may not describe the service experience—unclear explanations, repeated steps or remedies that were not followed through.

| Illustrative narrative | Original category | AI-derived friction | Area to investigate |
|---|---|---|---|
| My account was closed and nobody explained why. | Closing an account | Lack of Transparency | Closure explanations |
| I had to submit the same documents again. | Closing an account | Repeated Customer Effort | Document requirements |
| The bank promised to return my remaining funds, but the payment never arrived. | Closing an account | Resolution Failure | Follow-through on promised remedies |

Similar categories can require different investigations; the friction layer enables comparison within and across activities.

## 4. Solution Architecture

```mermaid
flowchart TD
    A[CFPB complaints] --> B[Excel Online - RawComplaints]
    B --> C[Power Automate - batch and duplicate controls]
    C --> D[AI Builder - custom prompt and LLM]
    D --> E[Structured prediction]
    E --> F[Power Automate - validation and review flags]
    F --> G[SharePoint - ComplaintInsights]
    G --> H[Power Query and Power BI]
    B --> I[Separate model evaluation - VoC 03 / 03B]
    I --> J[Versioned AI Builder prompt]
    J --> K[SharePoint - EvaluationResults]
    K --> L[Offline reference-label comparison]
    C -. Exceptions .-> M[ProcessingErrors]
    F -. Exceptions .-> M
    I -. Exceptions .-> M
```

The solution comprises VoC 01 import, VoC 02 analysis, VoC 02B operational-analysis prototype, and VoC 03 / 03B evaluation.

| Stage | Implementation |
|---|---|
| Data ingestion | Excel Online stores complaint metadata and narratives; Power Automate reads selected batches. |
| Batch processing | Manual trigger, batch filters, TopCount, per-record iteration, duplicate checks and concurrency controls. |
| AI extraction | AI Builder sends each narrative to a custom LLM prompt with classification rules and a JSON schema. |
| Validation | Compose actions validate permitted values and consistency, then record status and review requirements. |
| Storage | SharePoint stores reporting results in ComplaintInsights, technical failures in ProcessingErrors and benchmark results in EvaluationResults. |
| Business intelligence | Power Query normalises recognised codes while retaining originals; Power BI provides measures, slicers, matrices and case evidence. |

## 5. AI-Powered Information Extraction

The custom prompt processes one narrative and returns 13 structured fields. The recorded v2.2-latest benchmark used GPT Chat Latest (`prod-gpt-6-chat`).

The prompt is designed to:

- distinguish the banking event from the service quality described by the customer;
- assess sentiment, urgency and repeat contact separately, preserving Unknown when evidence is insufficient;
- support judgements with contiguous verbatim excerpts of no more than 35 words; and
- avoid inventing internal root causes or authorising remedies.

Classify **Resolution Failure (F06)** only when the narrative identifies a specific corrective action, remedial commitment or complaint-handling effort, and explains how that effort failed. Both the attempted action or commitment and evidence that it did not resolve the problem are required.

| Code | Service friction | Code | Service friction |
|---|---|---|---|
| F01 | Processing Delay | F06 | Resolution Failure |
| F02 | Lack of Transparency | F07 | Operational Error |
| F03 | Inconsistent Communication | F08 | Digital Service Failure |
| F04 | Repeated Customer Effort | F09 | Unexpected Charges |
| F05 | Service Accessibility | F10 | Other Service Friction |

**F00, Insufficient Evidence,** is a separate abstention category. The model selects one primary friction and an optional secondary friction only when independently supported. Headline reporting uses primary friction. Some historical dashboard labels may be shorter than the prompt definitions.

<details>
<summary>Example: complaint narrative to structured JSON</summary>

Synthetic input:

> I called the bank twice to follow up. The bank confirmed it would refund the fee within five business days. Three weeks later I still have not received the refund.

Illustrative output, written manually rather than generated through a new model run:

```json
{
  "Summary": "The customer reports an approved fee refund that remains outstanding three weeks later despite follow-up calls.",
  "ProcessStage": "Dispute Resolution",
  "Sentiment": "Neutral",
  "PrimaryFriction": "F06",
  "SecondaryFriction": "None",
  "RepeatContact": "Yes",
  "UnauthorizedTransaction": "Unknown",
  "Urgency": "Medium",
  "FrictionEvidence": "The bank confirmed it would refund the fee within five business days. Three weeks later I still have not received the refund.",
  "SecondaryEvidence": "",
  "UrgencyEvidence": "Three weeks later I still have not received the refund.",
  "PotentialProcessGap": "The reported missed refund commitment may indicate a gap in tracking promised corrective actions.",
  "RecommendedAction": "Verify the refund approval, payment status and follow-up records for the promised deadline."
}
```

Resolution Failure captures the failed commitment; RepeatContact records follow-up separately. The model does not make a banking decision.

</details>

Repeat-contact and unauthorised-transaction measures are customer-reported mentions, not verified bank events. Unknown is not treated as a confirmed negative.


## 6. Business Insights & Dashboard

The 180 complaints were selected, not randomly sampled, and cannot represent each bank’s overall complaint mix.

| Measure | Result |
|---|---:|
| Total complaints | 180 |
| Completed analyses | 172 |
| AI analysis coverage | 172/180 (95.56%) |
| Primary friction identified | 151 |
| Friction identification rate | 151/172 (87.79%) |
| Friction categories identified | 10 |
| Resolution Failure | 62/151 (41.06%) |
| Repeat-contact mention rate | 87/172 (50.58%) |
| Unauthorised-transaction mention rate | 59/172 (34.30%) |
| High-urgency flag rate | 17/172 (9.88%) |
| Pending human review | 103/180 (57.22%) |

Coverage, identification rate and agreement are different measures, not interchangeable “accuracy”. Eight analyses were refused; 21 completed cases were F00, and 151 received F01–F10. F00 does not prove that no friction occurred.

### Executive Overview

![Executive overview](assets/dashboard/page-1.webp)

Resolution Failure (62) and Lack of Transparency (29) led. Analysts can scope investigations with these counts and process-stage filters, then verify narrative evidence against service records.

### Customer Friction Analysis

![Customer friction analysis](assets/dashboard/page-2.webp)

Repeat contact was mentioned in 40/62 Resolution Failure and 10/13 Inconsistent Communication cases, supporting investigation of remedial follow-through and explanation consistency. Processing Delay had 3/8 high-urgency flags (37.5%), versus 5/62 for Resolution Failure (8.1%); small categories require caution.

### Beyond Existing Complaint Categories

![Original complaint category and primary friction matrix](assets/dashboard/page-3.webp)

Among 86 identified-friction **Managing an account** complaints, 36 were Resolution Failure, 12 Lack of Transparency and 10 Operational Error—different experiences within one original category.

### AI Governance & Operational Risk

![AI governance and operational risk](assets/dashboard/page-4.webp)

Eight analyses were refused, 103/180 cases awaited review, and no invalid outputs were recorded. The 57.22% review rate is a material constraint; review time, value and automation benefit remain unmeasured.

Screenshots are de-identified excerpts from the earlier report. Findings are investigation leads, not confirmed bank failures, rankings or realised improvements.

## 7. Proposed Operating Model

The following human-in-the-loop process is a proposal for validation. It has **not been tested in a live enterprise operating environment**:

1. Review new complaints weekly or monthly by friction, repeat-contact mentions and urgency.
2. Sample higher-risk combinations first, including Resolution Failure with repeat contact, high urgency, refusals and invalid outputs.
3. Verify narrative evidence against service records and pass substantiated issues to the process owner.
4. Record confirmed issues, misclassifications and improvement actions.
5. Version human-confirmed labels for later regression testing.

Before adoption, measure review time, AI cost, latency and how often review changes decisions.

## 8. AI Reliability & Governance

### Workflow controls

| Control | Implementation |
|---|---|
| Duplicate prevention | Keys are checked before AI calls; evaluation keys combine ComplaintID, Batch and PromptVersion. Replays skip AI and preserve records. |
| Input and batch validation | Batch, version and counts are validated; invalid input terminates explicitly. Concurrency controls serialise processing. |
| Output validation | Fields, categories and consistency are checked; status, validation reasons and review flags are recorded. |
| Error handling | Catch scopes record case context, failed action, diagnostics and RunID; processing can continue after item failure, subject to log reconciliation. |
| Version and usage records | EvaluationResults stores version, model, tokens and Credits in a 27-field mapping. |

[Import controls](docs/import-controls.md) · [Quality checks](docs/quality.md) · [RT12–RT17](docs/model-evaluation.md#workflow-and-operational-checks). The complete test suite has not been repeated on the latest configuration.

### Separate 100-case benchmark

The evaluated v2.2-latest configuration produced 94 valid analyses, 6 invalid outputs and 0 refusals across 100 different complaints, using 667 recorded AI Builder Credits. Invalid outputs contained F00 as the secondary friction.

| Field | Matches | Agreement among valid outputs | Agreement across all 100 cases |
|---|---:|---:|---:|
| Process Stage | 85/94 | 90.43% | 85% |
| Repeat Contact | 90/94 | 95.74% | 90% |
| Unauthorised Transaction | 89/94 | 94.68% | 89% |
| Urgency | 76/94 | 80.85% | 76% |
| Primary Friction | 61/94 | 64.89% | 61% |

These are reference-label agreement figures, not independent verification or blind double annotation. Invalid outputs are non-matches in the all-case denominator. Because the benchmark informed iteration and selection, results may be optimistic.


**Why is primary-friction agreement lower?** The metric requires one exact primary label, although a complaint can contain several overlapping frictions and the secondary label receives no partial credit. Observed patterns include overrepresentation of Lack of Transparency (18 AI versus 9 reference cases), underrepresentation of Operational Error (14 versus 19), and equal Resolution Failure totals (10 each) with only six matching cases. Agreement also fell from 77.08% in Batch 1 to 52.17% in Batch 2. Because reference labels were AI-assisted and human-approved rather than blind double annotation, disagreement may reflect category-boundary or labelling ambiguity as well as model error. Without a published confusion matrix and case-level error review, these are plausible contributors, not proven root causes.

### Business-insight reliability

Offline analysis of the 94 valid cases, excluding F00 and renormalising substantive categories, produced:

- Spearman rank correlation: **0.786**
- Top-3 overlap: **2–3/3**, depending on tied ranks
- Top-5 overlap: **3/5**
- Total variation distance (TVD): **20.54%**

**1 − TVD is not business-analysis accuracy.** High-urgency precision was 38.46% (5/13) and recall 71.43% (5/7), based on seven reference High cases.

| Cross-batch stability | Batch 1 | Batch 2 |
|---|---:|---:|
| Valid outputs | 48/50 | 46/50 |
| Repeat Contact agreement | 95.83% | 95.65% |
| Primary Friction agreement | 77.08% | 52.17% |

Repeat contact was stable; primary-friction agreement varied materially. Benchmark bias should not be projected onto the earlier dashboard. Friction distributions, cross-field rates and ordering require verification.

The benchmark predates the final F04 refinement; complete regression remains outstanding because of AI quota limits.

[Evaluation methodology](docs/evaluation-v2.2-latest.md) · [Business-insight reliability](docs/evaluation-v2.2-latest.md#business-insight-reliability) · [Aggregate pairs](evaluation/holdout-100/pairs.csv) · [Metrics](evaluation/holdout-100/metrics.csv) · [Historical comparisons](docs/model-evaluation.md)

## 9. Limitations & Future Development

This portfolio prototype demonstrates evidence-backed operational exploration with human review, not validated autonomous complaint resolution or prioritisation.

Key limitations are:

- the 180 cases are selected, span different development batches and do not represent the three banks’ overall complaint populations;
- primary-friction agreement is 64.89%, with substantial variation between benchmark batches;
- 103 of 180 dashboard cases await human review, and review burden and value are unmeasured;
- the benchmark informed model iteration and selection and used AI-assisted, human-approved reference labels;
- the latest F04 refinement has not completed a full regression benchmark;
- operational-scale throughput, labour savings, ROI and customer-satisfaction effects are unmeasured; and
- internal bank use would require additional personal-data masking, access control, retention, model-change approval and audit controls.

Future work should complete regression testing, expand human-confirmed labels, measure review time and unit cost, and validate the operating model before wider deployment.

The repository contains design documentation, de-identified dashboard excerpts and aggregate evaluation data, excluding narratives, case IDs, tenant settings, credentials, deployable flows and local Power BI files.

Data source: selected records from the [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/).
