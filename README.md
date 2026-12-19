# AI-Powered Voice of Customer Analytics

[繁體中文](README.zh-TW.md) · [Evaluation methodology](docs/evaluation-v2.2-latest.md) · [Historical workflow tests](docs/model-evaluation.md)

**Customer intelligence · Banking operations · Microsoft Power Platform**

An end-to-end AI-assisted analytics solution that transforms unstructured banking complaints into structured, evidence-supported insights. It enables customer experience and operations teams to identify recurring service problems, investigate where customer effort accumulates, and prioritize process improvement opportunities.

| Reporting sample | AI-enriched insights | Separate model evaluation |
|---|---|---|
| 180 complaints across three major US banks | 151 cases with identified primary friction across 10 types | 90.4% process-stage and 95.7% repeat-contact agreement on 94 valid outputs from 100 cases |

The reporting sample and evaluation cohort are separate. The results describe a working portfolio prototype, not measured improvements at the banks.

## 1. Business problem — what existing complaint categories miss

A bank can already capture product, issue and sub-issue through complaint forms or case-management systems. These categories tell teams what the customer is complaining about. They do not necessarily record how the customer experienced the service, which steps created additional effort, whether a promised correction was delivered, or what makes the situation urgent.

For example, three customers could submit the same original complaint category:

| Illustrative customer narrative | Existing issue | AI-enriched service friction | Potential operational review |
|---|---|---|---|
| My account was closed and nobody explained why. | Closing an account | Lack of Transparency | Clarity of closure explanations |
| I called several times and had to submit the same documents again. | Closing an account | Repeated Customer Effort | Repeated information and document requests |
| The bank promised to return the remaining funds, but the payment never arrived. | Closing an account | Resolution Failure | Follow-through on promised remedies |

These are fictional examples, not verified customer records.

The solution adds a customer-experience dimension to the existing categories, using details that customers have already written. An analyst can compare service problems within the same banking activity, group similar experiences across categories, and trace the resulting signals back to the narrative. This turns complaint text into a dataset that supports investigation and prioritization without requiring a separate manual coding exercise for every analytical field.

## 2. End-to-end solution architecture

The project uses Microsoft Power Platform for the operational pipeline: Power Automate orchestrates processing, AI Builder runs the language model, SharePoint Lists stores results, and Power BI provides interactive analysis.

```mermaid
flowchart TD
    A[CFPB complaint records] --> B[Excel Online - RawComplaints]
    B --> C[Power Automate - batch and duplicate controls]
    C --> D[AI Builder - custom prompt and LLM]
    D --> E[Structured prediction and metadata]
    E --> F[Power Automate - validation and review flags]
    F --> G[SharePoint - ComplaintInsights]
    G --> H[Power Query and Power BI]
    B --> I[Separate evaluation flow - VoC 03 / 03B]
    I --> J[Versioned AI Builder prompt]
    J --> K[SharePoint - EvaluationResults]
    K --> L[Offline reference-label comparison]
    C -. failures .-> M[ProcessingErrors]
    F -. failures .-> M
    I -. failures .-> M
```

This is a logical view of the pipeline. The workflows evolved during development: VoC 01 handles complaint import, VoC 02 handles AI analysis, VoC 02B is a separate production-analysis prototype, and VoC 03 / 03B provide isolated model evaluation and Holdout validation. The initial import pipeline also included analysis. The existing dashboard uses the earlier ComplaintInsights reporting snapshot.

### Implementation from source data to report

