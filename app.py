"""Run with py app.py, then open http://127.0.0.1:5000/."""
import csv
import json
from pathlib import Path
from io import StringIO
from statistics import median

from flask import Flask, Response, render_template, request
import project
from scenario import defaults, read_scenario
from analyzer import analyzer

app = Flask(__name__)
app.register_blueprint(analyzer)


@app.context_processor
def language():
    arabic = request.cookies.get("language") == "ar"
    return dict(ar=arabic, t=lambda en, arabic_text: arabic_text if arabic else en,
                district_names={n: info["ar"] if arabic else n
                                for n, info in project.NEIGHBORHOODS.items()})


def results(scenario):
    rows = []
    for name, info in project.NEIGHBORHOODS.items():
        row = project.assess_area(name, scenario["area"], scenario["fees"],
                                  scenario["expenses"], scenario["vacancy"])
        row.update(info)
        rows.append(row)
    return project.rank_matches(rows, "net_yield")


@app.get("/")
def overview():
    scenario = read_scenario()
    invalid = scenario is None
    scenario = scenario or defaults
    rows = results(scenario)
    medians = {key: median(row[key] for row in rows)
               for key in ("price", "annual_rent", "net_yield")}
    gross = project.rank_matches(rows, "gross_yield")
    return render_template("overview.html", rows=rows, gross=gross, scenario=scenario,
                           medians=medians, invalid=invalid), 400 if invalid else 200


@app.get("/explore")
def explore():
    scenario = read_scenario()
    invalid = scenario is None
    scenario = scenario or defaults
    path = Path(app.static_folder) / "geography" / "riyadh.json"
    districts = json.loads(path.read_text(encoding="utf-8"))
    return render_template("explore.html", rows=results(scenario), districts=districts,
                           scenario=scenario, invalid=invalid), 400 if invalid else 200


@app.get("/compare")
def compare():
    scenario = read_scenario()
    first = request.args.get("first", "Al-Rimal")
    second = request.args.get("second", "Al-Qadisiyah" if first != "Al-Qadisiyah" else "Al-Rimal")
    names = [first, second]
    if not scenario or first == second or any(n not in project.NEIGHBORHOODS for n in names):
        return render_template("invalid.html"), 400

    rows = []
    for name in names:
        row = project.assess_area(name, scenario["area"], scenario["fees"],
                                  scenario["expenses"], scenario["vacancy"])
        row.update(project.NEIGHBORHOODS[name])
        rows.append(row)
    if request.args.get("export") == "csv":
        return export_rows(rows, scenario, filename="BasiraIQ-comparison.csv")

    # Each point uses the same costs and size. Only vacant months change.
    for row in rows:
        row["curve"] = [project.stress_test(row["annual_rent"], month, scenario["expenses"],
                                             0, row["total_cost"])[1] for month in range(13)]
    values = [value for row in rows for value in row["curve"]]
    low, high = min(0, min(values)), max(0, max(values))
    for row in rows:
        row["heights"] = [100 * (value - low) / (high - low) for value in row["curve"]]
    path = Path(app.static_folder) / "geography" / "riyadh.json"
    shapes = {d["name"]: d["path"] for d in json.loads(path.read_text(encoding="utf-8"))
              if d["name"] in names}
    return render_template("compare.html", rows=rows, shapes=shapes, scenario=scenario,
                           first=first, second=second, zero=-100 * low / (high - low))


@app.get("/overview.csv")
def download():
    scenario = read_scenario()
    if scenario is None:
        return "Invalid scenario. Check the inputs on the overview page.", 400
    return export_rows(results(scenario), scenario)


def export_rows(rows, scenario, finder=None, filename="BasiraIQ.csv"):
    output = StringIO()
    writer = csv.writer(output)
    extra = []
    if finder:
        extra = ["Budget SAR", "Target %", "Stressed vacant months", "Stressed yield %", "Still qualifies"]
        if request.cookies.get("language") == "ar":
            extra = ["الميزانية بالريال", "العائد المستهدف %", "أشهر الشغور بعد الاختبار", "العائد بعد الاختبار %", "لا يزال مؤهلاً"]
    if request.cookies.get("language") == "ar":
        writer.writerow(["الحي بالإنجليزية", "الحي", "المساحة م²", "رسوم الشراء بالريال",
                         "المصاريف السنوية بالريال", "أشهر الشغور", "السعر بالريال",
                         "التكلفة الإجمالية بالريال", "الإيجار السنوي بالريال", "صافي الدخل بالريال",
                         "العائد الإجمالي %", "صافي العائد %", "فترة البيانات"] + extra)
    else:
        writer.writerow(["Neighborhood", "Arabic", "Area m2", "Fees SAR", "Expenses SAR/year",
                     "Vacant months", "Price SAR", "Total cost SAR", "Annual rent SAR",
                     "Net income SAR", "Gross yield %", "Net yield %", "Benchmark period"] + extra)
    for row in rows:
        extra = []
        if finder:
            stays = row["stays"]
            if request.cookies.get("language") == "ar":
                stays = "نعم" if stays else "لا"
            extra = [finder["budget"], finder["target"], finder["stress"], row["stressed"], stays]
        writer.writerow([row["name"], row["ar"], scenario["area"], scenario["fees"],
                         scenario["expenses"], scenario["vacancy"], row["price"],
                         row["total_cost"], row["annual_rent"], row["net_income"],
                         row["gross_yield"], row["net_yield"], "Oct 2025 - Sep 2026"] + extra)
    if finder:
        filename = "BasiraIQ-finder.csv"
    return Response("\ufeff" + output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={filename}"})


@app.get("/finder")
def finder():
    scenario = read_scenario()
    if scenario is None:
        return render_template("invalid.html"), 400
    vacancy = scenario["vacancy"]
    budget = project.validate_input(request.args.get("budget", "700000"), 0.01, 10**12)
    target = project.validate_input(request.args.get("target", "3"), 0, 10**12)
    stress = project.validate_input(request.args.get("stress", str(max(3, vacancy))), vacancy, 12, True)
    sort = request.args.get("sort", "net_yield")
    group = request.args.get("group", "all")
    if (None in (budget, target, stress) or sort not in ("net_yield", "net_income", "price")
            or group not in ("all", "kept", "lost")):
        return render_template("invalid.html"), 400

    rows = results(scenario)
    matches = project.rank_matches(project.find_matches(rows, budget, target), sort)
    after = results(dict(scenario, vacancy=stress))
    kept = project.find_matches(after, budget, target)
    lost = project.compare_results([r["name"] for r in matches], [r["name"] for r in kept])
    stressed_rates = {r["name"]: r["net_yield"] for r in after}
    for row in matches:
        row["stressed"] = stressed_rates[row["name"]]
        row["stays"] = row["name"] not in lost
    groups = {"all": matches, "kept": [r for r in matches if r["stays"]],
              "lost": [r for r in matches if not r["stays"]]}
    filters = dict(budget=budget, target=target, stress=stress, sort=sort, group=group)
    if request.args.get("export") == "csv":
        return export_rows(groups[group], scenario, filters)
    template = "shortlist.html" if request.headers.get("X-Results") else "finder.html"
    return render_template(template, scenario=scenario, filters=filters, groups=groups,
                           total=len(rows)), 200, {"Vary": "Cookie, X-Results", "Cache-Control": "no-store"}


if __name__ == "__main__":
    app.run()
