# Civil QA Portfolio: storm sewer acceptance and evaluation design

A worked example of construction acceptance review and evaluation design for
civil engineering. It takes a set of field records for a storm sewer
installation, decides which pipe runs can be accepted and paid for, and grades
other people's answers to the same problem with a tested rubric.

**Everything here is fictional.** The project, specification, data and dates were
written for this repository. None of it comes from a real project, client or employer.

## What is in it

| Folder | Contents |
|---|---|
| `project/` | Scenario, a project specification (Section 33 41 00) and the field records as CSV |
| `calcs/storm_acceptance.py` | Applies the specification to every run: invert tolerance, slope, cover, mandrel deflection timing and limit, water main separation, then pay quantities |
| `evaluation/` | Answer key, weighted rubric, an automatic grader, a correct and a plausible-but-wrong sample submission, and notes on the design method |
| `freecad/build_profile.py` | FreeCAD macro that builds the as-built pipe profile in 3D and measures the water main separation from the geometry |
| `tests/` | Unit tests for the calculations and the grader |

## Results

| Run | Disposition | Governing reason |
|---|---|---|
| SD-1 | Accepted with conditions | Cover 2.65 ft at MH-1, no concrete cap recorded |
| SD-2 | Accepted with conditions | Mandrel test 23 days after backfill (30 required); must be repeated |
| SD-3 | Rejected | Deflection 5.6% exceeds 5.0% |
| SD-4 | Rejected | As-built slope 0.381% is flatter than the 0.40% minimum |
| SD-5 | Accepted | |
| SD-6 | Accepted | Water main crossing clears by 24 in |
| SD-7 | Accepted with conditions | 10 in separation to the water main, no encasement recorded |
| SD-8 | Accepted | |

Certified 560 LF ($84,620.00); withheld 590 LF.

The grader scores the correct sample at 100% and the plausible-but-wrong one at
25.3%. See `evaluation/design_notes.md` for why the rubric is built the way it is.

## Run it

Python 3.10 or newer, standard library only.

```
python calcs/storm_acceptance.py
python evaluation/check_submission.py evaluation/sample_submissions/wrong.csv
python -m unittest discover tests
```

The FreeCAD macro needs FreeCAD 0.21 or newer (not yet run end to end; check the separation it prints against the calculation):

```
freecadcmd freecad/build_profile.py
```

## Skills shown

- Reading a specification into checkable acceptance criteria
- Combining survey, test and inspection records to reach a disposition
- Pay quantity certification and withholding
- Profile geometry: slope, cover, interpolated crossing separation
- Rubric design: one defensible answer, weights by decision, no double counting,
  tested against correct and wrong answers
- Python and FreeCAD scripting
