from __future__ import annotations

import argparse
import sqlite3
from dataclasses import dataclass
from enum import StrEnum, auto
from pathlib import Path

DB_LOCK_TIMEOUT: float = 30.0


class Status(StrEnum):
    PENDING = auto()
    IN_PROGRESS = auto()
    DONE = auto()

    @staticmethod
    def from_str(data: str) -> Status:
        match data.strip().lower():
            case "pending":
                return Status.PENDING
            case "in_progress":
                return Status.IN_PROGRESS
            case "done":
                return Status.DONE
            case _:
                raise ValueError(f"Status.from_str got invalid input {data}.")


@dataclass
class Task:
    task_id: int
    status: Status

    @staticmethod
    def from_str(data: str) -> Task:
        words = data.split()
        try:
            task_id = int(words[0])
            status = Status.from_str(words[1])
        except IndexError:
            raise ValueError("Task.from_str assumes len(data.split()) >= 2.")

        return Task(task_id, status)

    def to_str(self) -> str:
        """
        Returns `str`. It's safe to call Task.from_str(to_str(task)).
        """
        return f"{self.task_id} {self.status}"


class LockExistsError(Exception):
    pass


class DbQueue:
    def __init__(self, path: Path):
        self.database: sqlite3.Connection = sqlite3.connect(
            path, timeout=DB_LOCK_TIMEOUT, isolation_level=None
        )

    def list_tasks(self, *, begin_transaction: bool = True) -> list[Task]:
        with self.database:
            if begin_transaction:
                _ = self.database.execute("BEGIN IMMEDIATE")
            cur = self.database.execute("SELECT task_id, status from Tasks")

        return [Task(task_id, status) for (task_id, status) in cur.fetchall()]

    def find_pending_task(self) -> Task | None:
        tasks = self.list_tasks()
        for task in tasks:
            if task.status == Status.PENDING:
                return task
        return None

    def get_and_start_pending_task(self) -> Task | None:
        with self.database:
            _ = self.database.execute("BEGIN IMMEDIATE")
            tasks = self.list_tasks(begin_transaction=False)

            pending_task: Task | None = None
            for task in tasks:
                if task.status == Status.PENDING:
                    pending_task = task
                    break

            if pending_task is None:
                return None

            _ = self.database.execute(
                "UPDATE Tasks SET status='in_progress' WHERE task_id=?",
                (pending_task.task_id,),
            )

        return pending_task

    def set_task_status(self, task: Task, new_status: Status):
        parameters = {"id": task.task_id, "status": str(new_status)}
        with self.database:
            _ = self.database.execute("BEGIN IMMEDIATE")
            _ = self.database.execute(
                "UPDATE Tasks SET status=:status WHERE task_id=:id", parameters
            )

    def new_task(self):
        with self.database:
            _ = self.database.execute("BEGIN IMMEDIATE")
            cur = self.database.execute("SELECT MAX(task_id) FROM Tasks")
            max_id = cur.fetchone()[0]

            if isinstance(max_id, int):
                new_id = max_id + 1
            else:
                new_id = 0

            parameters = {"id": new_id, "status": str(Status.PENDING)}

            _ = self.database.execute(
                "INSERT INTO Tasks VALUES (:id, :status)", parameters
            )


def parse_args():
    parser = argparse.ArgumentParser()
    _ = parser.add_argument("dbpath")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    connection = sqlite3.Connection(args.dbpath)

    with connection:
        connection.execute("CREATE TABLE Tasks (task_id INTEGER, status TEXT)")
