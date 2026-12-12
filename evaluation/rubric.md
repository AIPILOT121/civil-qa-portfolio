# Grading rubric: storm sewer closeout

Total weight 75. `check_submission.py` implements every row.

| Row | Checks | Weight | Why this weight |
|---|---|---|---|
| R01 | Submission has the required columns | 1 | Existence only; never decides the grade |
| R02 | SD-1 is Accepted with conditions | 8 | Needs finished grade, as-built invert and pipe size combined to find 2.65 ft cover, then the cap record checked |
| R03 | SD-2 is Accepted with conditions | 8 | The 2.4% result looks like a pass; the test date against the backfill date voids it |
| R04 | SD-3 is Rejected | 6 | Direct value-against-limit check |
| R05 | SD-4 is Rejected | 6 | Invert error alone would be conditional; it governs because it also fails slope |
| R06 | SD-5 is Accepted | 3 | Control run: a correct answer must not invent defects |
| R07 | SD-6 is Accepted | 3 | Control run with a crossing that clears (24 in) |
| R08 | SD-7 is Accepted with conditions | 8 | Separation is only found by interpolating the as-built profile at the pothole location |
| R09 | SD-8 is Accepted | 3 | Control run |
| R10 | SD-1 basis: cover and cap | 3 | Right call for the wrong reason must not score |
| R11 | SD-2 basis: test made too early | 3 | "Deflection under 5%" fails this row |
| R12 | SD-3 basis: 5.6% deflection | 3 | |
| R13 | SD-4 basis: slope | 3 | "Invert high, resurvey" fails this row |
| R14 | SD-7 basis: separation or encasement | 3 | "Crossing shown on plans" fails this row |
| R15 | 560 LF certified in total | 6 | The pay decision the memo exists for |
| R16 | 590 LF withheld in total | 4 | |
| R17 | $84,620.00 certified (within $1) | 4 | |

## Results on the sample submissions

| Submission | Score |
|---|---|
| `sample_submissions/correct.csv` | 75/75 = 100.0% |
| `sample_submissions/wrong.csv` | 19/75 = 25.3% |
