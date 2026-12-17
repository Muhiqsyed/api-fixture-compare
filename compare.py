"""Compare two small, local JSON response fixtures."""
import argparse
import json
import sys
from decimal import Decimal


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate object key")
        obj[key] = value
    return obj


def invalid_constant(value):
    raise ValueError(f"non-JSON numeric constant: {value}")


def load(path):
    with open(path, "rb") as source:
        data = source.read(1_000_001)
    if len(data) > 1_000_000:
        raise ValueError("fixture exceeds 1,000,000 bytes")
    return json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_object,
                      parse_int=Decimal, parse_float=Decimal, parse_constant=invalid_constant)


def differences(expected, actual, path="$"):
    if type(expected) is not type(actual):
        yield f"TYPE CHANGED {path}"
    elif isinstance(expected, dict):
        for key in sorted(expected.keys() | actual.keys()):
            child = path + "[" + json.dumps(key) + "]"
            if key not in actual:
                yield f"MISSING {child}"
            elif key not in expected:
                yield f"UNEXPECTED {child}"
            else:
                yield from differences(expected[key], actual[key], child)
    elif isinstance(expected, list):
        for i, (left, right) in enumerate(zip(expected, actual)):
            yield from differences(left, right, f"{path}[{i}]")
        for i in range(min(len(expected), len(actual)), max(len(expected), len(actual))):
            yield f"{'MISSING' if i >= len(actual) else 'UNEXPECTED'} {path}[{i}]"
    elif expected != actual:
        yield f"VALUE CHANGED {path}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expected")
    parser.add_argument("actual")
    args = parser.parse_args()
    fixtures = []
    for label in ("expected", "actual"):
        try:
            fixtures.append(load(getattr(args, label)))
        except (OSError, ValueError, ArithmeticError, RecursionError) as exc:
            print(f"Cannot read {label} fixture: {exc}", file=sys.stderr)
            return 2
    try:
        changes = list(differences(*fixtures))
    except RecursionError:
        print("Cannot compare deeply nested fixtures", file=sys.stderr)
        return 2
    if changes:
        print("\n".join(changes))
        return 1
    print("Fixtures match.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
