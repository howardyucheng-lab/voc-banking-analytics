# AI-Powered Voice of Customer Analytics

[繁體中文](README.zh-TW.md) · [Model evaluation](docs/evaluation-v2.2-latest.md) · [Workflow tests](docs/model-evaluation.md)

**Customer intelligence · Banking operations · Microsoft Power Platform**

An end-to-end AI-assisted solution that transforms unstructured banking complaints into evidence-supported business insights, helping operations teams identify recurring service problems and prioritize process improvement opportunities.

| Reporting sample | AI-enriched insights | Separate model evaluation |
|---|---|---|
| 180 complaints across three major US banks | 151 cases with identified primary service friction across 10 types | 90.4% process-stage and 95.7% repeat-contact agreement on 94 valid outputs from 100 cases |

The reporting and evaluation samples are separate. These are prototype analysis results, not measured improvements at the banks.

## 1. Business problem

Existing complaint categories record what customers complain about. Narratives often also describe how the service was experienced: confusing explanations, repeated steps or unfulfilled commitments. These details may be absent from structured complaint forms.

| Illustrative customer narrative | Original complaint category | AI-assisted service friction | Operational review |
|---|---|---|---|
| My account was closed and nobody explained why. | Closing an account | Lack of Transparency | Closure explanations |
| I had to submit the same documents again. | Closing an account | Repeated Customer Effort | Document requirements |
| The bank promised to return my remaining funds, but the payment never arrived. | Closing an account | Resolution Failure | Follow-through on promised remedies |

*Fictional examples.*

AI enriches existing categories with additional dimensions derived from customer narratives. Operations teams can compare different service problems within one banking activity, identify shared patterns across activities, and trace them back to individual customer evidence without manually coding every analytical field.

## 2. End-to-end solution architecture

```mermaid
flowchart TD
    A[CFPB complaints] --> B[Excel Online - RawComplaints]
    B --> C[Power Automate - batch and duplicate controls]
    C --> D[AI Builder - custom prompt and LLM]
    D --> E[Structured prediction]
    E --> F[Power Automate - validation and review flags]
    F --> G[SharePoint - ComplaintInsights]
    G --> H[Power Query and Power BI]
    B --> I[Separate evaluation - VoC 03 / 03B]
    I --> J[Versioned AI Builder prompt]
    J --> K[SharePoint - EvaluationResults]
    K --> L[Offline reference-label comparison]
    C -. failures .-> M[ProcessingErrors]
    F -. failures .-> M
    I -. failures .-> M
```

The diagram shows the logical pipeline (VoC 01 import, VoC 02 analysis, separate VoC 02B production-analysis prototype, and VoC 03 / 03B evaluation). The workflows evolved during development; the initial import flow also included analysis.

| Stage | Implementation |
|---|---|
| Data ingestion | Excel Online stores original complaint ID, bank, date, product, issue, sub-issue and narrative. Power Automate reads the selected batch via List rows present in a table. |
| Batch processing | Manual trigger, batch filters, TopCount, per-record iteration, duplicate checks and concurrency controls. |
| AI extraction | AI Builder's Run a prompt action passes each complaint narrative to a custom LLM prompt with classification rules and a structured JSON schema. |
| Validation | Compose actions read the prediction's structured output, validate allowed values and consistency, and record completion, refusal or invalid output and review requirements. |
| Storage | SharePoint Create item maps analysis results and source references into ComplaintInsights. ProcessingErrors records technical failures; EvaluationResults isolates model comparisons. |
| Business intelligence | Power Query normalizes recognized friction codes while retaining the original values. Power BI uses the complaint fact table, DAX measures, slicers, matrices and individual case evidence for analysis. |

## 3. AI-powered information extraction

### Evidence-based prompt design

The AI Builder custom prompt receives one narrative and returns 13 structured fields. Prompt versions refine business rules; the recorded v2.2-latest benchmark used GPT Chat Latest (`prod-gpt-6-chat`).

