from flask import request
import project

defaults = dict(area=120, fees=10000, expenses=4000, vacancy=1)


def read_scenario():
    values = {}
    for key, default in defaults.items():
        low = 0.01 if key == "area" else 0
        high = {"area": 10000, "vacancy": 12}.get(key, 10**12)
        raw = request.args.get(key, str(default))
        value = project.validate_input(raw, low, high, whole=(key == "vacancy"))
        if value is None:
            return None
        values[key] = value
    return values


