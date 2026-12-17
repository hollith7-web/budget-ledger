"""JSONL 스트리밍, 파일 교체, 데이터 디렉터리 잠금."""

from __future__ import annotations

import errno
import heapq
import json
import os
from collections.abc import Callable, Iterable, Iterator
from contextlib import ExitStack, closing, contextmanager
from dataclasses import asdict, dataclass
from itertools import islice
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from typing import BinaryIO, TypeVar

from .models import (
    LedgerError, RecurringRule, Transaction, field_int, field_text, valid_category, valid_month,
)

T = TypeVar("T")
SORT_CHUNK = 1024
MERGE_FAN_IN = 16


@contextmanager
def atomic_path(target: Path) -> Iterator[Path]:
    with NamedTemporaryFile(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent, delete=False) as temporary:
        staged = Path(temporary.name)
    try:
        yield staged
        with staged.open("r+b") as stream:
            os.fsync(stream.fileno())
        os.replace(staged, target)
    finally:
        staged.unlink(missing_ok=True)


def read_rows(path: Path, decode: Callable[[dict[str, object]], T]) -> Iterator[T]:
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError("JSON 객체가 필요합니다.")
                yield decode(row)
            except (ValueError, KeyError, LedgerError) as error:
                raise LedgerError(
                    f"{path.name} {line_number}행을 읽을 수 없습니다. {error}",
                    "데이터 폴더를 복사해 보존한 뒤 해당 행을 확인하거나 정상 백업으로 복구하세요.",
                ) from None


def write_rows(path: Path, rows: Iterable[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def replace_rows(path: Path, rows: Iterable[dict[str, object]]) -> None:
    with atomic_path(path) as staged:
        write_rows(staged, rows)


def lock_file(stream: BinaryIO) -> None:
    stream.seek(0)
    if os.name == "nt":
        import msvcrt

        msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)


@dataclass(frozen=True)
class DataFiles:
    directory: Path

    @property
    def transactions(self) -> Path:
        return self.directory / "transactions.jsonl"

    @property
    def categories(self) -> Path:
        return self.directory / "categories.jsonl"

    @property
    def budgets(self) -> Path:
        return self.directory / "budgets.jsonl"

    @property
    def recurring(self) -> Path:
        return self.directory / "recurring.jsonl"

    @property
    def records(self) -> tuple[Path, ...]:
        return self.transactions, self.categories, self.budgets, self.recurring

    @property
    def lock_path(self) -> Path:
        return self.directory / ".ledger.lock"

    @contextmanager
    def session(self) -> Iterator[None]:
        self.directory.mkdir(parents=True, exist_ok=True)
        with self.lock_path.open("a+b") as lock:
            try:
                lock_file(lock)
            except OSError as error:
                if error.errno not in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}:
                    raise
                raise LedgerError("다른 명령이 이 데이터 폴더를 사용 중입니다.", "진행 중인 명령이 끝난 뒤 다시 실행하세요.") from None
            for path in self.records:
                if not path.exists():
                    replace_rows(path, ())
            yield

    def check_csv_path(self, path: Path) -> None:
        reserved = (*self.records, self.lock_path)
        if path.resolve() in {item.resolve() for item in reserved}:
            raise LedgerError("데이터 파일은 CSV 경로로 사용할 수 없습니다.", "별도의 CSV 경로를 지정하세요.")


def newest_first(*streams: Iterable[Transaction]) -> Iterator[Transaction]:
    return heapq.merge(*streams, key=lambda transaction: transaction.order_key, reverse=True)


def write_transactions(path: Path, transactions: Iterable[Transaction]) -> None:
    write_rows(path, (asdict(transaction) for transaction in transactions))


