#!/usr/bin/env python3
"""Run all queries in PostgreSQL and save lossless CSV plus psql output."""
import csv
import io
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CONNECTION = ["-h", os.getenv("PGHOST", "/private/tmp/sql-hw01-socket"),
              "-p", os.getenv("PGPORT", "55432"),
              "-d", os.getenv("PGDATABASE", "hw01")]
if os.getenv("PGUSER"):
    CONNECTION += ["-U", os.environ["PGUSER"]]


def psql(sql, csv_mode=False):
    args = ["psql", "-X", "-v", "ON_ERROR_STOP=1", *CONNECTION,
            "-P", "pager=off"]
    if csv_mode:
        args += ["--csv"]
    return subprocess.run(args, input=sql, text=True, check=True,
                          capture_output=True, cwd=ROOT).stdout


def main():
    for d in ["results", "sql/queries", "sql/previews"]:
        (ROOT / d).mkdir(parents=True, exist_ok=True)
    source = (ROOT / "sql/05_queries.sql").read_text()
    starts = list(re.finditer(r"^-- Q(\d{2})\.", source, re.M))
    meta = []
    for index, match in enumerate(starts):
        n = match.group(1)
        end = starts[index + 1].start() if index + 1 < len(starts) else len(source)
        query = source[match.start():end].strip()
        body = query.rstrip(";")
        (ROOT / f"sql/queries/q{n}.sql").write_text(query + "\n")
        csv_text = psql(query, csv_mode=True)
        (ROOT / f"results/q{n}.csv").write_text(csv_text)
        (ROOT / f"results/q{n}.txt").write_text(psql(query))
        rows = list(csv.DictReader(io.StringIO(csv_text)))
        preview = (f"\\echo HW 01 / Q{n} / PostgreSQL\n"
                   f"\\echo Full result: {len(rows)} rows; preview: first 12 rows\n"
                   f"\\echo Full SQL: sql/queries/q{n}.sql\n"
                   f"SELECT * FROM (\n{body}\n) AS result LIMIT 12;\n")
        (ROOT / f"sql/previews/q{n}.psql").write_text(preview)
        meta.append({"query": n, "rows": len(rows), "columns": list(rows[0])
                     if rows else next(csv.reader(io.StringIO(csv_text))),
                     "preview": rows[:12]})
        print(f"Q{n}: {len(rows)} rows")
    (ROOT / "results/queries.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2))
    audit = psql((ROOT / "sql/02_profile.sql").read_text() + "\n" +
                 (ROOT / "sql/04_validate.sql").read_text())
    (ROOT / "results/audit.txt").write_text(audit)
    version = psql("SELECT version();")
    (ROOT / "results/version.txt").write_text(version)


if __name__ == "__main__":
    main()
