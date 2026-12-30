# Author review of the random sample (v1.1)

What a person checked, how, and what it does not prove. Data: `human_review_v1_1.csv`, one row per answer.

## What was done

- **Who:** one person, the author of the study. They are not an independent rater.
- **What:** the AI answers for the 53 studies of the frozen sample (`human_audit_sample_20pct.csv`, `seed=42`). That file is left blank and unchanged, because it is meant for blind raters.
- **When:** 29 and 30 December 2026. Five studies drawn at random were done first as a trial, in a spreadsheet. The other 48 were done on a private web page in four batches of 12.
- **How:** each item showed the question, what counts and what does not, the answer, passages of the article selected by AI, and a link to the full text. The author marked the answer as correct, wrong, or doubtful. They used the passages and text search (Ctrl+F), and no AI, to answer.
- **Two readings:** in 34 items, the published value and a second AI reading differed. Both were shown as A and B in random order, without saying which one was published.

## Result

| Mark | Answers |
| :--- | ---: |
| Correct | 449 |
| Wrong | 2 |
| Doubtful | 24 |
| Chose between two readings | 34 (33 for the second reading, 1 for the published value) |
| **Total** | **509** |

These marks led to 36 corrected values in 28 of the 53 studies: display mode (20), sample size analyzed or enrolled (5), scoring formula (4), experimental intent (3), optics (2), and total score (2). All are listed in `v1_1_corrections.csv` with `basis = author_review`.

The other marks of "wrong" or "doubtful" were checked against the text and the rule, and the published value was kept. In one of them, display mode in `S033`, the author still holds that the answer should be "yes". It is recorded as `disagreement_rule_kept`.

A further **171 answers of "not reported"** in the 48 studies were not shown to the author, because none of the search terms for that question appears in the text. They were confirmed only by that automated search. They are not in the CSV and are not counted as reviewed by a person.

## Time

The review was fast. Median time per answer, counted between one saved answer and the next: 9 seconds in batch 1, 3 in batch 2, 2 in batch 3, and 1.5 in batch 4. Batches 3 and 4 (218 answers) were saved in 21 minutes. The author reports having read some of the articles before and gone back to mark the answers; that reading was not recorded. Time per answer was not recorded in the trial.

`seconds_on_question` is the page's own counter. `seconds_since_previous_save` is the clock between saved answers and is empty after pauses of more than five minutes.

## What it does not prove

- It is not the audit described in Section 6.2 of `PROTOCOL.md`, which asks for a blind reading. The reviewer saw the AI answer first, which favors agreement. For that reason no Cohen's kappa, AC1, or accuracy rate is reported.
- The passages were selected by AI. Evidence elsewhere in the article could have been missed by both.
- It covers 53 of 263 studies. The corrections in the other 210 (`basis = ai_rereading`) were not reviewed by a person.

## Columns

`mark`: `correct`, `wrong`, `doubtful`, `chose_between_two`. `option_was`: whether the chosen option was the `published` value or the `second_reading`. `resolution`: `kept`, `corrected`, or `disagreement_rule_kept`. `answer_shown_es` is the text the author saw, in Spanish. Free-text notes are not included.