- Distinguish the banking event from the reported service quality. A denied claim or adverse outcome alone does not establish service failure.
- Assess sentiment, urgency and repeat contact independently; preserve Unknown when information is insufficient.
- Require a specific corrective effort and evidence of its failure for F06.
- Extract continuous, verbatim supporting quotes (up to 35 words). Do not invent internal root causes or authorize remedies.

### Service friction taxonomy

| Code | Friction | Code | Friction |
|---|---|---|---|
| F01 | Processing Delay | F06 | Resolution Failure |
| F02 | Lack of Transparency | F07 | Operational Error |
| F03 | Inconsistent Communication | F08 | Digital Service Failure |
| F04 | Repeated Customer Effort | F09 | Unexpected Charges |
| F05 | Service Accessibility | F10 | Other Service Friction |

**F00 — Insufficient Evidence** is a separate abstention category. The model selects one primary issue and an optional, separately supported secondary issue; headline reporting measures use primary friction. Historical dashboard labels may be shorter than the prompt definitions.

### Example: narrative to structured JSON

Synthetic input:

> I called the bank twice to follow up. The bank confirmed it would refund the fee within five business days. Three weeks later I still have not received the refund.

Illustrative output (handwritten, not a new model run):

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

F06 captures the central unfulfilled commitment; RepeatContact records the customer's follow-up effort separately. Evidence and suggested review actions help an analyst check the interpretation. The model does not make a banking decision.

For example, Power BI calculates the repeat-contact mention rate using DAX:

```dax
Repeat Contact Rate =
DIVIDE([Repeat Contact Complaints], [AI Completed Complaints])
```

The numerator counts completed cases with RepeatContact = Yes; the denominator counts completed analyses. Unknown is not treated as a confirmed negative contact history.

## 4. Business intelligence — operational insights from 180 complaints

Selected complaints from Wells Fargo, JPMorgan Chase and Bank of America:

| AI-assisted reporting indicator | Observed result |
|---|---:|
| Total complaints | 180 |
| Completed analyses | 172 (95.56%) |
| Identified primary friction | 151/172 (87.79%) |
| Distinct identified friction types | 10 |
| Resolution failure share among identified friction cases | 62/151 (41.06%) |
| Repeat contact mentioned | 87/172 (50.58%) |
| Unauthorized transaction mentioned | 59/172 (34.30%) |
| High urgency flagged | 17/172 (9.88%) |

**Why 151 out of 180?** Eight analyses were refused. Of 172 completed analyses, 21 were assigned F00 because the model found insufficient evidence of a specific service friction. The remaining 151 received one of the ten substantive codes (F01–F10). Thus 87.79% is the identification share among completed cases, not accuracy or recall. F00 does not prove that no friction occurred; the model can miss supported problems.

### 1. Executive Overview — prioritize investigation

![Executive overview](assets/dashboard/page-1.webp)

Resolution failure (62 cases) and lack of transparency (29) were the leading primary frictions. Operations teams could use these counts and process-stage filters to shortlist problems, then compare source evidence with case records before allocating improvement resources.

### 2. Customer Friction Analysis — understand customer effort and urgency

![Customer friction aggregate view](assets/dashboard/page-2.webp)

Of the 62 resolution-failure flags, 40 mentioned repeat contact; 10 of 13 inconsistent-communication flags also mentioned repeated contact. This supports investigating remedial follow-through and the consistency of service answers. Processing delay had 3 high-urgency flags among 8 cases (37.5%), while resolution failure had 5 among 62 (8.1%): urgency concentration and absolute case volume suggest different investigation priorities. Small categories require caution.

### 3. Beyond Existing Complaint Categories — discover additional insight

![Original issue and primary service friction matrix](assets/dashboard/page-3.webp)

