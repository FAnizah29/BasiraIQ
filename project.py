import math
# get the price from the area and price per meter
def estimate_price(area, price_per_meter):
    return area * price_per_meter

# get yearly rent from the area and rent per meter
def estimate_rent(area, rent_per_meter):
    return area * rent_per_meter

# work out income after vacancy and expenses
def net_income(annual_rent, vacant_months, expenses):
    collected_rent = annual_rent * (12 - vacant_months) / 12
    net = collected_rent - expenses
    return net

# work out the rental yield from income and cost
def rental_yield(income, cost):
    yield_percentage = (income / cost) * 100
    return yield_percentage

# assess the area with costs and vacancy
def assess_area(name, area, fees, expenses, vacant_months):
    neighborhood = NEIGHBORHOODS[name]
    price_per_meter = neighborhood["price_m2"]
    rent_per_meter = neighborhood["rent_m2"]
    price = estimate_price(area, price_per_meter)
    total_cost = price + fees
    annual_rent = estimate_rent(area, rent_per_meter)
    net_income_value = net_income(annual_rent, vacant_months, expenses)
    gross_yield = rental_yield(annual_rent, price)
    net_yield = rental_yield(net_income_value, total_cost)

    return {
        "name": name,
        "price": price,
        "annual_rent": annual_rent,
        "total_cost": total_cost,
        "net_income": net_income_value,
        "gross_yield": gross_yield,
        "net_yield": net_yield
    }

# Allow tiny floating-point differences when the yield equals the target.
def meets_target(rate, target):
    return rate >= target or math.isclose(rate, target, rel_tol=0, abs_tol=1e-12)

# find matches that meet the budget and target
def find_matches(rows, budget, target):
    matches = []
    for row in rows:
        cost = row["total_cost"]
        within_budget = cost <= budget or math.isclose(cost, budget, rel_tol=0, abs_tol=1e-7)
        if within_budget and meets_target(row["net_yield"], target):
            matches.append(row)
    return matches

# rank the matches by the chosen option
def rank_matches(rows, by):
    descending = by != "price"
    return sorted(rows, key=lambda x: x[by], reverse=descending)

# check the yield after vacancy and repairs
def stress_test(annual_rent, vacant_months, expenses, repairs, total_cost):
    net_income_value = net_income(annual_rent, vacant_months, expenses + repairs)
    net_yield = rental_yield(net_income_value, total_cost)
    return net_income_value, net_yield

# find the vacancy limit for the target
def vacancy_limit(annual_rent, expenses, total_cost, target):
    for months in range(13):
        net_income_value = net_income(annual_rent, months, expenses)
        net_yield = rental_yield(net_income_value, total_cost)
        if not meets_target(net_yield, target):
            if months == 0:
                return None
            return months - 1
    return 12

# compare the results before and after
def compare_results(before, after):
    return [item for item in before if item not in after]


# check that the input is within the limits
def validate_input(text, minimum, maximum=None, whole=False):
    try:
        number = float(text)
        if not math.isfinite(number):
            return None
        if whole and not number.is_integer():
            return None
        if number < minimum or (maximum is not None and number > maximum):
            return None
        return int(number) if whole else number
    except ValueError:
        return None


