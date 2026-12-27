CREATE TABLE IF NOT EXISTS mart.sales_daily (
    sale_date  DATE    NOT NULL,
    store_id   INTEGER NOT NULL,
    checks_cnt INTEGER NOT NULL,        -- сколько чеков
    lines_cnt  INTEGER NOT NULL,        -- сколько позиций
    items_qty  INTEGER NOT NULL,        -- сколько единиц товара
    revenue    NUMERIC(16,2) NOT NULL,  -- выручка
    PRIMARY KEY (sale_date, store_id)
);

-- Убираем этот день и считаем его заново
DELETE FROM mart.sales_daily
WHERE sale_date = %(day)s::date;

INSERT INTO mart.sales_daily (sale_date, store_id, checks_cnt, lines_cnt, items_qty, revenue)
SELECT
    check_date,
    store_id,
    count(DISTINCT check_id),
    count(*),
    sum(qty),
    sum(line_amount)
FROM clean.checks
WHERE check_date = %(day)s::date
GROUP BY check_date, store_id;