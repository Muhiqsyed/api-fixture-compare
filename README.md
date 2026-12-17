# API Fixture Compare

AI-generated portfolio demo. Compare the JSON response a test expects with a saved result, without calling any endpoint. The samples show a fictional stationery catalogue.

## Run on Windows (PowerShell)

With Python 3.9+ installed, open this folder and run:

```powershell
py compare.py expected.json actual.json
$LASTEXITCODE
py -m unittest -v
```

The first command prints:

```text
UNEXPECTED $["count"]
VALUE CHANGED $["items"][0]["available"]
MISSING $["next"]
```

The sample comparison exits with 1 because it intentionally differs. A match exits with 0; invalid input exits with 2. Try `py compare.py expected.json expected.json` for a match.

Object field order does not matter; array order does. Paths start at the root (`$`). Values aren't printed. This demo compares only local UTF-8 JSON files up to 1 MB each, rejects duplicate keys, and doesn't validate a schema, inspect headers, or issue network requests. Use fictional or sanitized fixtures only.
