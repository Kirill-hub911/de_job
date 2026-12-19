import csv
import os
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg import sql

load_dotenv()

CONN = dict(
    host="localhost",
    port=5433,
    dbname=os.environ["PG_DB"],
    user=os.environ["PG_USER"],
    password=os.environ["PG_PASSWORD"],
)


def load_file(path: Path) -> int:
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)

    cols = sql.SQL(", ").join(sql.Identifier(c) for c in header)
    col_defs = sql.SQL(", ").join(
        sql.SQL("{} TEXT").format(sql.Identifier(c)) for c in header
    )

    with psycopg.connect(**CONN) as conn:
        with conn.cursor() as cur:
            cur.execute(
                sql.SQL(
                    "CREATE TABLE IF NOT EXISTS raw.checks ("
                    "{}, _source_file TEXT, "
                    "_loaded_at TIMESTAMPTZ DEFAULT now())"
                ).format(col_defs)
            )
            cur.execute(
                "DELETE FROM raw.checks WHERE _source_file = %s", (path.name,)
            )
            copy_sql = sql.SQL(
                "COPY raw.checks ({}, _source_file) FROM STDIN"
            ).format(cols)
            with cur.copy(copy_sql) as copy:
                for row in rows:
                    copy.write_row(row + [path.name])
    return len(rows)


if __name__ == "__main__":
    file_path = Path(sys.argv[1])
    n = load_file(file_path)
    print(f"Загружено {n} строк из {file_path.name}")