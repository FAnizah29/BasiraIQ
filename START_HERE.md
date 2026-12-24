# BasiraIQ · CatFinders

A one-file terminal project for comparing cash purchases of Riyadh apartments.
You need Python 3.9+ and VS Code. No pip install, Flask, API key, or database.

## Start in two minutes

1. Extract the ZIP. In VS Code choose File → Open Folder and select the folder containing project.py and check.py.
2. Open Terminal → New Terminal. Run `py project.py`. Enter **1**, then **10** for Al-Rimal. Enter **7** at the menu to exit.
3. Run `py check.py`. You should see **PASS 00** for the data and **TODO 01** for the first exercise.
4. Open project.py. In **estimate_price**, replace only its indented `raise NotImplementedError(...)` line. Keep the function header. Save with Ctrl+S.
5. Run `py check.py 1`. Run `py check.py` to find your next task.

If your computer uses `python` instead of `py`, replace that first word. On Mac or Linux use `python3`.
The same commands are available under Terminal → Run Task on Windows.

## First exercise

The caller already provides the apartment size and the price of one square meter.
For a 120 m² apartment at 5,535 SAR per m², the expected price is 664,200 SAR.
Use the two parameter names. Return a number. No input, print, commas or currency symbols inside the calculation.
Use the same idea in exercise 02, remembering that the rent rate already covers a year.

## How the checks work

| Command | What it checks |
| --- | --- |
| `py check.py` | Data, then exercises until the first unfinished or incorrect one |
| `py check.py 0` | All 20 records, in both languages, against the research file |
| `py check.py 6` | Just exercise 06, using sample inputs. Replace 6 with any exercise number |
| `py check.py all` | Overall progress, including unfinished functions and the final demo |
| `py check.py 12` | Full shortlist before and after vacancy changes |

PASS means the selected cases worked. TODO means the function is still a placeholder. WAIT means a dependency is missing. FIX shows expected and received values. ERROR includes the Python traceback.
The test command exits with code 2 while work is pending and 1 for a failed check. VS Code may show this in the terminal. Only a complete pass exits with 0.

## Who can start now?

| Suggested contributor | Start independently | Then |
| --- | --- | --- |
| Faris | 01–04 financial functions | Check the Analyzer and work on 11 together |
| Omar | 06 filtering and 07 ranking | 05 assessment after 01–04 |
| Amjad | 10 comparison and 11 validation | 08 stress test and 09 vacancy limit after 03–04 |

For separate copies, merge only the named function bodies. Avoid replacing a teammate's entire project.py.
Keep the function names, parameters, dictionary keys and return types stable for later website integration.

## Reading the dictionary

NEIGHBORHOODS maps each English neighborhood name to a record. For example,
`NEIGHBORHOODS["Al-Rimal"]["price_m2"]` gives 5535.
The other keys are `ar`, `rent_m2`, `sales` and `leases`. English names use the exact spelling in project.py.
Use the **apartment** rates from the matched Zoad period, October 2025 through September 2026.
Page 3 of the research PDF uses the same series. Pages 1–2 give separate background data. Do not multiply a whole-unit rent by area. The villa records stay in the reference files only.

## Exercise 05 · Example result

For Al-Rimal, 120 m², SAR 10,000 purchase fees, SAR 4,000 expenses and one vacant month, return a dictionary with these keys. The percentages shown here are shortened for reading. Calculate them with full precision.

| Key | Value |
| --- | ---: |
| name | Al-Rimal |
| price | 664200 |
| annual_rent | 30720 |
| total_cost | 674200 |
| net_income | 24160 |
| gross_yield | 4.6251129… |
| net_yield | 3.5835064… |

Gross yield uses annual rent and purchase price. Net yield uses net income and total cost. Enter 3 for 3%. Compare before rounding.
Exercise 08 returns a pair of numbers in the order (net income, net yield). Exercise 09 returns None if even zero vacant months fails.

## Menu milestones

- **1 Explore** works now. Gross yield appears after 04.
- **2 Analyze** uses 01–04. Enter accepts estimates. Custom numeric inputs unlock after 11.
- **3 Find** uses 01–07. Use 10 to compare the two shortlists.
- **4 Compare** uses 01–05. Pick two different areas.
- **5 Stress** uses 01–05 and 08.
- **6 Vacancy limit** uses 01–05 and 09.
- **7 Exit** closes the menu.

## Rehearse the demo once the functions pass

Run `py project.py`, select 3 and press Enter at each bracketed prompt through sorting.
You should see 12 of 20 areas. Type y, press Enter to use three vacant months, and check that 4 remain.
Under option 6, choose 10 and accept the defaults. Al-Rimal should support two vacant months at the 3% target.

## Before presenting

This is practice scaffolding. The menu, prompts, dictionary formatting, function signatures, tests and guide are AI-assisted. The calculation and validation bodies are intentionally unfinished. Credit actual work, review the menu together and adapt it in your own words. Confirm approval for the new idea. Draw the final flowchart around the actual menu and repeat paths.
The earlier math plan is a calculation reference. Its basic flow outline predates this seven-option menu.
Only project.py must run standalone. check.py uses the included research JSON for its data check.