Among 86 identified-friction complaints under **Managing an account**, 36 were flagged for resolution failure, 12 for lack of transparency and 10 for operational error. Cross-analysis exposes distinct service experiences hidden within one original issue. Analysts can examine the filtered case details and narrative evidence to investigate follow-up, communication and processing records separately.

### 4. AI Governance & Operational Risk — monitor analytical coverage

![AI governance aggregate view](assets/dashboard/page-4.webp)

The report tracks completion, refusals, validation and review requirements. Eight analyses were refused, 103 of 180 were pending review, and no invalid outputs were recorded in this snapshot. These figures support review-capacity planning and exception investigation.

Screenshots are anonymized aggregate excerpts of the earlier report before the final wording adjustments. All insights are AI-assisted leads based on customer-reported experiences in a selected sample, not confirmed bank failures, bank-quality rankings or measured service improvements.

## 5. Workflow automation and reliability controls

| Control | Implementation |
|---|---|
| Duplicate prevention | Pre-AI lookup; evaluation key = ComplaintID + Batch + PromptVersion. Replay of an existing key skipped AI and preserved the original record. |
| Input and batch validation | Validate batch/version/count and returned row count in the evaluation flow; terminate invalid input explicitly. Concurrency controls serialize configured processing. |
| Output checks | Read `predictionOutput.structuredOutput`; validate required fields, code ranges and consistency. Track Completed, AIRefusal, InvalidOutput, validation reasons and review flags. |
| Error handling | Catch scope records complaint context, failed action, diagnostic details and RunID, allowing a tested loop to continue after an item fails. Reconcile error logs even when the overall run succeeds. |
| Evaluation observability | Store separate prompt-version results, model name, prompt/completion tokens and AI/Copilot credits in the 27-field evaluation mapping. |

[Historical import controls](docs/import-controls.md) · [Quality checks](docs/quality.md) · [RT12–RT17](docs/model-evaluation.md#workflow-and-operational-checks). The full test suite has not been repeated on the latest configuration.

## 6. AI evaluation

A separate v2.2-latest evaluation compared 100 Holdout complaints to AI-assisted, human-approved reference labels. It returned 94 valid analyses, 6 invalid outputs and no refusals, using 667 AI Builder credits.

| Field | Correct / completed | Agreement on completed | Agreement on all 100 |
|---|---:|---:|---:|
| Process stage | 85/94 | 90.4% | 85% |
| Repeat contact | 90/94 | 95.7% | 90% |
| Unauthorized transaction | 89/94 | 94.7% | 89% |
| Urgency | 76/94 | 80.9% | 76% |
| Primary service friction | 61/94 | 64.9% | 61% |

Primary friction requires particular caution in interpreting aggregate patterns. These are reference-label agreement results, not independent verification or blind double-annotation. Urgency agreement does not establish safe automated triage. Invalid outputs count as misses in the all-case denominator.

The benchmark predates the final F04 wording adjustment; a full regression was deferred due to AI quota limits. The earlier 180-case report was not regenerated with this model.

Recalculate from anonymous aggregate counts (Python 3.9+):

```sh
python evaluation/holdout-100/score.py
```

[Evaluation methodology](docs/evaluation-v2.2-latest.md) · [Aggregate counts](evaluation/holdout-100/pairs.csv) · [Metrics](evaluation/holdout-100/metrics.csv) · [Historical comparisons](docs/model-evaluation.md)

## 7. Project status and boundaries

A working portfolio prototype combining business analysis, LLM-based information extraction, low-code automation, data modeling and AI quality evaluation. Production-scale throughput, labor savings and realized ROI are unmeasured. The production-analysis prototype encountered AI quota limits. Copilot Studio agent integration remains a possible future extension, not an implemented feature.

The repository includes design documentation, dashboard excerpts and reproducible aggregate evaluation data. It excludes individual complaint narratives, case IDs, tenant settings, credentials, deployable cloud flows and local Power BI project files.

Data source: selected records from the [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/).
