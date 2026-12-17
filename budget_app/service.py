"""거래, 카테고리, 예산, 가져오기·내보내기와 반복 거래 정책."""

from __future__ import annotations

import calendar
import logging
import sys
from collections.abc import Iterator
from contextlib import closing
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import islice
from pathlib import Path
from uuid import NAMESPACE_URL, uuid4, uuid5

from .backup import create_backup, protect_backup
from .csv_io import csv_transactions, write_csv
from .models import (
    DateWindow, LedgerError, RecurringRule, Transaction, TransactionDetails, TransactionFilter,
    positive_int, require_category, require_positive, split_tags, valid_category, valid_date, valid_month, valid_type,
)
from .storage import (
    BudgetRepository, CategoryRepository, DataFiles, RecurringRepository, TransactionRepository,
)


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

    @property
    def usage_rate(self) -> Decimal | None:
        if self.budget is None:
            return None
        return Decimal(self.expense) * 100 / self.budget

    @property
    def over_budget_by(self) -> int:
        return 0 if self.budget is None else max(0, self.expense - self.budget)


class LedgerService:
    def __init__(self, files: DataFiles) -> None:
        self.files = files
        self.repository = TransactionRepository(files.transactions)
        self.category_store = CategoryRepository(files.categories)
        self.budget_store = BudgetRepository(files.budgets)
        self.rule_store = RecurringRepository(files.recurring)

    def categories(self) -> set[str]:
        return self.category_store.all()

    def add_category(self, name: str) -> str:
        name = valid_category(name)
        categories = self.categories()
        if name in categories:
            raise LedgerError(f"이미 등록된 카테고리입니다 ({name!r}).", "category list에서 기존 이름을 확인하세요.")
        self.category_store.save(categories | {name})
        return name

    def remove_category(self, name: str) -> str:
        categories = self.categories()
        name = require_category(name, categories)
        with closing(self.repository.iter_transactions()) as transactions:
            if any(transaction.category == name for transaction in transactions):
                raise LedgerError(f"거래가 사용 중인 카테고리입니다 ({name!r}).", "search --category로 거래를 찾고 update --id ID --category 대체이름으로 등록된 카테고리에 옮기세요.")
        if any(rule.details.category == name for rule in self.rules()):
            raise LedgerError(f"반복 규칙이 사용 중인 카테고리입니다 ({name!r}).", "recurring list로 확인하고 관련 규칙을 삭제하세요.")
        self.category_store.save(categories - {name})
        return name

    def latest(self, limit: int) -> Iterator[Transaction]:
        limit = require_positive(limit, "조회 건수")
        with closing(self.repository.iter_transactions()) as rows:
            yield from islice(rows, min(limit, sys.maxsize))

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
        require_positive(top, "순위 건수")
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
        month = valid_month(month)
        previous = self.budget_store.set(month, require_positive(amount, "예산"))
        logging.getLogger("budget_app").debug("budget month=%s previous=%s new=%d", month, previous, amount)

    def budget(self, month: str) -> int | None:
        return self.budget_store.get(valid_month(month))

    def import_csv(self, source: Path) -> int:
        """반영 건수를 반환한다. 행 검증 실패 시 LedgerError와 함께 배치 전체를 취소한다."""
        self.files.check_csv_path(source)
        with closing(csv_transactions(source, self.categories())) as transactions:
            return self.repository.merge_batch(transactions)

    def export_csv(self, target: Path, window: DateWindow) -> int:
        self.files.check_csv_path(target)
        protect_backup(self.files, target)
        with closing(self.search(TransactionFilter(window=window))) as rows:
            return write_csv(target, rows)

    def backup(self) -> Path:
        return create_backup(self.files)

    def rules(self) -> list[RecurringRule]:
        return self.rule_store.all()

    def add_rule(self, day: int, details: TransactionDetails) -> RecurringRule:
        require_category(details.category, self.categories())
        rule = RecurringRule(f"RC-{uuid4().hex}", day, details)
        self.rule_store.save([*self.rules(), rule])
        return rule

    def remove_rule(self, rule_id: str) -> None:
        rules = self.rules()
        retained = [rule for rule in rules if rule.id != rule_id]
        if len(rules) == len(retained):
            raise LedgerError(f"해당 ID의 반복 규칙이 없습니다 ({rule_id!r}).", "recurring list로 반복 규칙 ID를 확인하세요.")
        self.rule_store.save(retained)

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
