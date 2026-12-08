"""Check a query comparison sheet exported from the site against the bundled data.json.

Usage: python3 website/tools/check_export.py <export.json>
Exit 0 when the sheet's provenance and every query row match the data the site shipped with.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATHS = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    sheet = json.load(open(path))
    data_path = next(p for p in DATA_PATHS if os.path.exists(p))
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("bundled data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "kind", "queries"):
        if key not in sheet:
            problems.append(f"export lacks {key}")
    if problems:
        return problems
    if sheet["schema"] != 1 or sheet["kind"] != "pytond-query-comparison":
        problems.append("unexpected schema or kind")
    if sheet["data_sha256"] != data["data_sha256"]:
        problems.append("data_sha256 differs from the bundled data")
    if sheet["package_version"] != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    problems += [f"unknown claim id {c}" for c in sheet["claim_ids"] if c not in known]
    rows = {r["query"]: r for r in data["queries"]}
    if not 1 <= len(sheet["queries"]) <= 2:
        problems.append("a sheet holds one or two queries")
    for q in sheet["queries"]:
        ref = rows.get(q.get("query"))
        if ref is None:
            problems.append(f"unknown query {q.get('query')}")
            continue
        for k, v in ref.items():
            if q.get(k) != v:
                problems.append(f"{ref['query']}: {k} is {q.get(k)!r}, data says {v!r}")
        ratio = round(ref["unopt_ms"] / ref["opt_ms"], 1)
        if q.get("speedup") != ratio:
            problems.append(f"{ref['query']}: speedup {q.get('speedup')!r}, recomputed {ratio}")
    return problems


if __name__ == "__main__":
    found = main(sys.argv[1])
    for p in found:
        print("FAIL", p)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
