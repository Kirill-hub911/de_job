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


def run_file(path: Path, day: str) -> None:
    query = path.read_text(encoding="utf-8")
    with psycopg.connect(**CONN, cursor_factory=psycopg.ClientCursor) as conn:
        cur = conn.execute(query, {"day": day})
        while True:
            print(cur.statusmessage)  # например, INSERT 0 2494
            if not cur.nextset():
                break


if __name__ == "__main__":
    file_path = Path(sys.argv[1])
    day = sys.argv[2]
    run_file(file_path, day)
    print(f"Выполнен {file_path} за {day}")