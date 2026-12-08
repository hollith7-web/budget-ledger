"""거래, 카테고리, 예산, 가져오기·내보내기와 반복 거래 정책."""

from __future__ import annotations

import calendar
import csv
import logging
from collections.abc import Iterator
from contextlib import closing
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from uuid import NAMESPACE_URL, uuid4, uuid5
from zipfile import ZIP_DEFLATED, ZipFile

from .models import (
    DateWindow, LedgerError, RecurringRule, Transaction, TransactionDetails, TransactionFilter,
    field_int, field_text, positive_int, split_tags, valid_category, valid_date, valid_month, valid_type,
)
from .storage import DataFiles, TransactionRepository, atomic_path, read_rows, replace_rows

CSV_REQUIRED = ("date", "type", "category", "amount")
CSV_COLUMNS = (*CSV_REQUIRED, "memo", "tags")


@dataclass
class MonthlySummary:
    count: int
    income: int
    expense: int
    top_expenses: list[tuple[str, int]]
    budget: int | None

    @property
    def balance(self) -> int:
        return self.income - self.expense


def decode_category(row: dict[str, object]) -> str:
    return valid_category(field_text(row, "name"))


def decode_budget(row: dict[str, object]) -> tuple[str, int]:
    return valid_month(field_text(row, "month")), field_int(row, "amount")


def require_category(name: str, categories: set[str]) -> str:
    name = valid_category(name)
    if name not in categories:
        raise LedgerError(f"등록되지 않은 카테고리입니다 ({name!r}).", "category list로 확인하거나 category add로 먼저 등록하세요.")
    return name


def csv_transactions(source: Path, categories: set[str]) -> Iterator[Transaction]:
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        try:
            headers = reader.fieldnames or []
            missing = set(CSV_REQUIRED).difference(headers)
            if missing:
                raise LedgerError(f"필수 CSV 열이 없습니다 ({', '.join(sorted(missing))}).", "date,type,category,amount 헤더를 포함하세요.")
            if len(set(headers)) != len(headers):
                raise LedgerError("CSV에 중복된 열 이름이 있습니다.", "각 열에 서로 다른 이름을 사용하세요.")
            for row in reader:
                if None in row or any(row[name] is None for name in CSV_REQUIRED):
                    raise LedgerError("CSV 열 개수가 올바르지 않습니다.", '누락된 값을 채우고 쉼표를 포함한 셀은 큰따옴표로 감싸세요.')
                details = TransactionDetails(
                    valid_type(row["type"]), positive_int(row["amount"], "금액"),
                    require_category(row["category"], categories), row.get("memo") or "",
                    split_tags(row.get("tags") or ""),
                )
                yield Transaction.create(valid_date(row["date"]), details)
        except LedgerError as error:
            raise LedgerError(f"CSV {reader.reader.line_num or 1}행. {error}", error.hint) from None
        except csv.Error as error:
            raise LedgerError(f"CSV {reader.reader.line_num or 1}행을 해석할 수 없습니다 ({error}).", "올바른 UTF-8 CSV인지 확인하고 셀의 큰따옴표를 짝지으세요.") from None


