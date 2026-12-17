# AI-powered customer service analytics | Banking complaints

English · [繁體中文](README.zh-TW.md) · [Evaluation and workflow tests](docs/model-evaluation.md) · [Reproducible results](evaluation/comparison/results.csv)

**Power Automate · AI Builder · SharePoint Lists · Power BI**

Three workflows · 13 structured fields · Three Power BI pages · Evaluated through V2.1

**Where do customers have to contact the bank repeatedly?** In the V2.1 evaluation, the model classified 21 of 48 completed analyses as dispute resolution. It found explicit repeat contact in 13 of those 21. The other eight had unknown contact history. An operations analyst can start with those 13 narratives, check the evidence and compare promised follow-ups with actual communication logs before recommending changes.

## From manual coding to a reviewable report

The manual task involves reading complaints, tagging service problems and assembling evidence for a report. The prototype automates the initial classification. Analysts can trace each theme to the underlying text and challenge the label before acting.

```mermaid
flowchart LR
    A[Excel complaint batches] --> B[01 Import complaints]
    B --> C[02 AI analysis]
    C --> D[ComplaintInsights]
    D --> E[Power BI]
    A --> F[03 Model evaluation]
    F --> G[EvaluationResults]
```

The evaluation workflow keeps prompt comparisons separate from reporting. It checks duplicate keys, validates outputs and records usage. [See the controls and test outcomes](docs/model-evaluation.md#workflow-and-operational-checks).

## Can the team trust the classification?

V2.1 produced usable output for **48 of 50** complaints. One refusal and one invalid response remain visible. Classification scores use the **46 cases completed by all three versions**.

| Primary service friction | V1 | V2 | V2.1 |
|---|---:|---:|---:|
| Accuracy with original labels | 56.52% | 52.17% | 47.83% |
| Accuracy with stricter rule B | 58.70% | 65.22% | 67.39% |
| Macro F1 with rule B | 46.21% | 49.92% | 53.86% |

**The ranking changes with the definition of a failed resolution.** Under B, V2.1 found six of seven cases but also flagged nine others incorrectly. Because AI-assisted relabeling followed inspection of the predictions, these are exploratory results. Use the flags to select examples for review. An independent holdout and a V3 design separating service problems from resolution status are planned.

## V1 Power BI walkthrough

Imagine two complaints filed under “Payment and Transfer.” One customer wants to know why a transfer is on hold. The other has called several times and says the bank missed a promised deadline. A volume chart counts two transfers. An operations lead needs to know which case to follow up on first and what to investigate.

This project turns those details into fields that teams can filter in Power BI. **Operations leads can identify patterns across complaints. Reviewers can trace a pattern back to individual cases and check the customer’s own words before acting.**

## A walkthrough for an operations review

The dashboard covers 130 development and pilot complaints from three banks. AI completed 123 analyses and declined seven. The walkthrough illustrates decisions the report can support. Business outcomes have yet to be measured.

### 1. Where are customers coming back for help?

Use **Executive Overview** to filter by bank and date, then compare daily complaint volume with repeat contact. AI identified repeat contact in **62 of 123 completed cases (50.41%)**. Start by investigating what prompted those customers to reach out again. Some of the remaining narratives omit contact history, so treating them all as first contacts would overstate what the team knows.

### 2. What should the team investigate first?

In **Customer Friction Analysis**, AI classified 43 cases under “Resolution Failure” (F06). Of those, 27 also showed repeat contact. These 27 cases give the team a focused list to review.

Select a cell in the F06 column of the process-by-friction matrix, for example under Dispute Resolution. Read the summaries and suggested actions below the matrix. Use the complaint ID to check the supporting text in the source record. Did the bank promise a specific remedy that the customer says never arrived? Or did the customer describe uncertainty about progress?

The answer changes the follow-up. A missed promise warrants checking who follows up after a deadline. Unclear progress calls for a review of status notifications. In a separate 50-case evaluation, only 8 of 19 F06 predictions matched the reference label. **The 43 flags are leads for investigation, not a count of confirmed bank failures.**

### 3. How much work still needs human attention?

**AI Governance & Operational Risk** breaks down coverage, refusals and exceptions by bank and batch. **72 of 130 complaints (55.38%) were pending review**, including 65 completed analyses and all seven refusals. This gives the team a starting point for estimating review capacity before increasing batch size.

The 94.62% completion rate measures how often AI returned an analysis. The review queue measures outstanding work. Assessing whether urgent cases slip through requires a separate check against reference labels.

## How the workflow supports decisions

| Stage | What the system does | Operational use |
|---|---|---|
| Power Automate import | Reads an Excel batch, checks complaint IDs before calling AI and limits concurrent runs of the same flow | Reduces the risk of duplicate analysis and double counting |
| AI Builder analysis | Extracts 13 fields, separating the banking activity from service friction, sentiment and urgency, with supporting quotes and suggested actions | Lets reviewers compare different service problems within one activity and check the evidence |
| Power Automate and Microsoft Lists | Stores results and review flags in `ComplaintInsights` and logs technical failures in `ProcessingErrors` | Reviewers can follow up on complaints while operators trace failed actions and batches |
| Power Query and Power BI | Retains raw codes, normalizes recognized formats and links complaints to date, bank, process stage and primary friction | Lets teams move from aggregate measures to specific cases for review |

V1 routes cases for review when validation fails, urgency is high or unclear, the customer reports an unauthorized transaction, or repeat contact coincides with F06. Reviewers still need to verify customer accounts and decide whether to act on a suggestion.

## Which judgments can the team rely on?

V1 processed 180 of 882 [CFPB complaints](https://www.consumerfinance.gov/data-research/consumer-complaints/) across development (30), pilot (100) and a separate evaluation (50). The evaluation took 7 minutes 7 seconds. All 50 records were stored, including one refusal, with no new technical errors logged.

| Decision | Evidence from 49 completed evaluations | Recommended use |
|---|---|---|
| Which cases deserve a closer look? | Unauthorized transaction labels matched in 48 cases and repeat contact in 45 | Use these signals to build a review list. Verify authorization separately |
| Can the team rely on AI alone to identify urgent cases? | Urgency matched in 43 cases overall, but AI identified only 3 of 7 high-urgency cases. It rated four Medium, and two bypassed review | Keep human checks and test additional rules for essential funds and immediate hardship |
| Can negative sentiment rates rank banks? | AI classified 16 of 19 neutral narratives as negative | Sample the original text to distinguish adverse events from expressed sentiment |

<details>
<summary>Full classification results and reproduction instructions</summary>

| Task | Matches | Accuracy | Macro F1 |
|---|---:|---:|---:|
| Unauthorized transaction | 48/49 | 97.96% | 94.63% |
| Repeat contact | 45/49 | 91.84% | 91.75% |
| Urgency | 43/49 | 87.76% | 76.17% |
| Process stage | 35/49 | 71.43% | 53.39% |
| Sentiment | 33/49 | 67.35% | 68.55% |
| Primary friction | 28/49 | 57.14% | 40.36% |
| Secondary friction | 28/49 | 57.14% | 28.17% |

Reference labels were AI-assisted and manually reviewed. Six cases matched all seven fields. Macro F1 weights each label appearing in either references or predictions equally. The majority baseline always predicts the most common reference class. End-to-end accuracy counts the refusal as a miss across all 50 cases.

Run `python evaluation/score.py` with Python 3.9+ from the project root. Compare stdout with [metrics.csv](evaluation/metrics.csv). [counts.csv](evaluation/counts.csv) contains aggregate label pairs for individual tasks only. Joint results, review routing and quotation checks come from the original evaluation. The walkthrough uses the Power BI dashboard snapshot.

</details>

## How to measure business value next

Compare manual and AI-assisted review on fresh complaints held out from development. Track staff minutes per 100 complaints, cases requiring review and the share of high-urgency cases that bypass review. Check the risk of missed urgent cases before drawing conclusions about time savings.

The selected sample contains several classes with only one example. It cannot establish population incidence or overall bank quality. V1 has no verified production deployment or time savings. This repository contains aggregate evaluation data and design documentation. It excludes raw narratives, individual IDs, credentials, tenant configuration, deployable flows and the Power BI project.

[Import controls and RT01–03](docs/import-controls.md) · [Quality findings and RT04–11](docs/quality.md)
