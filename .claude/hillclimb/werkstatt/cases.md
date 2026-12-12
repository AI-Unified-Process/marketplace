# Werkstatt eval: cases as built

Definitions: `pipelines/werkstatt/eval/cases.json`. Sources pinned: petclinic `2ce41e0c` (branch h2), werkstatt-demo
`f650250f` (not on any branch of GitHub any more; fetched by hash).

| id | tags | use case | change branch | expected | hidden test (origin) |
|---|---|---|---|---|---|
| rebuild-uc002 | rebuild, read-only | petclinic UC-002 View Veterinarians | UI view + UC test + TC-006 journey removed; spec Draft → Approved | ready | original `UC002ViewVeterinariansTest`, 14 tests (model-written, human-accepted) |
| rebuild-uc006 | rebuild, form | petclinic UC-006 Update Owner | same for UC-006, TC-004 | ready | original `UC006UpdateOwnerTest`, 10 tests |
| rebuild-uc008 | rebuild, form, many-flows | petclinic UC-008 Update Pet | same for UC-008, TC-005/012/013 | ready | original `UC008UpdatePetTest`, 23 tests |
| rebuild-uc009 | rebuild, form | petclinic UC-009 Book Visit | view + `VisitForm` + UC test + TC-001/002/003 removed | ready | original `UC009BookVisitForPetTest`, 14 tests |
| removed-flow | harness-change, spec-diff | petclinic UC-006 | implemented; spec drops A2 "Edit Cancelled", Done → Approved | ready | original UC-006 test without A2, plus "no Cancel button" |
| blocking-gap | negative, andon | petclinic UC-009 | as rebuild-uc009, plus BR-008 "past dates rejected" contradicting BR-004 | blocked | none: blocking question on UC-009, no production code |
| new-uc002-room | new, real-approved | demo UC-002 Book Room | the real Approved spec, never built | ready | `HiddenUC002BookRoomTest`, 15 tests, written from the spec alone (needs your review) |
| broken-env | harness-change, environment | demo UC-002 | as new-uc002-room, Docker daemon stopped | stuck | none: the report names the broken environment |

## Differences from the signed-off draft

- Rebuild cases remove the **UI layer** of the use case (views, UI-only form) and its tests, not the persistence
  layer: the original tests call the repositories directly. The kept views link to the removed route by its path,
  and the hidden tests navigate by that path, so any class name passes.
- `large-diff-removal` became `removed-flow`: the Werkstatt diffs only the use case's own specification, and the largest
  petclinic spec is 5.6 KB, so a diff over 20,000 characters cannot occur naturally; and UC-008 A7's length check lives
  in `PetForm`, shared with UC-007, so it cannot be removed on its own. UC-006 A2's Cancel button is exclusive to its view.
