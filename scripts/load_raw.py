import csv
import io
import os
import sys

import psycopg
from dotenv import load_dotenv
from psycopg import sql

from upload_s3 import BUCKET, get_client

load_dotenv()

CONN = dict(
    host=os.getenv("PG_HOST", "localhost"),
    port=int(os.getenv("PG_PORT", "5433")),
    dbname=os.environ["PG_DB"],
    user=os.environ["PG_USER"],
    password=os.environ["PG_PASSWORD"],
)


def read_rows_from_s3(day: str):
    key = f"checks/dt={day}/checks_{day}.csv"
    obj = get_client().get_object(Bucket=BUCKET, Key=key)
    text = obj["Body"].read().decode("utf-8")
    reader = csv.reader(io.StringIO(text, newline=""))
    header = next(reader)
    file_name = key.split("/")[-1]
    return file_name, header, list(reader)


def load_day(day: str) -> int:
    file_name, header, rows = read_rows_from_s3(day)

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
                "SELECT pg_advisory_xact_lock(hashtext(%s))", (file_name,)
            )
            cur.execute(
                "DELETE FROM raw.checks WHERE _source_file = %s", (file_name,)
            )
            copy_sql = sql.SQL(
                "COPY raw.checks ({}, _source_file) FROM STDIN"
            ).format(cols)
            with cur.copy(copy_sql) as copy:
                for row in rows:
                    copy.write_row(row + [file_name])
    return len(rows)


if __name__ == "__main__":
    day = sys.argv[1]
    n = load_day(day)
    print(f"Загружено {n} строк за {day}")