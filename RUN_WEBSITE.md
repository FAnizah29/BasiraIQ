# BasiraIQ · Market overview

Open this folder in VS Code. Run these commands in its terminal.

```powershell
py -m pip install -r requirements.txt
py app.py
```

Open [the local Overview](http://127.0.0.1:5000/). Press Ctrl+C in that terminal to stop the local development server. The terminal version still runs separately with `py project.py`.

## Demonstration

1. Select Al-Rimal in the neighborhood table. Its default net income is SAR 24,160.
2. Choose Edit assumptions, set vacancy to 3 and apply. Open Al-Rimal again to see SAR 19,040.
3. Toggle Net and Gross to explain the effect of costs and vacancy. The spotlight always shows the highest net yield. The bars show the six highest yields for the selected measure. Orange bars show the magnitude of a loss.
4. Search by English or Arabic neighborhood name. Click a column heading to sort or a row to see all figures. Export CSV includes all 20 districts under the current assumptions, ordered by net yield.
5. Select Reset defaults inside Edit assumptions to return to the original scenario.

## Files and checks

- `app.py` validates inputs and calls the existing functions in `project.py`. The app uses the embedded historical apartment records. Each district has equal weight in the median.
- `templates/base.html` and `static/style.css` provide shared navigation and styling. `templates/overview.html` renders the dashboard. `static/overview.js` handles display controls.
- Run `py -m unittest test_overview`, `py check.py all` and `py phase1_checks.py` to verify the website and original terminal program.
- The Phase 1 review records earlier test results. The six boundary cases were fixed before Phase 2.
- The website and added tests are AI-assisted. The included Space Grotesk and IBM Plex Sans font licenses are in `static/fonts`.

## Explore Riyadh

Open http://127.0.0.1:5000/explore or select Explore Riyadh in the header. Select a blue district or its name, or search the list in Arabic or English. Use + and − to zoom, drag the map to move, and use the frame button to reset. Darker blue means a higher value on the current scale. Gray districts have no benchmark in this project.

The three layers show net yield, sale price per m², or estimated annual rent per m². Prices and rental rates use SAR. Edit assumptions changes each apartment scenario. The per-meter benchmarks stay fixed. The export contains all 20 scenarios in descending order of net yield.

Geography is bundled separately in static/geography with its source and license. The outlines are simplified for display. No map service or API key is needed.

## Property Analyzer, Arabic and dark mode

Visit http://127.0.0.1:5000/analyzer or select Analyze property from the map or a neighborhood detail panel. Blank purchase price and rent fields use the local benchmarks. A custom amount stays fixed until you clear it or select Use estimates. Changing the inputs sends a local request to Flask. The URL includes scenario values, so avoid sharing it if you want to keep the figures private.

Use the vacancy slider or select a bar to test 0–12 vacant months. The target is a percentage. Monthly values are annual averages. CSV exports on this page cover just the selected property. The other pages continue to export all 20 neighborhoods.

The language button switches all three pages between English and Arabic. The moon and sun switch the theme. The language cookie and local theme preference stay in your browser. IBM Plex Sans Arabic is bundled with its license in static/fonts.

Run py -m unittest discover to test the Flask pages. The analyzer and interface files are AI-assisted. project.py is unchanged.

## Investment Finder

Visit http://127.0.0.1:5000/finder to filter the historical apartment scenarios by total cost and minimum net yield. Rank by net yield, net income or lowest price. The default 120 m² example returns 12 matches. At three vacant months four still qualify and eight drop out. Select a row for its price, annual rent and links to the map and Analyzer. CSV exports include only the current tab and use its sort order.

The vacancy test always uses at least as many vacant months as the initial scenario. The budget includes purchase fees. The map now supports dragging, wheel zoom, double-click, two-finger pinch, and keyboard arrows with +, − and Home when focused.

## Compare neighborhoods

Open http://127.0.0.1:5000/compare and choose two different neighborhoods. The default example compares Al-Rimal and Al-Qadisiyah. The center button swaps their positions. The district outlines use the existing simplified local map data.

Edit assumptions applies the same area, one-time fees, annual expenses and vacancy to both districts. Hover or focus a month to preview net yields. Click or press Enter to apply it. The difference is calculated from unrounded yields in percentage points. Export CSV saves both scenarios in comparison order. Analyze opens the selected district with the same inputs.

The comparison page, browser interactions and tests are AI-assisted. All property estimates and vacancy calculations call the existing project.py functions.
