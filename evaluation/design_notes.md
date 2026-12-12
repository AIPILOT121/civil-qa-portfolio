# How the evaluation is designed

Notes on the method behind `rubric.md`. The scenario is fictional; the method is
what I use when designing and reviewing engineering evaluation tasks.

## 1. Every decision has one defensible answer
Each run's disposition follows from a written clause in the specification, and the
operands sit in project records. Before a row is written, I check the strongest
objection to the key. Example: someone could argue SD-4's invert error is only a
survey issue. Clause 3.5.1 answers it: an invert error that also causes a slope
failure is cause for rejection, and the as-built slope is 0.381% against a 0.40%
minimum.

## 2. The hard items need two records compared
A value read off one record against a limit (SD-3, 5.6% against 5.0%) is easy.
The items that separate a careful engineer from a quick one need a second record:
- SD-1: cover only shows up once finished grade, invert and pipe size are combined.
- SD-2: the deflection result passes; the test date against the backfill date voids it.
- SD-7: separation is only known after interpolating the as-built profile at the
  pothole location.
Those rows carry the most weight.

## 3. One fact per row, and no fact scored twice
A per-run length row would charge the same mistake twice (wrong disposition, then
wrong length). Lengths are scored only once, in the totals.

## 4. A correct answer passes and a known wrong one fails for the right reason
Every rubric is tested against a correct submission and a plausible wrong one. The
first version of the grader passed the wrong SD-7 reason ("crossing shown on plans")
because it matched the words "water main". The basis rows now look only for the
deciding idea (separation, clearance, encasement).

## 5. Control items
SD-5, SD-6 and SD-8 meet every requirement. They catch an answer that rejects
everything to look careful. SD-6 has a crossing that clears by 24 in, so a model
that flags every crossing loses points.

## 6. Limits of a keyword grader
Keyword checks on the reasons column stand in for a human or model judge. They can
be gamed by listing every keyword. In a real evaluation, the basis rows would be
judged against the explanation, and each row's rationale would be read during review.
