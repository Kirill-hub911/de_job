import os
import sys

import clickhouse_connect
import psycopg
from dotenv import load_dotenv

load_dotenv()

STORES_EXPECTED = 5

PG_SQL = """
SELECT
    (SELECT count(*) FROM raw.checks WHERE _source_file = 'checks_' || %(day)s || '.csv'),
    (SELECT count(*) FROM clean.checks WHERE check_date = %(day)s::date),
    (SELECT count(DISTINCT store_id) FROM clean.checks WHERE check_date = %(day)s::date),
    (SELECT coalesce(sum(line_amount), 0) FROM clean.checks WHERE check_date = %(day)s::date),
    (SELECT coalesce(sum(revenue), 0) FROM mart.sales_daily WHERE sale_date = %(day)s::date)
"""

CH_SQL = "SELECT count(), sum(line_amount) FROM sales_lines WHERE check_date = %(day)s"


def read_postgres(day):
    with psycopg.connect(
        host=os.getenv("PG_HOST", "localhost"),
        port=int(os.getenv("PG_PORT", "5433")),
        dbname=os.environ["PG_DB"],
        user=os.environ["PG_USER"],
        password=os.environ["PG_PASSWORD"],
    ) as conn:
        return conn.execute(PG_SQL, {"day": day}).fetchone()


def read_clickhouse(day):
    client = clickhouse_connect.get_client(
        host=os.getenv("CH_HOST", "localhost"),
        port=8123,
        username=os.environ["CH_USER"],
        password=os.environ["CH_PASSWORD"],
        database="de_job",
    )
    return client.query(CH_SQL, parameters={"day": day}).result_rows[0]


def check_day(day):
    raw_rows, clean_rows, stores, clean_sum, mart_sum = read_postgres(day)
    ch_rows, ch_sum = read_clickhouse(day)

    checks = [
        ("день не пустой", clean_rows > 0, f"строк {clean_rows}"),
        ("все магазины на месте", stores == STORES_EXPECTED, f"{stores} из {STORES_EXPECTED}"),
        ("raw = clean, строки", raw_rows == clean_rows, f"{raw_rows} и {clean_rows}"),
        ("clean = mart, выручка", clean_sum == mart_sum, f"{clean_sum} и {mart_sum}"),
        ("clean = ClickHouse, строки", clean_rows == ch_rows, f"{clean_rows} и {ch_rows}"),
        ("clean = ClickHouse, выручка", clean_sum == ch_sum, f"{clean_sum} и {ch_sum}"),
    ]

    failed = 0
    for name, ok, details in checks:
        print(f"{'OK    ' if ok else 'ОШИБКА'} {name}: {details}")
        if not ok:
            failed += 1
    return failed


if __name__ == "__main__":
    failed = check_day(sys.argv[1])
    if failed:
        sys.exit(f"Не прошло проверок: {failed}")