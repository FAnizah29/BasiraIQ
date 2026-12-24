"""One-apartment scenarios. All investment math is performed in Python."""
from io import StringIO
import csv
from flask import Response, Blueprint, render_template, request
import project
from scenario import read_scenario

analyzer = Blueprint("analyzer", __name__)


def analyze(name, scenario, price=None, rent=None, target=3):
    estimates = project.assess_area(name, scenario["area"], scenario["fees"],
                                   scenario["expenses"], scenario["vacancy"])
    if price is None:
        price = estimates["price"]
    if rent is None:
        rent = estimates["annual_rent"]
    expenses = scenario["expenses"]
    cost = price + scenario["fees"]
    income = project.net_income(rent, scenario["vacancy"], expenses)
    rate = project.rental_yield(income, cost)
    curve = []
    for months in range(13):
        net = project.net_income(rent, months, expenses)
        curve.append(project.rental_yield(net, cost))
    return dict(estimates=estimates, price=price, rent=rent, cost=cost, income=income,
                gross=project.rental_yield(rent, price), rate=rate, target=target,
                loss=rent - project.net_income(rent, scenario["vacancy"], 0),
                passed=project.meets_target(rate, target), curve=curve,
                limit=project.vacancy_limit(rent, expenses, cost, target))


@analyzer.get("/analyzer")
def property_page():
    scenario = read_scenario()
    name = request.args.get("district", "Al-Rimal")
    overrides = {}
    for key in ("price", "rent", "target"):
        text = request.args.get(key, "3" if key == "target" else "")
        if not text and key != "target":
            continue
        value = project.validate_input(text, 0.01 if key == "price" else 0, 10**12)
        if value is None:
            return render_template("invalid.html"), 400
        overrides[key] = value
    if not scenario or name not in project.NEIGHBORHOODS:
        return render_template("invalid.html"), 400
    data = analyze(name, scenario, **overrides)
    if request.args.get("export") == "csv":
        output = StringIO()
        writer = csv.writer(output)
        arabic = request.cookies.get("language") == "ar"
        labels = {"Neighborhood":"الحي", "Area m2":"المساحة بالمتر المربع",
                  "Purchase fees":"رسوم الشراء", "Annual expenses":"المصاريف السنوية",
                  "Vacant months":"أشهر الشغور", "Purchase price":"سعر الشراء",
                  "Annual rent":"الإيجار السنوي", "Total cost":"التكلفة الإجمالية",
                  "Annual net income":"صافي الدخل السنوي", "Gross yield %":"العائد الإجمالي %",
                  "Net yield %":"صافي العائد %", "Target %":"العائد المستهدف %",
                  "Meets target":"يحقق الهدف", "Vacancy limit":"الحد الأقصى لأشهر الشغور",
                  "Unreachable":"غير قابل للتحقق", "Oct 2025 - Sep 2026":"أكتوبر 2025 - سبتمبر 2026",
                  "SAR":"ريال سعودي", True:"نعم", False:"لا"}

        def line(fields):
            if arabic:
                fields = [labels.get(x, x) if type(x) in (str, bool) else x for x in fields]
            writer.writerow(fields)

        line(["BasiraIQ", "Oct 2025 - Sep 2026", "SAR"])
        line(["Neighborhood", name, project.NEIGHBORHOODS[name]["ar"]])
        line(["Area m2", scenario["area"]])
        line(["Purchase fees", scenario["fees"]])
        line(["Annual expenses", scenario["expenses"]])
        line(["Vacant months", scenario["vacancy"]])
        for key, label in [("price", "Purchase price"), ("rent", "Annual rent"),
                           ("cost", "Total cost"), ("income", "Annual net income"),
                           ("gross", "Gross yield %"), ("rate", "Net yield %"),
                           ("target", "Target %"), ("passed", "Meets target")]:
            line([label, data[key]])
        line(["Vacancy limit", data["limit"] if data["limit"] is not None else "Unreachable"])
        return Response("\ufeff" + output.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=BasiraIQ-property.csv"})
    template = "results.html" if request.headers.get("X-Results") else "analyzer.html"
    response = render_template(template, scenario=scenario, name=name, data=data,
                               areas=project.NEIGHBORHOODS, overrides=overrides)
    return response, 200, {"Cache-Control": "no-store", "Vary": "X-Results, Cookie"}
