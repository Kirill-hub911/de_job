import csv
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

STORES = [1, 2, 3, 4, 5]
PRICES = {  # артикул: цена
    "SKU001": 320.0, "SKU002": 1490.0, "SKU003": 89.5, "SKU004": 2150.0,
    "SKU005": 45.0, "SKU006": 760.0, "SKU007": 12990.0, "SKU008": 199.0,
}


def generate_day(day, checks_per_store=200):
    random.seed(day)  # один и тот же день даёт одни и те же данные
    start = datetime.strptime(day, "%Y-%m-%d").replace(hour=9)
    rows = []
    for store_id in STORES:
        for n in range(1, checks_per_store + 1):
            check_id = f"{store_id}-{day}-{n:04d}"
            ts = start + timedelta(minutes=random.randint(0, 11 * 60))
            n_lines = random.randint(1, 4)  # позиций в чеке
            for line_no in range(1, n_lines + 1):
                sku = random.choice(list(PRICES))
                qty = random.randint(1, 5)
                rows.append([check_id, line_no, ts.strftime("%Y-%m-%d %H:%M"),
                             store_id, sku, qty, PRICES[sku]])
    return rows


if __name__ == "__main__":
    day = sys.argv[1] if len(sys.argv) > 1 else "2026-12-18"
    out = Path("data") / f"checks_{day}.csv"
    out.parent.mkdir(exist_ok=True)
    rows = generate_day(day)
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["check_id", "line_no", "check_ts", "store_id", "sku", "qty", "price"])
        writer.writerows(rows)
    print(f"{out}: {len(rows)} строк")