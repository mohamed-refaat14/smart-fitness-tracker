Date: 2026-12-04

## Passed

- FR08: Add a meal; reject negative calories and macros.
- FR08: Preserve zero macros and display blank macros as unknown.
- FR09: Edit a meal without changing its original timestamp.
- FR09: Confirm deletion; cancelling keeps the meal.
- FR09: Block another account from accessing meal edit pages.
- FR10: Add, edit and delete private saved foods.
- FR10: Reject invalid values and block another account's access.
- FR11: Prefill a meal from a saved food and allow adjustments.
- FR11: Cancelling creates no meal.
- FR11: Editing or deleting saved food leaves previous meals unchanged.
- FR13: Display seven days with all four nutrient choices.
- FR13: Mark incomplete macros and days without entries.
- FR13: Reflect meal edits and deletions when reopened.
- FR13: Show only the logged-in user's data.
- Persistence: Meals and saved foods remain after restarting Flask.
- Calculation check: 200 + 300 calories = 500; 10 + 20 protein = 30.

## Phase 5: Member B verification

Run from the repository root: `uv run pytest -q tests/test_nutrition.py`.
The tests use a temporary SQLite database, two test users and a fixed Cairo
meal time. They bypass login and CSRF for these checks; test those separately.

| Requirement | Test evidence | Result |
| --- | --- | --- |
| FR08 | Invalid, negative and non-finite macros and oversized calories are rejected. Zero stays distinct from blank. | Passed |
| FR09 | Filtering uses the selected day. Editing keeps the original time; removing a meal updates the chart. | Passed |
| FR10–11 | A saved food pre-fills a meal. Changing the serving values for that meal and then editing and deleting the food leaves the meal intact. Other accounts cannot edit, delete or copy it. | Passed |
| FR13 | The weekly query includes the first and last days, excludes outside dates and other users, and keeps empty days. | Passed |
| NFR02: food | 200 + 300 = 500 kcal, leaving 100 of 600. Protein is 10 + 20 = 30 g. Adding a blank protein entry keeps 30 g and marks both views incomplete. | Passed |
| NFR02: water | Posting the two preset amounts, 250 and 500 ml, displays 750 / 2000 ml on the dashboard. | Passed |
| NFR02: exercise | Once FR14 is merged, log two exercises on the same day. Check that the chart shows 2 for that day and 0 on an empty day. | Pending FR14 |
