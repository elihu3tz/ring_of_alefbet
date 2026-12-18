from math import factorial

N = range(4)
POWERS = {2**n for n in N}                 # {1, 2, 4, 8}
FACTORIALS = {factorial(n) for n in N}    # {1, 2, 6}

def decide_trigger(x: int) -> dict:
    is_power = x in POWERS
    is_factorial = x in FACTORIALS

    return {
        "value": x,
        "power": is_power,
        "factorial": is_factorial,
        "bool": is_power or is_factorial,
        "not_bool": not (is_power or is_factorial),
    }

while True:
    try:
        value = input("טריגר מספרי (Enter לסיום): ").strip()
    except EOFError:
        break

    if not value:
        break

    try:
        x = int(value)
    except ValueError:
        print("נדרש מספר שלם.")
        continue

    print(decide_trigger(x))
