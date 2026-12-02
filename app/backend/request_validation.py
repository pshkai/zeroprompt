"""Strict options and JSON validation for connected routing."""
from decimal import Decimal
import json
WEIGHTS={"quality":None,"balanced":None,"economy":None}
CONSTRAINT_KEYS={"budget_usd","output_tokens","allowed_models","allowed_providers","manual_model","origin_preference"}

def decimal_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError(name + " must be a numeric value.")
    result = Decimal(str(value))
    if not result.is_finite() or result < 0:
        raise ValueError(name + " must be finite and nonnegative.")
    return result


def validate_options(constraints, priority):
    if not isinstance(priority, str) or priority not in WEIGHTS:
        raise ValueError("priority must be quality, balanced or economy.")
    if not isinstance(constraints, dict):
        raise ValueError("constraints must be an object.")
    if set(constraints) - CONSTRAINT_KEYS:
        raise ValueError("Unknown constraint fields: " + ", ".join(sorted(set(constraints) - CONSTRAINT_KEYS)))
    budget = decimal_number(constraints.get("budget_usd", Decimal(".05")), "budget_usd")
    output = constraints.get("output_tokens", 500)
    if type(output) is not int or not 1 <= output <= 32000:
        raise ValueError("output_tokens must be an integer between 1 and 32000.")
    origin = constraints.get("origin_preference", "all")
    if origin not in ("all", "us", "china"):
        raise ValueError("origin_preference must be all, us or china.")
    for name in ("allowed_models", "allowed_providers"):
        if name in constraints:
            values = constraints[name]
            if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
                raise ValueError(name + " must be a list of nonempty IDs.")
    manual = constraints.get("manual_model")
    if manual is not None and (not isinstance(manual, str) or not manual.strip()):
        raise ValueError("manual_model must be a nonempty ID or null.")
    return budget, output, origin, manual


def parse_json(text):
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:raise ValueError('Duplicate JSON field: '+key)
            result[key]=value
        return result
    def invalid(value):raise ValueError('Non-finite JSON number: '+value)
    return json.loads(text,parse_float=Decimal,parse_constant=invalid,object_pairs_hook=pairs)
