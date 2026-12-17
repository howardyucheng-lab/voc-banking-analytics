# VoC complaint import | Bad case log

Evidence reviewed on 2026-12-15. All times use Singapore local time (UTC+8). The examples omit tenant details, run identifiers and customer text.

| Case | Status | Follow-up |
| --- | --- | --- |
| [VOC-BC01](#voc-bc01) | Resolved for this flow | RT03 timing passed |
| [VOC-BC02](#voc-bc02) | Mapping fixed for the tested failure | RT02 passed |

## VOC-BC01

### Concurrent runs attempted to insert the same complaint

Two overlapping runs processed the same 20-row Dev02 batch. For one confirmed complaint, both runs used the same identifier for lookup and insertion. The second lookup was valid when it ran.

| Time | Observed event |
| --- | --- |
| 13:16:12 | Run B found no matching Title. |
| 13:16:13 | Run A inserted the complaint. |
| 13:16:19 | SharePoint rejected Run B's insert with HTTP 400 because Title already existed. |

The lookup did not reserve the identifier. Another run could insert it while the prompt was running. Uniqueness protected the stored data, but duplicate processing could still consume AI capacity. Three Create_item errors were logged in Run B. Only one was individually traced to this race.

### Controls and limits

The operator reported setting trigger concurrency to one. This serializes runs of this flow. Keep the lookup before AI analysis to skip existing complaints and retain unique Title as a final safeguard against other writers. The trigger setting does not serialize independent flows or parallel iterations within a run.

### Verification

The initial retest showed overlapping work. Run B started reading Excel at 14:06:07 while Run A's loop ended at 14:06:09. Trigger concurrency was off at inspection.

After the reported change, a temporary 30-second delay preceded Excel. The two reported loop intervals were 14:19:14–14:19:25 and 14:19:57–14:20:07. The loops did not overlap. A gap between loops alone cannot prove the trigger queued the second run. The operator confirmed that the second Delay began at or after 14:19:25, satisfying the serialization check.

## VOC-BC02

### Error records lacked complaint context

Three failed inserts produced records containing only the action name, BadRequest and a run identifier. Investigators had to inspect run history to identify affected complaints. A separate blank row had no attributable run and was excluded from the error count.

Raw inputs and the saved mapping both omitted Title, Batch and ErrorStatus. The message expression captured only the error code.

### Correction and evidence

Map Title and Batch from the current Excel row, record the failed action and run identifier, set ErrorStatus to Open and capture the detailed message with a fallback to the code. Keep diagnostic text in the restricted error list.

At 13:56 the Pilot test produced all six fields, including the Compose_1 division-by-zero detail. RT02 passed for this failure. Confirm the SharePoint connector's message path separately when a representative failure is available.

A successful overall run can include a handled failure. Reconcile the output and error lists before declaring a batch complete.

## Regression tests

### RT01 — Repeat import

Run Dev02 with Top Count 20 after confirming all 20 complaint IDs already exist. Compare both lists before and after. Expect 30 total insights at the original baseline, zero new errors and zero prompt calls across all iterations. Sampled iterations skipped AI. Full reconciliation remains pending.

### RT02 — Error logging

Use one previously unseen Pilot row. Temporarily insert a Compose action with `div(1,0)` first inside Try. Verify that Catch records all six fields, the message identifies division by zero and downstream AI and insertion steps are skipped. Remove the test action before normal processing. The six-field logging check passed.

### RT03 — Trigger serialization

1. Confirm trigger concurrency is enabled with degree one. Use the same completed Dev02 batch.
2. Trigger twice about five seconds apart with a temporary 30-second Delay immediately after the trigger.
3. Confirm the second request was submitted before the first run finished. Compare the second Delay start with the first loop end, the last processing step. For the recorded pair, the second Delay must start at or after 14:19:25.
4. Verify no new insights, errors or prompt calls. Record the timing evidence and remove the temporary Delay after testing.

**Pending evidence** — Final reconciliation of both lists and prompt calls across both runs.
