# V1 quality review

## Review policy

Review if validation fails, urgency is High, Unknown or empty, unauthorized transaction is Yes, or a repeat contact coincides with F06. Check the saved prompt and flow together before reuse. The CSV does not record the exact deployed prompt version.

## Simulated regression results

RT04 through RT11 passed in the separate mock flow. Each test checked both validity and review routing. These results cover eight examples and do not establish live model performance.

| Test | Scenario | Valid | Review |
|---|---|---|---|
| RT04 | Ordinary case | Yes | No |
| RT05 | High urgency | Yes | Yes |
| RT06 | Unauthorized transaction | Yes | Yes |
| RT07 | Repeat contact and F06 | Yes | Yes |
| RT08 | Refusal and blank classifications | No | Yes |
| RT09 | Code with appended label | No | Yes |
| RT10 | F99 | No | Yes |
| RT11 | Missing sentiment | No | Yes |

## Failure analysis

| Case | Finding | Evidence or action |
|---|---|---|
| BC03 | Refusal with empty fields | 7 of 130 initial records and 1 of 50 evaluation records. The evaluation refusal entered review. |
| BC04 | Label appended to F02 broke dimension matching | Preserve raw value. The affected row mapped after normalization. Check code and label consistency separately. |
| BC05 | Possible unauthorized opening | Assess a distinct identity-risk signal. Account opening alone does not establish an unauthorized payment. |
| BC06 | Sentiment allowlist mismatch | Verify Mixed and Unknown support in both flows. Additional test results pending. |
| BC07 | Neutral language classified as negative | 16 of 19 neutral cases. Separate tone from adverse events. |
| BC08 | Resolution failure overpredicted | 8 true positives among 19 F06 predictions. Require a failed remedy or unfulfilled promise. |
| BC09 | High urgency missed | 4 of 7 labeled High predicted Medium. Two did not enter review. Test essential-funds and hardship rules. |
| BC10 | Quotation integrity | Of 115 nonempty quotations, 113 were exact continuous substrings. Two exact quotations exceeded 35 words. 111 passed both tests. Semantic support remains unverified. |

## Primary friction taxonomy

F00 insufficient evidence · F01 processing delay · F02 lack of transparency · F03 inconsistent communication · F04 repeated customer effort · F05 service accessibility · F06 resolution failure · F07 operational error · F08 digital service failure · F09 unexpected charges · F10 other service friction.