| Step | Implementation | Output / business purpose |
|---|---|---|
| 1. Ingest source records | Store selected CFPB complaints in an Excel Online table (`RawComplaints`), retaining ComplaintID, batch, company, received date, product, issue, sub-issue and narrative. Power Automate reads the selected batch with List rows present in a table. | Preserves source categories and narrative context. |
| 2. Control the batch | Use a manual trigger, batch filters, TopCount and per-record iteration; check existing complaint keys and control concurrency. | Avoids unnecessary repeated processing and duplicate reporting. |
| 3. Apply AI | Pass the complaint narrative as dynamic content to AI Builder's Run a prompt action. The custom prompt defines the task, taxonomy, evidence rules and JSON output schema. | Converts text into 13 analytical fields. No custom LLM training is required. |
| 4. Validate the response | Read the prediction object's `structuredOutput`, check allowed categories and consistency, distinguish refusal and invalid output from completion, and calculate review flags. | Controls whether an analysis is usable and records exceptions. |
| 5. Persist results | Map results to SharePoint fields with Create item. Store analytical attributes, evidence, review status and source references in `ComplaintInsights`; write technical errors to `ProcessingErrors`. Store model-comparison results separately in `EvaluationResults`. | Creates a persistent, queryable dataset and keeps evaluation reruns out of operational totals. |
| 6. Build business intelligence | In Power Query, retain source codes and normalize recognized friction formats; create date, bank and classification views using the complaint fact table. Define measures in DAX and connect slicers, matrices, charts and detail tables. | Enables comparisons across banking processes and drill-down from patterns to case evidence. |

## 3. How AI Builder extracts useful information

### Evidence-based prompt design

