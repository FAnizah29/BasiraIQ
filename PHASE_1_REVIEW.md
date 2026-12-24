# BasiraIQ | Phase 1 terminal review

**All 11 function bodies are complete.** The default demonstration works. Fix the boundary comparisons first because they can remove a qualifying neighborhood. No original file was changed. The two additions are this review and an independent test script. The website remains deferred.

## Test results

Run these commands in the BasiraIQ folder. The review used Python 3.14.7 on Windows. The extra checks use the standard library.

| Command | Observed result |
| --- | --- |
| `py check.py all` | 13/13 groups passed, including 46 function examples, the data check and the full demo. |
| `py phase1_checks.py Core Menu` | 16/16 tests passed. These include 520 scenarios and 11 menu tests. |
| `py phase1_checks.py Boundaries` | Six failures reproduced across four cases below. A nonzero exit is expected until corrected. |
| `py phase1_checks.py` | All additional tests together, 16 passed and 6 failed. |

**Independent math check.** For each of 20 districts, I used 120 and 72.5 m² and every whole vacancy from 0 to 12. The tests use decimal arithmetic and occupied months to check price, rent, cost, net income, both yields, repairs, qualification and the last passing month. The 520 scenarios use the default budget and target. The separate boundary tests deliberately use other inputs.

**Terminal coverage.** Ran the actual standalone program. Checked 1 exploration and retry, 2 estimates and overrides, 3 all sort modes, no matches and vacancy retest, 4 duplicate rejection and comparison, 5 both stress outcomes, 6 reachable, unreachable and 12-month limits, and 7 exit. Also checked back navigation, bad choices, blanks, text, negatives, zero price, fractional and excessive vacancy, NaN and infinity.

**Data check.** All 20 English names and 100 stored values in `project.py:93–114` match `reference/BasiraIQ_Riyadh_20.json`. The five fields are Arabic name, apartment sale price per m², estimated yearly apartment rent per m², sales and leases. The four numbers use the matched Zoad series for October 2025 through September 2026. All 20 rate pairs, 120 m² examples and gross yields also agree with page 3 of `reference/BasiraIQ_Riyadh_20.pdf`. The SAR 1/m² differences for Badr and Al-Khaleej on page 1 come from a different series. Keep the existing values. This verifies consistency with the supplied research only.

## What to fix first

All line numbers below refer to the original `project.py`. Each arrow separates answers to consecutive prompts in `py project.py`. Enter the final 7 back at the main menu to quit.

| Priority | Reproduce | Expected and observed | Location |
| --- | --- | --- | --- |
| 1. Yield equality | Option 6 → 6 (Al-Munsiyah) → 80 → 0 → 5000 → 3.14 | SAR 18,840 ÷ 600,000 × 100 is exactly 3.14%. The correct maximum is **0 months**, meaning full occupancy works. The program says unreachable. | `rental_yield` 17–19, `vacancy_limit` 63–71, `run_feature` 241–245 |
| 1. Same yield issue in two more paths | Option 3 → 80 → 0 → 5000 → 0 → 600000 → 3.14 → 1 → n. Option 5 → 6 → 80 → 0 → 5000 → 0 → 3.14 → 0 → 0 | Finder shows 12 instead of 13. Stress prints 3.1400% and “Below target”. Both should include equality. | `find_matches` 44–49 and `run_feature` 237–239 |
| 1. Budget equality | Option 3 → 80.4 → 10000 → 4000 → 1 → 783367.60 → 3 → 1 → n | Al-Malqa costs exactly SAR 783,367.60. Python gets 783367.6000000001 and excludes it. Expect 13 matches, observed 12. | `estimate_price` 3–4, `assess_area` 26–27, `find_matches` 47 |
| 2. Full vacancy | Option 6 → 9 (Al-Khaleej) → 100.1 → 0 → 0 → 0 | At 12 vacant months there is no rent and no expense. A tiny negative residual gives an 11-month limit instead of 12. | `net_income` 11–14, `vacancy_limit` 64–70 |
| 3. Extreme input | Option 2 → 10 → 1e308 → accept the next five defaults | The input is finite, but multiplication overflows. The output includes `inf` and `nan`. A clear retry is preferable. | `validate_input` 79–90, `ask` 148–160, `run_feature` 212 and 219–226 |

### Your first coding task

Start with **`find_matches(rows, budget, target)`**. It returns a list of the rows that meet both conditions. `rows` is a list of result dictionaries, `budget` is a number in SAR, and `target` is a number in percentage points. Each row already contains the calculated cost and yield. Leave the calculations in `assess_area`.