NEIGHBORHOODS = {
    "Al-Malqa": {"ar": "الملقا", "price_m2": 9619, "rent_m2": 410, "sales": 145, "leases": 16439},
    "Al-Narjis": {"ar": "النرجس", "price_m2": 9223, "rent_m2": 394, "sales": 970, "leases": 18697},
    "Al-Rawdah": {"ar": "الروضة", "price_m2": 8327, "rent_m2": 287, "sales": 109, "leases": 7334},
    "Al-Arid": {"ar": "العارض", "price_m2": 8307, "rent_m2": 351, "sales": 486, "leases": 14184},
    "Al-Yasmin": {"ar": "الياسمين", "price_m2": 8239, "rent_m2": 377, "sales": 189, "leases": 9428},
    "Al-Munsiyah": {"ar": "المونسية", "price_m2": 7500, "rent_m2": 298, "sales": 325, "leases": 19191},
    "Al-Yarmuk": {"ar": "اليرموك", "price_m2": 6860, "rent_m2": 278, "sales": 279, "leases": 19816},
    "Al-Qairawan": {"ar": "القيروان", "price_m2": 6476, "rent_m2": 431, "sales": 291, "leases": 4636},
    "Al-Khaleej": {"ar": "الخليج", "price_m2": 5667, "rent_m2": 254, "sales": 53, "leases": 13400},
    "Al-Rimal": {"ar": "الرمال", "price_m2": 5535, "rent_m2": 256, "sales": 897, "leases": 21489},
    "Al-Qadisiyah": {"ar": "القادسية", "price_m2": 5360, "rent_m2": 268, "sales": 98, "leases": 7303},
    "Dhahrat Laban": {"ar": "ظهرة لبن", "price_m2": 5008, "rent_m2": 248, "sales": 500, "leases": 33726},
    "Tuwaiq": {"ar": "طويق", "price_m2": 4428, "rent_m2": 196, "sales": 393, "leases": 22665},
    "Al-Suwaidi": {"ar": "السويدي", "price_m2": 4210, "rent_m2": 192, "sales": 88, "leases": 4368},
    "Al-Janadriyah": {"ar": "الجنادرية", "price_m2": 4119, "rent_m2": 226, "sales": 599, "leases": 6710},
    "Al-Hazm": {"ar": "الحزم", "price_m2": 3842, "rent_m2": 184, "sales": 324, "leases": 5358},
    "Badr": {"ar": "بدر", "price_m2": 3640, "rent_m2": 177, "sales": 708, "leases": 12619},
    "Al-Aziziyah": {"ar": "العزيزية", "price_m2": 3601, "rent_m2": 192, "sales": 47, "leases": 16116},
    "Okaz": {"ar": "عكاظ", "price_m2": 3507, "rent_m2": 181, "sales": 246, "leases": 3740},
    "Al-Dar Al-Baida": {"ar": "الدار البيضاء", "price_m2": 3141, "rent_m2": 189, "sales": 196, "leases": 17201},
}

# let the user pick a neighborhood
def choose_area(exclude=None):
    names = list(NEIGHBORHOODS)
    for number, name in enumerate(names, 1):
        print(f"{number:2}. {name}")
    while True:
        raw = input("Neighborhood number (0 to go back): ").strip()
        if raw == "0":
            return None
        if raw in [str(i) for i in range(1, len(names) + 1)]:
            name = names[int(raw) - 1]
            if name != exclude:
                return name
        print("Choose a valid number and a different neighborhood for comparison.")

# show the selected neighborhood's market info
def explore():
    name = choose_area()
    if name is None:
        return
    info = NEIGHBORHOODS[name]
    print(f"\n{name} | Oct 2025 - Sep 2026 | Apartment benchmarks")
    print(f"Sale rate: {info['price_m2']:,} SAR/m²")
    print(f"Estimated annual rent: {info['rent_m2']:,} SAR/m²")
    print(f"Sales: {info['sales']:,} | Leases: {info['leases']:,}")
    print("Source: Zoad, Riyadh Q3 2026 report. Estimates are not property listings.")
    try:
        print(f"Gross yield: {rental_yield(info['rent_m2'], info['price_m2']):.2f}%")
    except NotImplementedError:
        print("Complete exercise 04 to display gross yield.")

# ask for a value or use the default
def ask(label, default, minimum=0, maximum=1_000_000_000_000, whole=False):
    while True:
        raw = input(f"{label} [{default}]: ").strip()
        if raw == "":
            return default
        try:
            number = validate_input(raw, minimum, maximum, whole)
        except NotImplementedError:
            print("Custom inputs need exercise 11. Press Enter for the demo value.")
            continue
        if number is not None:
            return number
        print(f"Invalid number. Enter a value from {minimum} to {maximum:,}.")

# show the price, income and yield for a match
def show_row(row):
    print(f"\n{row['name']} | SAR")
    print(f"Price {row['price']:,.2f} | Total cost {row['total_cost']:,.2f}")
    print(f"Annual rent {row['annual_rent']:,.2f} | Net income {row['net_income']:,.2f}")
    print(f"Gross yield {row['gross_yield']:.2f}% | Net yield {row['net_yield']:.4f}%")