The LLM is invoked through a custom prompt in AI Builder (Power Automate's Run a prompt action), with one customer narrative as its input and JSON as its output. Successive prompt versions refined the classification rules; model comparisons were performed separately. The recorded v2.2-latest benchmark used GPT Chat Latest (recorded model ID `prod-gpt-6-chat`).

The central design decision is to distinguish the **reported banking event** from the **quality of the reported service experience**. The prompt requires an explicit narrative basis for classification:

- A disputed or denied transaction alone does not establish a bank service failure.
- An adverse outcome alone does not establish negative sentiment or urgency.
- Missing information is represented as Unknown or insufficient evidence rather than assumed to be absent.
- A failed resolution (F06) requires both an identified corrective effort and evidence of how that effort failed.
- Repeated customer contact is tracked separately from repeated customer effort as the main service problem.
- Quotes must be copied directly from a continuous passage of the narrative, with a 35-word limit. Generated process-gap descriptions and suggested review actions must not invent internal root causes or promise compensation.

These are prompt requirements. They still require evaluation and human checks; instructions alone do not guarantee correct classification or quotation fidelity.

### Classification taxonomy

| Code | Service friction | Example of the required evidence |
|---|---|---|
| F01 | Processing Delay | Missed stated completion time |
| F02 | Lack of Transparency | Explicitly missing or unclear explanation |
| F03 | Inconsistent Communication | Incompatible answers about the same matter |
| F04 | Repeated Customer Effort | Repeated steps, calls or submissions needed for the same issue |
| F05 | Service Accessibility | Explicit difficulty reaching assistance |
| F06 | Resolution Failure | A promised remedy not delivered, or a correction that fails |
| F07 | Operational Error | A specific reported processing mistake |
| F08 | Digital Service Failure | A described malfunction of a digital banking service |
| F09 | Unexpected Charges | Undisclosed or unexpectedly applied bank fees |
| F10 | Other Service Friction | Another explicitly described service deficiency |
| F00 | Insufficient Evidence | No particular service deficiency can be established |

F00 is an abstention category, not an eleventh identified friction type. One primary code captures the central supported problem; an optional secondary code is allowed only for a separate supported observation. Headline business measures use the primary classification. Historical dashboard labels may be shorter than the prompt definitions.

### Example — turning text into a SharePoint-ready JSON record

**Synthetic input narrative**

> I called the bank twice to follow up. The bank confirmed it would refund the fee within five business days. Three weeks later I still have not received the refund.

**Illustrative structured output** (handwritten to demonstrate the schema, not a new live model result):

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

The JSON adds machine-readable dimensions for analysis and preserves the evidence needed to evaluate the tag. The repeated calls are a contact signal; the primary issue is the unfulfilled refund. The narrative does not describe a separate friction or establish an immediate financial emergency. The suggested action is a review of records, not an automated banking decision.

### From AI output to report measures

Each analytical record corresponds to a complaint, retaining original issue classifications alongside AI-derived fields. For example, the Power BI measures use the number of completed analyses as the denominator for repeat-contact and urgency rates.

```dax
AI Completed Complaints =
CALCULATE(
    [Total Complaints],
    FactComplaints[AnalysisStatus] = "Completed"
)

Repeat Contact Complaints =
CALCULATE(
    [AI Completed Complaints],
    FactComplaints[RepeatContact] = "Yes"
)

Repeat Contact Rate =
DIVIDE([Repeat Contact Complaints], [AI Completed Complaints])
```

This is a **mention rate** over completed analyses, not the proportion of all customers who actually contacted the bank multiple times. Unknown contact history is not a confirmed negative.

## 4. Business intelligence — operational insights from 180 complaints

The interactive dashboard covers a selected sample from Wells Fargo, JPMorgan Chase and Bank of America.

| AI-assisted reporting indicator | Observed result |
|---|---:|
| Complaints in the reporting sample | 180 |
| Completed analyses | 172 (95.56%) |
| Cases with an identified primary service friction | 151/172 (87.79%) |
| Distinct identified primary friction types | 10 |
| Resolution failure among identified primary friction cases | 62/151 (41.06%) |
| Repeat contact mentioned | 87/172 (50.58%) |
| Unauthorized transaction mentioned | 59/172 (34.30%) |
| High urgency flagged | 17/172 (9.88%) |

### 1. Executive overview — where should an operations team focus?

![Executive overview](assets/dashboard/page-1.webp)

The leading primary friction was resolution failure (62 cases), followed by lack of transparency (29). The team can use the frequency and process-stage breakdown to shortlist issues for an operational review rather than read every complaint from the beginning.

**Potential action:** sample resolution-failure narratives and compare promised remedies, follow-up records and actual closure status. Group confirmed problems before allocating investigation resources.

### 2. Customer friction analysis — where does customer effort or urgency accumulate?

![Customer friction aggregate view](assets/dashboard/page-2.webp)

The process-stage-by-friction matrix locates combinations of banking activities and service experiences. The repeat-contact and urgency charts help distinguish volume from the concentration of customer-reported impacts.

- **Customer effort:** 40 of the 62 primary resolution-failure cases also mentioned repeat contact. Ten of the 13 inconsistent-communication cases mentioned repeat contact (76.9%). These patterns suggest reviewing the consistency of answers and the follow-through on remedies.
- **Urgency:** processing delay had 3 high-urgency flags among 8 cases (37.5%); resolution failure had 5 among 62 (8.1%). The higher rate for delay and larger absolute flag count for failed resolution answer different operational questions. The denominator and small sample must remain visible.

**Potential action:** examine the affected narratives and records, identify shared process steps, then decide whether to investigate status notifications, handoffs or promised corrective actions. The live report allows users to select a chart or matrix cell and narrow the case detail table.

### 3. Beyond existing complaint categories — what extra insight is gained from AI?

![Original issue and primary service friction matrix](assets/dashboard/page-3.webp)

Among 86 complaints under the original issue **Managing an account** with an identified primary friction, 36 were flagged for resolution failure, 12 for lack of transparency and 10 for operational error. A single original issue includes several different service experiences.

**Potential action:** a process owner can distinguish remedy follow-through, explanation quality and transaction-processing review instead of treating all account-management complaints as one improvement project. The full report links the filtered results to customer evidence, which analysts can compare with the original narrative.

This is the distinctive value of combining existing structured records with AI-assisted text interpretation: the system enriches the dimensions available for root-cause investigation without claiming to establish the root cause itself.

### 4. AI governance and operational risk — how much of the analysis is usable?

![AI governance aggregate view](assets/dashboard/page-4.webp)

The dashboard separates successful analyses from refusals, output validation and human review requirements. Of the 180 reporting records, 172 were completed, 8 were refusals and 103 (57.22%) were flagged for review and remained pending; no invalid outputs were recorded in this snapshot.

**Potential action:** plan review capacity, examine exceptions before increasing batch volume and distinguish analysis coverage from classification reliability.

The screenshots are aggregate excerpts from the earlier 180-case report before the last wording adjustments. Individual identifiers and narratives have been omitted. The counts are AI-assisted, customer-reported indicators from a selected sample. They are not verified bank failures, actual population incident rates, bank-quality rankings or observed improvements.

## 5. Workflow automation and reliability controls

The Power Automate design includes controls intended to make batch processing repeatable and auditable.

| Control | Implementation and rationale |
|---|---|
| Duplicate prevention | Check existing SharePoint keys before calling AI. The evaluated lookup key combines ComplaintID, Batch and PromptVersion to preserve separate version comparisons while skipping an existing result. A replay test made zero additional AI calls. |
| Controlled execution | Use trigger and iteration concurrency settings where configured; validate batch/version/count and compare returned records with the requested count in the evaluation flow. Explicitly terminate invalid inputs. |
| Structured response validation | Read `predictionOutput.structuredOutput` via Compose actions; check required fields, allowed values and structural consistency. Record Completed, AIRefusal or InvalidOutput, a validation reason and a review flag. |
| Exception handling | Configure a Catch scope to run after failed, skipped or timed-out upstream evaluation processing. Record complaint context, failed action, diagnostic message and run ID; inspect errors even if the overall run succeeds. |
| Versioned evaluation and cost observability | Route to the selected version's AI Builder prompt. Store all 13 analytical fields plus identifiers, validation/review status, model name, prompt/completion tokens and AI/Copilot credit usage in EvaluationResults (27 mapped fields). |

Historical regression tests covered duplicate replay, input rejection, prompt-version separation and error logging with continuation to another record. The suite was not fully rerun on the final production-analysis configuration. See [import controls](docs/import-controls.md), [historical quality checks](docs/quality.md) and [RT12–RT17 development notes](docs/model-evaluation.md#workflow-and-operational-checks).

## 6. AI evaluation — how reliable are the extracted signals?

Two 50-case Holdout batches were compared to AI-assisted, human-approved reference labels. The separate v2.2-latest evaluation returned 94 valid analyses, 6 invalid outputs and no refusals. It recorded 667 AI Builder credits.

| Field | Exact matches | Agreement on completed cases | Agreement on all 100 |
|---|---:|---:|---:|
| Process stage | 85/94 | 90.4% | 85% |
| Repeat contact | 90/94 | 95.7% | 90% |
| Unauthorized transaction | 89/94 | 94.7% | 89% |
| Urgency | 76/94 | 80.9% | 76% |
| Primary service friction | 61/94 | 64.9% | 61% |

The benchmark supports the use of process stage and contact indicators for exploratory analysis. Primary friction is less reliable and requires particular care when using category distributions to guide investigations. Urgency agreement does not establish safe automated triage. These are reference-label agreement results, not independent verification of customer claims or a blind, independently double-annotated benchmark.

The six invalid outputs are counted as misses in the all-case denominator. This benchmark predates the final F04 prompt wording adjustment; a full regression of that adjustment was deferred due to AI quota limits. The 180-case Power BI snapshot was not regenerated with the later model.

Recalculate the evaluation from anonymized aggregate counts using Python 3.9+:

```sh
python evaluation/holdout-100/score.py
```

[Evaluation methodology and limitations](docs/evaluation-v2.2-latest.md) · [Aggregate pairs](evaluation/holdout-100/pairs.csv) · [Metrics](evaluation/holdout-100/metrics.csv) · [Historical V1/V2/V2.1 comparison](docs/model-evaluation.md)

## 7. Project achievements and boundaries

This portfolio project demonstrates business problem definition, LLM-based information extraction, low-code workflow implementation, data modeling, visualization and AI quality evaluation as an integrated solution. The intended business outcome is a more focused, evidence-supported review of customer experience across banking processes.

Current status is a working analytical prototype. Production-scale throughput, labor savings, improvements in resolution time and realized ROI have not been measured. The production-analysis prototype encountered AI quota limits. Future deployment would require an independent validation cohort, appropriate tenant access and an analysis of human review effort and ongoing costs. Copilot Studio agent integration is a possible extension, not an implemented feature.

The repository provides design documentation, privacy-preserving dashboard excerpts and reproducible aggregate evaluation counts. It excludes individual complaint narratives, case identifiers, tenant configuration, credentials, deployable cloud flows and the local Power BI project.

**Data source:** selected records from the [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/).
