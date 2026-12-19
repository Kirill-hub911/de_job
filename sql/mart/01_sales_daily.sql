CREATE TABLE IF NOT EXISTS mart.sales_daily (
    sale_date  DATE    NOT NULL,
    store_id   INTEGER NOT NULL,
    checks_cnt INTEGER NOT NULL,        -- сколько чеков
    lines_cnt  INTEGER NOT NULL,        -- сколько позиций
    items_qty  INTEGER NOT NULL,        -- сколько единиц товара
    revenue    NUMERIC(16,2) NOT NULL,  -- выручка
    PRIMARY KEY (sale_date, store_id)
);

INSERT INTO mart.sales_daily (sale_date, store_id, checks_cnt, lines_cnt, items_qty, revenue)
SELECT
    check_date,
    store_id,
    count(DISTINCT check_id),
    count(*),
    sum(qty),
    sum(line_amount)
FROM clean.checks
GROUP BY check_date, store_id
ON CONFLICT (sale_date, store_id) DO UPDATE SET
    checks_cnt = EXCLUDED.checks_cnt,
    lines_cnt  = EXCLUDED.lines_cnt,
    items_qty  = EXCLUDED.items_qty,
    revenue    = EXCLUDED.revenue;