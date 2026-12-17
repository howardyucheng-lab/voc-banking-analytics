# Voice of Customer Analytics • Banking operations

English · [繁體中文](README.zh-TW.md)

**V1 evaluation snapshot** · Power Automate · AI Builder · Microsoft Lists · Power BI

Can a complaints team identify repeated contacts and urgent cases from customer narratives? On 49 scored cases the workflow correctly classified repeat contact 45 times. It flagged only **3 of 7** reference high-urgency cases as High. Two of the four misses also bypassed manual review. This makes urgent-case routing the first priority for improvement.

## Pipeline

1. Read a selected Excel batch of [CFPB complaints](https://www.consumerfinance.gov/data-research/consumer-complaints/). Check the unique complaint key before sending the narrative to AI Builder.
2. Extract service stage, sentiment, two friction codes, repeat contact, unauthorized transaction, urgency, summary, supporting quotations, a potential gap and a suggested action.
3. Flag invalid outputs and selected risk indicators for review. Write results to ComplaintInsights and technical exceptions to ProcessingErrors.
4. Use Power Query to retain raw codes and normalize recognized values. Power BI connects complaints to date, bank, process stage and primary friction dimensions. The report covers executive metrics, friction analysis and AI governance.

## Results

The source contains 882 complaints. V1 processed 180 across development (30), pilot (100) and evaluation (50). The evaluation run took 427 seconds. All 50 rows were stored, including one refusal. There were no new logged technical errors.

| Task | Matches | Accuracy | Macro F1 |
|---|---:|---:|---:|
| Unauthorized transaction | 48/49 | 97.96% | 94.63% |
| Repeat contact | 45/49 | 91.84% | 91.75% |
| Urgency | 43/49 | 87.76% | 76.17% |
| Process stage | 35/49 | 71.43% | 53.39% |
| Sentiment | 33/49 | 67.35% | 68.55% |
| Primary friction | 28/49 | 57.14% | 40.36% |
| Secondary friction | 28/49 | 57.14% | 28.17% |

Reference labels were AI-assisted and manually reviewed. Accuracy and macro F1 cover the 49 completed cases. Macro F1 averages over labels appearing on either side. The majority baseline uses the most common reference class on those cases. End-to-end accuracy counts the refusal as a miss. Only six completed cases matched all seven fields.

## Reproduce the classification metrics

Run `python evaluation/score.py` with Python 3.9+ from the project root. Compare stdout with [metrics.csv](evaluation/metrics.csv). [counts.csv](evaluation/counts.csv) contains aggregate label pairs for each task. The script reproduces per-field metrics only. Joint results, review routing and quote checks are reported from the original evaluation.

## Scope

These are selected complaint narratives from three banks. Their distribution cannot estimate population incidence or bank quality. Several classes have only one example. This sample informed later development and should not serve as a fresh test set.

The snapshot includes aggregate evaluation data and design documentation. Raw text, individual IDs, credentials, tenant configuration, deployable flows and the Power BI project are excluded. No production deployment or time savings are claimed.

[Import controls and RT01–03](docs/import-controls.md) · [Quality findings and RT04–11](docs/quality.md)