class LedgerService:
    def __init__(self, files: DataFiles) -> None:
        self.files = files
        self.repository = TransactionRepository(files.transactions)

    def categories(self) -> set[str]:
        return set(read_rows(self.files.categories, decode_category))

    def add_category(self, name: str) -> str:
        name = valid_category(name)
        categories = self.categories()
        if name in categories:
            raise LedgerError(f"이미 등록된 카테고리입니다 ({name!r}).", "category list에서 기존 이름을 확인하세요.")
        self.save_categories(categories | {name})
        return name

    def remove_category(self, name: str) -> str:
        categories = self.categories()
        name = require_category(name, categories)
        with closing(self.repository.iter_transactions()) as transactions:
            if any(transaction.category == name for transaction in transactions):
                raise LedgerError(f"거래가 사용 중인 카테고리입니다 ({name!r}).", "search --category로 거래를 찾고 update --id ID --category 대체이름으로 등록된 카테고리에 옮기세요.")
        if any(rule.details.category == name for rule in self.rules()):
            raise LedgerError(f"반복 규칙이 사용 중인 카테고리입니다 ({name!r}).", "recurring list로 확인하고 관련 규칙을 삭제하세요.")
        self.save_categories(categories - {name})
        return name

    def save_categories(self, categories: set[str]) -> None:
        replace_rows(self.files.categories, ({"name": name} for name in sorted(categories)))

    def add(self, date_value: str, details: TransactionDetails) -> Transaction:
        require_category(details.category, self.categories())
        transaction = Transaction.create(valid_date(date_value), details)
        self.repository.rewrite((transaction,))
        return transaction

    def update(self, transaction_id: str, changes: dict[str, str]) -> Transaction:
        current = self.repository.get(transaction_id)
        if not changes:
            raise LedgerError("수정할 항목이 없습니다.", "update --help에서 변경할 옵션을 확인하세요.")
        updated = replace(
            current,
            date=valid_date(changes.get("date", current.date)),
            type=valid_type(changes.get("type", current.type)),
            category=require_category(changes.get("category", current.category), self.categories()),
            amount=positive_int(changes["amount"], "금액") if "amount" in changes else current.amount,
            memo=changes.get("memo", current.memo),
            tags=split_tags(changes["tags"]) if "tags" in changes else current.tags,
        )
        self.repository.rewrite((updated,), remove_id=current.id)
        return updated

    def delete(self, transaction_id: str) -> None:
        current = self.repository.get(transaction_id)
        self.repository.rewrite(remove_id=current.id)

    def search(self, criteria: TransactionFilter) -> Iterator[Transaction]:
        """최신순 일치 거래를 전달한다. 저장 레코드가 손상되면 LedgerError가 발생한다."""
        with closing(self.repository.iter_transactions()) as transactions:
            for transaction in transactions:
                if criteria.matches(transaction):
                    yield transaction

    def summary(self, month: str, top: int) -> MonthlySummary:
        month = valid_month(month)
        criteria = TransactionFilter(window=DateWindow(month=month))
        income = expense = count = 0
        expenses: dict[str, int] = {}
        for transaction in self.search(criteria):
            count += 1
            if transaction.type == "income":
                income += transaction.amount
            else:
                expense += transaction.amount
                expenses[transaction.category] = expenses.get(transaction.category, 0) + transaction.amount
        ranking = sorted(expenses.items(), key=lambda item: (-item[1], item[0]))[:top]
        return MonthlySummary(count, income, expense, ranking, self.budget(month))

    def set_budget(self, month: str, amount: int) -> None:
        budgets = dict(read_rows(self.files.budgets, decode_budget))
        previous = budgets.get(month)
        budgets[month] = amount
        replace_rows(self.files.budgets, ({"month": key, "amount": value} for key, value in sorted(budgets.items())))
        logging.getLogger("budget_app").debug("budget month=%s previous=%s new=%d", month, previous, amount)

    def budget(self, month: str) -> int | None:
        with closing(read_rows(self.files.budgets, decode_budget)) as budgets:
            for key, amount in budgets:
                if key == month:
                    return amount
        return None

    def import_csv(self, source: Path) -> int:
        """반영 건수를 반환한다. 행 검증 실패 시 LedgerError와 함께 배치 전체를 취소한다."""
        self.files.check_csv_path(source)
        with closing(csv_transactions(source, self.categories())) as transactions:
            return self.repository.merge_batch(transactions)

    def export_csv(self, target: Path, window: DateWindow) -> int:
        self.files.check_csv_path(target)
        destination = target.resolve()
        if destination.parent == (self.files.directory / "backups").resolve() and destination.match("ledger_*.zip"):
            raise LedgerError("백업 ZIP을 CSV로 덮어쓸 수 없습니다.", "--out에 별도의 CSV 파일 이름을 지정하세요.")
        count = 0
        with atomic_path(target) as staged:
            with staged.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                # UTF-8 출력의 첫 행에는 고정된 교환 스키마 순서로 헤더를 쓴다.
                writer.writerow(CSV_COLUMNS)
                with closing(self.search(TransactionFilter(window=window))) as rows:
                    for row in rows:
                        writer.writerow((row.date, row.type, row.category, row.amount, row.memo, ",".join(row.tags)))
                        count += 1
        return count

    def backup(self) -> Path:
        folder = self.files.directory / "backups"
        folder.mkdir(exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
        path = folder / f"ledger_{timestamp}.zip"
        with atomic_path(path) as staged:
            with ZipFile(staged, "w", compression=ZIP_DEFLATED) as archive:
                for source in self.files.records:
                    archive.write(source, arcname=source.name)
        return path

    def rules(self) -> list[RecurringRule]:
        return list(read_rows(self.files.recurring, RecurringRule.from_row))

    def add_rule(self, day: int, details: TransactionDetails) -> RecurringRule:
        if not 1 <= day <= 31:
            raise LedgerError("반복 일자가 올바르지 않습니다.", "1~31 사이의 정수를 입력하세요.")
        require_category(details.category, self.categories())
        rule = RecurringRule(f"RC-{uuid4().hex}", day, details)
        replace_rows(self.files.recurring, (item.to_row() for item in [*self.rules(), rule]))
        return rule

    def remove_rule(self, rule_id: str) -> None:
        rules = self.rules()
        retained = [rule for rule in rules if rule.id != rule_id]
        if len(rules) == len(retained):
            raise LedgerError(f"해당 ID의 반복 규칙이 없습니다 ({rule_id!r}).", "recurring list로 반복 규칙 ID를 확인하세요.")
        replace_rows(self.files.recurring, (rule.to_row() for rule in retained))

    def apply_rules(self, month: str) -> tuple[int, int]:
        month = valid_month(month)
        year, month_number = map(int, month.split("-"))
        last_day = calendar.monthrange(year, month_number)[1]
        candidates = {
            f"TX-{uuid5(NAMESPACE_URL, f'budget_app:{rule.id}:{month}').hex}": rule
            for rule in self.rules()
        }
        if not candidates:
            return 0, 0
        with closing(self.repository.iter_transactions()) as rows:
            existing = {row.id for row in rows if row.id in candidates}
        categories = self.categories()
        pending = []
        for transaction_id, rule in candidates.items():
            if transaction_id not in existing:
                require_category(rule.details.category, categories)
                date_value = f"{month}-{min(last_day, rule.day):02}"
                pending.append(Transaction.create(date_value, rule.details, transaction_id))
        if pending:
            pending.sort(key=lambda transaction: transaction.order_key, reverse=True)
            self.repository.rewrite(pending)
        return len(pending), len(existing)