class TransactionRepository:
    def __init__(self, path: Path) -> None:
        self.path = path

    def iter_transactions(self) -> Iterator[Transaction]:
        previous_key: tuple[str, str, str] | None = None
        with closing(read_rows(self.path, Transaction.from_row)) as rows:
            for transaction in rows:
                if previous_key is not None and transaction.order_key >= previous_key:
                    raise LedgerError("거래 저장 파일의 순서가 올바르지 않거나 동일한 거래가 반복됩니다.", "정상 백업으로 복구하거나 CSV로 작성해 import 하세요.")
                previous_key = transaction.order_key
                yield transaction

    def get(self, transaction_id: str) -> Transaction:
        with closing(self.iter_transactions()) as rows:
            for transaction in rows:
                if transaction.id == transaction_id:
                    return transaction
        raise LedgerError(f"해당 ID의 거래가 없습니다 ({transaction_id!r}).", "list 또는 search로 거래 ID를 확인하세요.")

    def rewrite(self, additions: Iterable[Transaction] = (), *, remove_id: str | None = None) -> None:
        with atomic_path(self.path) as staged:
            with closing(self.iter_transactions()) as existing:
                retained = (transaction for transaction in existing if transaction.id != remove_id)
                write_transactions(staged, newest_first(retained, additions))

    def merge_batch(self, transactions: Iterator[Transaction]) -> int:
        """잘못된 행이 하나라도 있으면 저장 파일을 교체하지 않는다."""
        with TemporaryDirectory(prefix=".import-", dir=self.path.parent) as directory:
            sequence = 0
            count = 0
            runs: list[Path] = []
            while chunk := list(islice(transactions, SORT_CHUNK)):
                run = Path(directory) / f"{sequence}.jsonl"
                chunk.sort(key=lambda transaction: transaction.order_key, reverse=True)
                write_transactions(run, chunk)
                runs.append(run)
                sequence += 1
                count += len(chunk)
            while len(runs) > MERGE_FAN_IN:
                merged_runs = []
                for offset in range(0, len(runs), MERGE_FAN_IN):
                    group = runs[offset:offset + MERGE_FAN_IN]
                    combined = Path(directory) / f"{sequence}.jsonl"
                    with ExitStack() as stack:
                        streams = [stack.enter_context(closing(read_rows(run, Transaction.from_row))) for run in group]
                        write_transactions(combined, newest_first(*streams))
                    for run in group:
                        run.unlink()
                    merged_runs.append(combined)
                    sequence += 1
                runs = merged_runs
            if runs:
                with ExitStack() as stack:
                    streams = [stack.enter_context(closing(read_rows(run, Transaction.from_row))) for run in runs]
                    self.rewrite(newest_first(*streams))
            return count


def decode_category(row: dict[str, object]) -> str:
    return valid_category(field_text(row, "name"))


def decode_budget(row: dict[str, object]) -> tuple[str, int]:
    return valid_month(field_text(row, "month")), field_int(row, "amount")


@dataclass(frozen=True)
class CategoryRepository:
    path: Path

    def all(self) -> set[str]:
        return set(read_rows(self.path, decode_category))

    def save(self, categories: set[str]) -> None:
        replace_rows(self.path, ({"name": name} for name in sorted(categories)))


@dataclass(frozen=True)
class BudgetRepository:
    path: Path

    def set(self, month: str, amount: int) -> int | None:
        budgets = dict(read_rows(self.path, decode_budget))
        previous = budgets.get(month)
        budgets[month] = amount
        replace_rows(self.path, ({"month": key, "amount": value} for key, value in sorted(budgets.items())))
        return previous

    def get(self, month: str) -> int | None:
        with closing(read_rows(self.path, decode_budget)) as budgets:
            for key, amount in budgets:
                if key == month:
                    return amount
        return None


@dataclass(frozen=True)
class RecurringRepository:
    path: Path

    def all(self) -> list[RecurringRule]:
        return list(read_rows(self.path, RecurringRule.from_row))

    def save(self, rules: Iterable[RecurringRule]) -> None:
        replace_rows(self.path, (rule.to_row() for rule in rules))
