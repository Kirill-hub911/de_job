import os
import sys

import clickhouse_connect
from dotenv import load_dotenv

load_dotenv()

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS sales_lines
(
    check_id    String,
    line_no     UInt16,
    check_ts    DateTime,
    check_date  Date,
    store_id    UInt16,
    sku         LowCardinality(String),
    qty         UInt32,
    price       Decimal(12, 2),
    line_amount Decimal(14, 2)
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(check_date)
ORDER BY (store_id, check_date, check_id, line_no)
"""

DELETE_SQL = "DELETE FROM sales_lines WHERE check_date = %(day)s"

INSERT_SQL = """
INSERT INTO sales_lines
SELECT check_id, line_no, check_ts, check_date, store_id, sku, qty, price, line_amount
FROM postgresql('postgres:5432', %(pg_db)s, 'checks', %(pg_user)s, %(pg_password)s, 'clean')
WHERE check_date = %(day)s
"""


def load_day(day):
    client = clickhouse_connect.get_client(
        host=os.getenv("CH_HOST", "localhost"),
        port=8123,
        username=os.environ["CH_USER"],
        password=os.environ["CH_PASSWORD"],
        database="de_job",
    )
    params = {
        "day": day,
        "pg_db": os.environ["PG_DB"],
        "pg_user": os.environ["PG_USER"],
        "pg_password": os.environ["PG_PASSWORD"],
    }

    client.command(CREATE_SQL)
    client.command(DELETE_SQL, parameters=params)
    client.command(INSERT_SQL, parameters=params)

    result = client.query(
        "SELECT count(), sum(line_amount) FROM sales_lines WHERE check_date = %(day)s",
        parameters=params,
    )
    rows, revenue = result.result_rows[0]
    print(f"{day}: строк {rows}, выручка {revenue}")


if __name__ == "__main__":
    load_day(sys.argv[1])