1. Inside the existing loop, use two Boolean variables, `within_budget` and `meets_target`. Keep each ordinary comparison, and allow a tiny difference caused by floating-point representation. Python already imports `math`. A suggested starting point is `math.isclose` with `rel_tol=0` and absolute tolerances of 0.0000001 SAR and 0.000000000001 percentage points respectively.
2. Append the original row only when both Booleans are true. Keep the original order. Apply the same target rule to `vacancy_limit` and option 5. Display rounding is too coarse for this decision. At three months, Dhahrat Laban earns 2.99856% and Al-Aziziyah earns 3.00371%. Both display as 3.00% at two decimals, and only the latter qualifies.
3. Run `py check.py 6`, then `py phase1_checks.py Boundaries`. The first four comparison tests should pass after all three paths use the same rule. Address full vacancy by calculating collected rent from occupied months before subtracting expenses. For extreme values, have the prompt retry if the calculated estimates are non-finite.
4. Re-run both complete suites. Keep the example below working before starting the website.

## Evidence for grading

| Category | Estimate from the original folder | Evidence and next step |
| --- | --- | --- |
| Python / 10 | **9/10** | Meaningful numbers, strings and Booleans, dictionaries, lists, conditions, loops, functions, comments and input/output are all present. See lines 22–54, 63–90, 93–114 and 117–270. The confirmed boundary errors keep this estimate below full marks. |
| Algorithm and flowchart / 4 | **1–2/4** | The earlier math plan has a written sequence. Page 2 predates the current menu. No final matching diagram was found. |
| Interactive AI-designed interface / 2 | **0–1/2** | The menu works. Credit depends on whether a terminal interface qualifies. The planned web interface is deferred. |
| A3 poster / 2 and presentation / 2 | **Unassessed** | Neither final deliverable was in the reviewed folder. |

These are estimates based on the supplied categories. The detailed marking criteria and live presentation were unavailable.

**Attribution.** You identified the 11 function bodies on lines 3–90 as your work. `START_HERE.md:91–93` credits AI assistance for the signatures, dictionary formatting, prompts, menu, tests and guide. This includes the scaffolding around `choose_area`, `explore`, `ask`, `show_row`, `search`, `run_feature` and `main`. Lines 37–46 propose a team split but do not establish who actually wrote each function. Use the actual contributions when presenting. This review and the extra checks are AI-assisted.

**Optional cleanup after correctness.** The unfinished-exercise handlers in `explore` 142–145, `ask` 153–157 and `main` 260–263 are obsolete. `START_HERE.md:10–12,75–76,91` also describes an earlier unfinished state. `search` 177–180 and 190–193 repeat the same loop with different vacancy values. `run_feature` 219–226 assembles a result similar to `assess_area` 22–41, but must preserve user price and rent overrides. The ranking at 52–54 is correct. Its key selects the requested field, and only price sorts lowest first. `check.py:29–54,61–102` covers the demo and samples. The extra suite checks the missing terminal and decimal boundary cases.

## Demo and flowchart notes

Run `py project.py`. Choose 3, press Enter seven times through sorting, type **y**, then press Enter. With a 120 m² apartment, SAR 10,000 fees, SAR 4,000 annual expenses, SAR 700,000 budget and a 3% target, **12 of 20** qualify at one vacant month. At three months, **4 remain** and **8 drop out**. Choose 6, then 10, and accept four defaults. Al-Rimal allows **two vacant months**. Its net income falls from SAR 24,160 at one month to SAR 19,040 at three months.

Use this outline to draw the final diagram in your own words. The actual program returns directly to the menu after each feature.

- Start → load the embedded data → show the menu → read a choice. Invalid choices repeat the menu. Choice 7 exits.
- Choice 1 selects and displays a district. Choices 2, 4, 5 and 6 select a district. Choice 4 requires a different second district. A zero at any district prompt returns to the menu.
- Choices 2–6 read the shared inputs. Blank accepts the default. Invalid numbers repeat the prompt. Choice 6 starts at zero vacant months.
- Choice 2 accepts estimates or overrides and shows one result. Choice 4 shows two results. Choice 5 applies extra vacancy and repairs and checks the target. Choice 6 loops through 0–12 and reports the last passing month or an unreachable target.
- Choice 3 assesses every district and filters by cost and yield. An empty list prints advice and returns. Otherwise sort, show matches and offer a vacancy retest. If accepted, recalculate, compare the two name lists and show who dropped out. Return to the menu.
