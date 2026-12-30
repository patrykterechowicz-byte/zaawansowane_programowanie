import argparse
from pathlib import Path

from task import DbQueue


def parse_args():
    parser = argparse.ArgumentParser()
    _ = parser.add_argument("db_path")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    print("[producer] Appending new task")
    db = DbQueue(Path(args.db_path))
    db.new_task()
