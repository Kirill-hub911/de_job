-- Таблица clean.checks: одна строка = одна позиция чека, типы приведены
CREATE TABLE IF NOT EXISTS clean.checks (
    check_id     TEXT          NOT NULL,
    line_no      INTEGER       NOT NULL,
    check_ts     TIMESTAMP     NOT NULL,
    store_id     INTEGER       NOT NULL,
    sku          TEXT          NOT NULL,
    qty          INTEGER       NOT NULL CHECK (qty > 0),
    price        NUMERIC(12,2) NOT NULL CHECK (price >= 0),
    line_amount  NUMERIC(14,2) GENERATED ALWAYS AS (qty * price) STORED,
    check_date   DATE          GENERATED ALWAYS AS (check_ts::date) STORED,
    _source_file TEXT,
    PRIMARY KEY (check_id, line_no)
);

-- Убираем этот день и собираем его заново
DELETE FROM clean.checks
WHERE _source_file = 'checks_' || %(day)s || '.csv';

INSERT INTO clean.checks (check_id, line_no, check_ts, store_id, sku, qty, price, _source_file)
SELECT
    check_id,
    line_no::integer,
    check_ts::timestamp,
    store_id::integer,
    sku,
    qty::integer,
    price::numeric(12,2),
    _source_file
FROM raw.checks
WHERE _source_file = 'checks_' || %(day)s || '.csv'
  AND check_id <> ''
  AND line_no  ~ '^[1-9]\d*$'
  AND check_ts ~ '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}'
  AND store_id ~ '^\d+$'
  AND sku <> ''
  AND qty      ~ '^[1-9]\d*$'
  AND price    ~ '^\d+(\.\d+)?$';