# Cedar Hollow Drainage Improvements (fictional)

All names, numbers, dates and documents in this folder are invented for this
portfolio. They do not describe a real project, owner or contractor.

## Scenario

The contractor has finished installing a new storm sewer trunk line: eight pipe
runs (SD-1 to SD-8) between manholes MH-1 and MH-9. Before the next pay
application, the resident engineer must decide, for each run:

- **Accepted**: meets every acceptance requirement; full length certified for payment.
- **Accepted with conditions**: in place and serviceable, but an open item must be
  closed first; the length is withheld until it is.
- **Rejected**: does not meet a requirement that can only be cured by removing
  and relaying the pipe; nothing certified.

## Records

| File | Contents |
|---|---|
| `spec_section_33_41_00.md` | Project specification: acceptance criteria and measurement for payment |
| `data/structures.csv` | Finished grade at each manhole |
| `data/pipe_runs.csv` | Design data for each run: length, pipe, design inverts, unit price |
| `data/asbuilt_inverts.csv` | Surveyed as-built inverts |
| `data/deflection_tests.csv` | Mandrel deflection tests on the flexible (PVC) runs |
| `data/crossings.csv` | Water main crossings, with pothole elevations |
| `data/cover_caps.csv` | Locations where the design calls for a concrete cover cap, and the install record |

Several runs fail a requirement that is not visible from any single record:
it only appears when two records are compared against the specification.
