import os
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv()

CONN = dict(
    host=os.getenv("PG_HOST", "localhost"),
    port=int(os.getenv("PG_PORT", "5433")),
    dbname=os.environ["PG_DB"],
    user=os.environ["PG_USER"],
    password=os.environ["PG_PASSWORD"],
)


def run_file(path: Path) -> None:
    query = path.read_text(encoding="utf-8")
    with psycopg.connect(**CONN) as conn:
        cur = conn.execute(query)
        while True:
            print(cur.statusmessage)  # например, INSERT 0 2537
            if not cur.nextset():
                break


if __name__ == "__main__":
    file_path = Path(sys.argv[1])
    run_file(file_path)
    print(f"Выполнен {file_path}")