# find areas that fit the budget and target
def search(area, fees, expenses, vacancy):
    budget = ask("Cash budget in SAR", 700000, 0.01)
    target = ask("Minimum net yield (%)", 3)
    modes = {"1": "net_yield", "2": "net_income", "3": "price"}
    mode = input("Sort: 1 yield, 2 net income, 3 lowest price [1]: ").strip() or "1"
    while mode not in modes:
        mode = input("Choose 1, 2 or 3: ").strip()
    rows = []
    for name in NEIGHBORHOODS:
        rows.append(assess_area(name, area, fees, expenses, vacancy))
    matches = find_matches(rows, budget, target)
    print(f"{len(matches)} of {len(rows)} neighborhoods qualify.")
    if not matches:
        print("Try a different size, budget or target.")
        return
    for row in rank_matches(matches, modes[mode]):
        print(f"{row['name']:<20} {row['price']:>12,.2f} SAR   "
              f"Net {row['net_income']:>10,.2f} SAR   {row['net_yield']:.4f}%")
    if input("Test more vacant months? (y/N): ").strip().lower() == "y":
        new_months = ask("New total vacant months", max(3, vacancy), vacancy, 12, True)
        stressed = []
        for name in NEIGHBORHOODS:
            stressed.append(assess_area(name, area, fees, expenses, new_months))
        kept = find_matches(stressed, budget, target)
        lost = compare_results([row["name"] for row in matches], [row["name"] for row in kept])
        print(f"{len(kept)} of {len(rows)} still qualify.")
        print("Still qualify:", ", ".join(row["name"] for row in kept) or "None")
        print("No longer qualify:", ", ".join(lost) or "None")

# run the feature the user chose
def run_feature(choice):
    if choice == "1":
        explore()
        return
    if choice != "3":
        name = choose_area()
        if name is None:
            return
    if choice == "4":
        other = choose_area(exclude=name)
        if other is None:
            return
    area = ask("Area in m²", 120, 0.01, 10_000)
    fees = ask("One-time purchase costs in SAR", 10000)
    expenses = ask("Annual expenses in SAR", 4000)
    vacancy = 0 if choice == "6" else ask("Vacant months (0-12)", 1, 0, 12, True)
    if choice == "3":
        search(area, fees, expenses, vacancy)
        return
    if choice == "2":
        info = NEIGHBORHOODS[name]
        price = ask("Purchase price or Enter for estimate", estimate_price(area, info["price_m2"]), 0.01)
        rent = ask("Annual rent or Enter for estimate", estimate_rent(area, info["rent_m2"]))
        net = net_income(rent, vacancy, expenses)
        show_row(dict(name=name, price=price, annual_rent=rent, total_cost=price + fees,
                      net_income=net, gross_yield=rental_yield(rent, price),
                      net_yield=rental_yield(net, price + fees)))
        return
    row = assess_area(name, area, fees, expenses, vacancy)
    show_row(row)
    if choice == "4":
        show_row(assess_area(other, area, fees, expenses, vacancy))
        return
    target = ask("Minimum net yield (%)", 3)
    if choice == "5":
        months = ask("Stressed vacant months", max(3, vacancy), vacancy, 12, True)
        repairs = ask("Extra repairs in SAR", 0)
        income, rate = stress_test(row["annual_rent"], months, expenses, repairs, row["total_cost"])
        print(f"Stressed net income {income:,.2f} SAR | Yield {rate:.4f}%")
        print("Meets target" if meets_target(rate, target) else "Below target")
    elif choice == "6":
        limit = vacancy_limit(row["annual_rent"], expenses, row["total_cost"], target)
        if limit is None:
            print("Target unreachable even at full occupancy.")
        else:
            print(f"Maximum vacancy: {limit} months. Minimum occupancy: {12-limit} months.")

# show the menu and run the selected option
def main():
    print("BasiraIQ | Riyadh apartments | Cash purchase scenarios")
    print("Press Enter at a bracketed prompt to use the sample value.")
    while True:
        print("\n1  Explore neighborhoods\n2  Analyze a property\n3  Find investments")
        print("4  Compare two areas\n5  Stress test\n6  Vacancy limit\n7  Exit")
        choice = input("Choose 1-7: ").strip()
        if choice == "7":
            break
        if choice not in ("1", "2", "3", "4", "5", "6"):
            print("Please enter one number from 1 to 7.")
            continue
        try:
            run_feature(choice)
        except NotImplementedError as task:
            print(f"Exercise {task} is unfinished. Open project.py to work on it.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nSession ended.")
