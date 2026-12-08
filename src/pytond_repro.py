"""Shared helpers: TPC-H loading, pandas reference, result comparison, timing.

The PyTond translator is unlicensed and lives in private/repos/pytond; it is imported from there,
never copied. Everything in this file is written for this package.
"""
import json
import math
import os
import statistics
import sys
import time

import duckdb
import numpy as np
import pandas as pd

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PYTOND = os.path.join(PKG, "private", "repos", "pytond")
CACHE = os.path.abspath(os.path.join(PKG, "..", "..", "cache", "datasets", "tpch-duckdb"))
SQL_DIR = os.path.join(PYTOND, "benchmark", "outputs", "tpch")
QUERIES = [f"q{i:02d}" for i in range(1, 23)]
TABLES = {"li": "lineitem", "ord": "orders", "cu": "customer", "pa": "part",
          "na": "nation", "su": "supplier", "ps": "partsupp", "re": "region"}


def pytond_schema():
    sys.path.insert(0, PYTOND)
    from benchmark.bench_1_datasets import data_context_original
    return data_context_original["database"]["tpch"]


def data_dir(sf):
    return os.path.join(CACHE, f"sf{sf}")


def generate(sf):
    """Write the eight TPC-H tables as parquet with the tpch extension of the running duckdb."""
    out = data_dir(sf)
    os.makedirs(out, exist_ok=True)
    con = duckdb.connect()
    con.execute("INSTALL tpch; LOAD tpch;")
    con.execute(f"CALL dbgen(sf={sf})")
    for table in TABLES.values():
        con.execute(f"COPY {table} TO '{out}/{table}.parquet' (FORMAT PARQUET)")
    con.close()
    return out


def connect(sf, threads=1):
    """In-memory DuckDB with PyTond's table names, column names and types, plus its empty_col."""
    schema = pytond_schema()
    con = duckdb.connect(database=":memory:")
    con.execute(f"PRAGMA threads={threads}")
    for short, table in TABLES.items():
        rel = schema[short]
        cols = ", ".join(f'"{c}" {t}' for c, t in zip(rel.cols, rel.types))
        con.execute(f"CREATE TABLE {short}({cols})")
        src = ", ".join(f'CAST("{c}" AS {t})' for c, t in zip(rel.cols[:-1], rel.types[:-1]))
        con.execute(f"INSERT INTO {short} SELECT {src}, NULL FROM read_parquet('{data_dir(sf)}/{table}.parquet')")
    return con


def frames(con):
    out = {}
    for short in TABLES:
        df = con.execute(f"SELECT * FROM {short}").df().drop(columns=["empty_col"])
        for c in df.columns:
            if df[c].dtype == object:
                df[c] = df[c].str.rstrip()
        out[short] = df
    return out


def pandas_queries(dfs):
    """Run the released pandas TPC-H code with the @pytond decorator turned into a no-op."""
    path = os.path.join(PYTOND, "benchmark", "workloads", "tpch.py")
    env = {"pd": pd, "np": np, "pytond": lambda *a, **k: (lambda f: f)}
    env.update(dfs)
    with open(path) as f:
        exec(compile(f.read(), path, "exec"), env)
    return {q: env[q] for q in QUERIES}


def read_sql(query, optimized):
    with open(os.path.join(SQL_DIR, f"{query}{'_opt' if optimized else ''}.sql")) as f:
        return f.read()


def normalize(df):
    if isinstance(df, (int, float, np.integer, np.floating)):
        df = pd.DataFrame([[df]])
    df = pd.DataFrame(df).reset_index(drop=True)
    df.columns = range(df.shape[1])
    for c in df.columns:
        col = df[c]
        if pd.api.types.is_datetime64_any_dtype(col):
            df[c] = col.dt.strftime("%Y-%m-%d")
        elif col.dtype == object:
            df[c] = col.map(lambda v: v.strip() if isinstance(v, str) else (v.strftime("%Y-%m-%d") if hasattr(v, "strftime") else v))
    return df


def agree(ref, got, rtol=1e-6, atol=1e-4):
    """Same shape, same order; numbers equal within tolerance, everything else equal as text.

    PyTond's SQL returns its generated row ID as the first column; the released runner drops the
    first column before comparing, and so does this check, but only when that column is named ID.
    """
    if isinstance(got, pd.DataFrame) and got.shape[1] and str(got.columns[0]).upper() == "ID":
        got = got.iloc[:, 1:]
    a, b = normalize(ref), normalize(got)
    if a.shape != b.shape:
        return False, f"shape {a.shape} vs {b.shape}"
    for c in a.columns:
        x, y = a[c], b[c]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            xv, yv = x.astype(float).fillna(0).to_numpy(), y.astype(float).fillna(0).to_numpy()
            if not np.allclose(xv, yv, rtol=rtol, atol=atol):
                return False, f"column {c} numeric mismatch"
        elif not (x.astype(str).to_numpy() == y.astype(str).to_numpy()).all():
            return False, f"column {c} value mismatch"
    return True, ""


def time_sql(con, sql, warmup=5, runs=5):
    for _ in range(warmup):
        con.execute(sql).fetchall()
    out = []
    for _ in range(runs):
        t = time.perf_counter()
        con.execute(sql).fetchall()
        out.append((time.perf_counter() - t) * 1000)
    return out


def time_py(fn, warmup=5, runs=5):
    for _ in range(warmup):
        fn()
    out = []
    for _ in range(runs):
        t = time.perf_counter()
        fn()
        out.append((time.perf_counter() - t) * 1000)
    return out


def operator_count(con, sql):
    """Physical operators in DuckDB's plan, counted from the JSON EXPLAIN output."""
    con.execute("PRAGMA explain_output='physical_only'")
    rows = con.execute("EXPLAIN (FORMAT JSON) " + sql).fetchall()
    plan = json.loads(rows[0][1])

    def walk(node):
        return 1 + sum(walk(ch) for ch in node.get("children", []))
    return sum(walk(n) for n in plan)


def geomean(xs):
    return math.exp(statistics.fmean(math.log(x) for x in xs))
