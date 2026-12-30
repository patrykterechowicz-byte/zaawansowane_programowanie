import argparse
from pathlib import Path
from random import randint
from time import sleep

from task import DbQueue, Status


def parse_args():
    parser = argparse.ArgumentParser()
    _ = parser.add_argument("db_path")
    return parser.parse_args()


def loop(db: DbQueue):
    while True:
        sleep(randint(1, 5))
        task = db.get_and_start_pending_task()
        if task is None:
            continue
        sleep(30)
        db.set_task_status(task, Status.DONE)


if __name__ == "__main__":
    args = parse_args()
    print("[consumer] Starting consumer.py")
    db = DbQueue(Path(args.db_path))
    loop(db)
