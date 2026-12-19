# AI-Powered Voice of Customer Analytics

[繁體中文](README.zh-TW.md) · [100-case evaluation](docs/evaluation-v2.2-latest.md) · [Historical development tests](docs/model-evaluation.md)

**Banking customer intelligence | Microsoft Power Platform | Portfolio project**

> Transform unstructured customer complaints into evidence-supported service insights, so operations teams can identify recurring problems and decide which processes deserve further investigation.

Existing complaint categories describe what the customer is complaining about: an account closure, a transfer or a fee. The narrative often describes *how the service experience broke down*, including unclear explanations, repeated effort or an unfulfilled remedy. This project extracts those signals and links them back to the existing categories, enabling a process-improvement discussion supported by individual customer evidence.

## Business insights from 180 complaints

The interactive Power BI dashboard covers a selected sample from Wells Fargo, JPMorgan Chase and Bank of America.

| AI-assisted reporting indicator | Result |
|---|---:|
| Complaints in the reporting sample | 180 |
| Completed analyses | 172 (95.56%) |
| Cases with an identified primary service friction | 151/172 (87.79%) |
| Distinct identified primary friction types | 10 |
| Resolution failure among identified friction cases | 62/151 (41.06%) |
| Repeat contact mentioned | 87/172 (50.58%) |
| High urgency flagged | 17/172 (9.88%) |

**Investigate resolution follow-through.** Resolution failure was the largest primary friction category, and 40 of its 62 flagged cases also mentioned repeat contact. An operations team could sample the source narratives and check whether promised remedies, follow-ups and closure decisions align with case records.

**Find more specific opportunities within existing complaint categories.** Among the 86 account-management complaints with an identified primary friction, 36 were flagged for resolution failure, 12 for lack of transparency and 10 for operational error. Each points to a different review question: whether remedies were completed, explanations were clear or transaction records were correct.

**Target communication improvements.** Ten of the 13 complaints classified as inconsistent communication also mentioned repeat contact. Review the associated quotes and actual service records to determine whether conflicting answers are creating unnecessary customer effort.

These counts are AI-assisted descriptions of this complaint sample, not independently confirmed operational failures or population-level bank performance. Unknown contact history is not a confirmed negative.

## Four-page Power BI dashboard

### 1. Executive overview

Compare complaint volume over time, primary service friction, banking activity and customer-reported indicators by bank and date.

![Executive overview](assets/dashboard/page-1.webp)

### 2. Customer friction analysis

Use the process-stage-by-friction matrix and urgency or repeat-contact views to identify clusters worth investigating. The live report also supports drilling into individual case summaries and recommended review actions.

![Customer friction aggregate view](assets/dashboard/page-2.webp)

### 3. Beyond existing complaint categories

Cross-reference the original complaint issue with AI-assisted service friction to understand the underlying customer experience. The live report provides supporting narrative excerpts for checking the interpretation. Primary friction remains the basis for the headline counts.

![Original issue and primary service friction matrix](assets/dashboard/page-3.webp)

### 4. AI governance and operational risk

Track completion, refusals, output validation and review requirements separately. In this snapshot, eight cases were refused, 103 were pending review and no outputs were recorded as invalid.

![AI governance aggregate view](assets/dashboard/page-4.webp)

The images show the 180-case reporting snapshot before the last wording adjustments. Aggregate excerpts omit case IDs and individual narratives. The later 100-case evaluation below is a separate dataset, not a new analysis of the displayed dashboard sample.

## Solution architecture

```mermaid
flowchart LR
    A[Excel complaint batches] --> B[VoC 01 import]
    B --> C[SharePoint complaint records]
    C --> D[VoC 02 analysis]
    D --> E[AI-enriched ComplaintInsights]
    E --> F[Power BI]
    A --> G[VoC 03 / 03B evaluation]
    G --> H[EvaluationResults]
    D --> I[ProcessingErrors]
    G --> I
```

- **Power Automate:** batch ingestion, duplicate checks, controlled concurrency, validation and recoverable per-item error logging. A separate evaluation flow prevents repeated model comparisons from inflating complaint volume. VoC 02B is a separate production-analysis prototype.
- **AI Builder:** evidence-based extraction of 13 analytical fields, including process stage, primary and optional secondary service friction, repeat contact, unauthorized transaction, urgency, supporting quotes, potential process gaps and review suggestions.
- **SharePoint Lists:** store structured results, review status and errors. Model evaluation also records prompt version, model identifier, token usage and credits.
- **Power BI:** use original categories alongside AI-derived attributes, filter by context and trace trends back to complaint evidence.

A bank's actual case records and a human analyst remain necessary for operational conclusions.

## Classification reliability

A separate 100-case evaluation of v2.2-latest against AI-assisted, human-approved reference labels produced 94 valid analyses.

| Field | Exact matches | Agreement on completed cases |
|---|---:|---:|
| Process stage | 85/94 | 90.4% |
| Repeat contact | 90/94 | 95.7% |
| Unauthorized transaction | 89/94 | 94.7% |
| Urgency | 76/94 | 80.9% |
| Primary service friction | 61/94 | 64.9% |

Six invalid outputs are included as misses in end-to-end agreement (85%, 90%, 89%, 76% and 61% respectively). Primary friction is less reliable than the broader process and contact fields. Review source evidence before treating aggregated friction patterns as operational findings.

The benchmark predates the final F04 wording adjustment. Its full regression was deferred due to AI quota limits. See the [evaluation notes](docs/evaluation-v2.2-latest.md), [anonymized aggregate counts](evaluation/holdout-100/pairs.csv) and [reproducible metrics](evaluation/holdout-100/metrics.csv). Earlier V1/V2/V2.1 results remain available in the [historical development record](docs/model-evaluation.md).

## Project status

A working portfolio prototype with tested automation and an interactive dashboard. Production-scale throughput, measured time savings and realized business improvements have not been established. This repository documents the solution and contains anonymous aggregate evaluation data. The source complaints, personal or tenant identifiers, credentials, deployable cloud flows and local Power BI project files are excluded.

Data source: selected records from the [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/).

[Import controls](docs/import-controls.md) · [Historical quality checks](docs/quality.md)
