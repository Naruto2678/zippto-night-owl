# Zippto Night Owl report
[CFO memo](memo.md) · [All answers with SQL, experiment tables, forecast](reports/results.md) · [Cleaning SQL](sql/clean.sql)

## Data quality
| Issue | Rows | Fix |
|---|---|---|
| Duplicates (same order_id and status, across app and legacy POS) | 3,702 | Kept one |
| Test orders (`is_test`) | 900 | Removed |
| UTC timestamps (raw) | 102,224 | +5:30 to IST, before the night flag |
| City spellings (raw) | 102,359 | Mapped to 4 cities |
| Refunds as negative rows, ID ends `-R` | 10,005 | Attached to the original order |
| Cancelled | 8,661 | Excluded |

Rows: 340,249 raw → 336,547 deduplicated → 335,647 without test → 316,981 delivered.

## 12 answers
| # | Answer |
|---|---|
|1|316,981|
|2|Bengaluru ₹3.21 Cr, Mumbai ₹2.92 Cr, Gurugram ₹1.70 Cr, Hyderabad ₹1.68 Cr|
|3|16.89%|
|4|Night ₹475.08, day ₹575.30|
|5|Night 80.31%, day 66.58%|
|6|Night −₹21.52, day ₹97.17|
|7|Hyderabad (−₹52.14)|
|8|85.72%|
|9|Night 2.72%, day 1.81%|
|10|3,702|
|11|102,224|
|12|Free 0.7467, control 0.6501, lift 14.85%|

## Margin method
22% × (GMV − discount) + delivery fee − rider cost by IST hour − ₹7 packaging − night store cost (₹2,300 × night-enabled store × 56 nights, empty nights included). This follows the cost sheet, which does not mention refunds; the refund-deducted figure is shown as a sensitivity.

## Experiment
Randomisation looks sound: sample ratio p=0.34, city p=0.49, pre-launch orders p=0.83. Every assigned user is counted, including zero-order users. Intervals are 95% (Welch; delta method for AOV). User-level margin excludes the fixed store cost. Full table and weekly novelty check are in the results file.

Could it be wrong? Users in both groups share stores and riders, several metrics were tested without correction, and weekly intervals are wide.

## Bonus
Free delivery did not significantly change day orders (p=0.28). The 4-week forecast is about 3,570 night orders a week (day-of-week average; 14-day backtest error 3.7%).

## AI judgment
AI wrote the SQL, analysis, dashboard and drafts. Check: row counts after each cleaning step and a sanity check on every answer. **Where it was wrong:** the first version matched refunds on the exact order_id, so refund rate came out 0.000%. The refund rows showed a `-R` suffix; after stripping it, rates became 1.81% day and 2.72% night.
