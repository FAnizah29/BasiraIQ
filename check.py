import copy
import json
import math
from pathlib import Path
import sys
import traceback

import project as p


def same(got, expected):
    if isinstance(expected, bool) or expected is None:
        return got is expected
    if isinstance(expected, (float, int)):
        return type(got) in (int, float) and math.isclose(got, expected, abs_tol=1e-7)
    if isinstance(expected, dict):
        return isinstance(got, dict) and all(k in got and same(got[k], v) for k, v in expected.items())
    if isinstance(expected, (list, tuple)):
        return type(got) == type(expected) and len(got) == len(expected) and all(
            same(a, b) for a, b in zip(got, expected))
    return got == expected


def check(label, got, expected):
    if not same(got, expected):
        raise AssertionError(f"{label}\n  Expected {expected!r}\n  Received {got!r}")


def data_check():
    source = Path(__file__).parent / "reference" / "BasiraIQ_Riyadh_20.json"
    records = json.loads(source.read_text(encoding="utf-8"))["neighborhoods"]
    check("District count", len(p.NEIGHBORHOODS), 20)
    for record in records:
        a = record["apartment"]
        name = record["name_en"]
        check(name, p.NEIGHBORHOODS.get(name), {
            "ar": record["name_ar"], "price_m2": a["zoad_sale_sar_m2"],
            "rent_m2": a["zoad_derived_rent_sar_m2_year"],
            "sales": a["zoad_sales"], "leases": a["zoad_leases"]})


def workflow():
    before = [p.assess_area(name, 120, 10000, 4000, 1) for name in p.NEIGHBORHOODS]
    after = [p.assess_area(name, 120, 10000, 4000, 3) for name in p.NEIGHBORHOODS]
    shortlist = p.find_matches(before, 700000, 3)
    stressed = p.find_matches(after, 700000, 3)
    check("Starting count", len(shortlist), 12)
    check("Top result", p.rank_matches(shortlist, "net_yield")[0]["name"], "Al-Dar Al-Baida")
    names = [item["name"] for item in stressed]
    check("Stress test (compare before rounding)", sorted(names),
          ["Al-Aziziyah", "Al-Dar Al-Baida", "Al-Janadriyah", "Al-Qadisiyah"])
    dropped = p.compare_results([item["name"] for item in shortlist], names)
    check("Dropped areas", len(dropped), 8)
    check("Al-Rimal falls below target", "Al-Rimal" in dropped, True)


A = dict(name="A", total_cost=700000, price=650000, net_yield=3, net_income=21000)
B = dict(name="B", total_cost=710000, price=640000, net_yield=4, net_income=28400)
C = dict(name="C", total_cost=600000, price=570000, net_yield=2.9999, net_income=17999.4)
D = dict(name="D", total_cost=300000, price=290000, net_yield=5, net_income=15000)
cases = [
    ("estimate_price", [
        ((120, 5535), 664200), ((80, 9619), 769520), ((72.5, 4000), 290000)]),
    ("estimate_rent", [
        ((120, 256), 30720), ((100, 431), 43100), ((82.5, 200), 16500)]),
    ("net_income", [
        ((30720, 1, 4000), 24160), ((30720, 3, 4000), 19040),
        ((12000, 0, 0), 12000), ((12000, 12, 1000), -1000)]),
    ("rental_yield", [
        ((5000, 100000), 5), ((24160, 674200), 3.583506377929398),
        ((-1200, 40000), -3), ((0, 450000), 0)]),
    ("assess_area", [
        (("Al-Rimal", 120, 10000, 4000, 1), dict(name="Al-Rimal", price=664200,
         annual_rent=30720, total_cost=674200, net_income=24160,
         gross_yield=4.625112917795845, net_yield=3.583506377929398)),
        (("Tuwaiq", 100, 0, 2000, 12), dict(name="Tuwaiq", price=442800,
         annual_rent=19600, total_cost=442800, net_income=-2000,
         gross_yield=4.426377597109304, net_yield=-0.45167118337850043))]),
    ("find_matches", [
        (([A, B, C, D], 700000, 3), [A, D]), (([], 900000, 4), []),
        (([A, B], 200000, 0), []), (([D, A], 700000, 3), [D, A])]),
    ("rank_matches", [
        (([A, B, C, D], "net_yield"), [D, B, A, C]),
        (([A, B, C, D], "net_income"), [B, A, C, D]),
        (([A, B, C, D], "price"), [D, C, B, A]), (([], "price"), [])]),
    ("stress_test", [
        ((30720, 3, 4000, 0, 674200), (19040, 2.8240878077721745)),
        ((24000, 2, 2000, 3000, 300000), (15000, 5)),
        ((12000, 12, 500, 500, 50000), (-1000, -2))]),
    ("vacancy_limit", [
        ((30720, 4000, 674200, 3), 2), ((12000, 0, 100000, 12), 0),
        ((12000, 0, 100000, 13), None), ((12000, 0, 100000, 0), 12),
        ((12000, 0, 100000, 5), 7)]),
    ("compare_results", [
        ((["C", "A", "B"], ["A", "D"]), ["C", "B"]),
        ((["Al-Rimal"], ["Al-Rimal"]), []), (([], []), [])]),
    ("validate_input", [
        ((" 3.5 ", 0), 3.5), (("0", 0, 12, True), 0), (("12", 0, 12, True), 12),
        (("12.5", 0, 12, True), None), (("2.2", 0, 12, True), None),
        (("13", 0, 12, True), None), (("abc", 0), None), (("-1", 0), None),
        (("inf", 0), None), (("nan", 0), None), (("", 1), None)])
]


def run(number):
    if number == 0:
        data_check()
    elif number == 12:
        workflow()
    else:
        name, examples = cases[number - 1]
        for args, expected in examples:
            result = getattr(p, name)(*copy.deepcopy(args))
            check(f"{name}{args}", result, expected)


def main():
    names = ["20 neighborhood records"] + [item[0] for item in cases] + ["20-area demo"]
    arg = sys.argv[1].lower() if len(sys.argv) > 1 else "next"
    if arg in ("all", "next"):
        numbers = range(len(names))
    elif arg.isdecimal() and 0 <= int(arg) < len(names):
        numbers = [int(arg)]
    else:
        print("Use py check.py, py check.py 1, or py check.py all (0=data, 12=demo).")
        return 2
    incomplete = 0
    errors = 0
    for number in numbers:
        label = f"{number:02}  {names[number]}"
        try:
            run(number)
        except NotImplementedError as task:
            incomplete += 1
            if str(task).startswith(f"{number:02} "):
                print("TODO  " + label)
            else:
                print(f"WAIT  {label} needs {task}")
            if arg == "next":
                print(f"Work in project.py, save, then run py check.py {number}.")
                break
        except AssertionError as error:
            print(f"FIX   {label}\n  {error}")
            errors += 1
            if arg == "next":
                break
        except Exception:
            print("ERROR " + label)
            traceback.print_exc()
            errors += 1
            if arg == "next":
                break
        else:
            print("PASS  " + label)
    if errors:
        return 1
    if incomplete:
        return 2
    print("Selected checks passed. Test the terminal menu separately.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
