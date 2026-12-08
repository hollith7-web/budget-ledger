"""도메인 모델과 CLI, CSV, JSONL에서 공유하는 값 검증."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from datetime import date, datetime, timezone
from typing import Literal
from uuid import uuid4

TransactionType = Literal["income", "expense"]


class LedgerError(Exception):
    def __init__(self, reason: str, hint: str) -> None:
        super().__init__(reason)
        self.hint = hint


def valid_date(value: str) -> str:
    value = value.strip()
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            raise ValueError
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise LedgerError(f"날짜가 올바르지 않습니다 ({value!r}).", "실제로 존재하는 날짜를 YYYY-MM-DD로 입력하세요. 예: 2024-02-29") from None


def valid_month(value: str) -> str:
    value = value.strip()
    try:
        return valid_date(f"{value}-01")[:7]
    except LedgerError:
        raise LedgerError(f"월이 올바르지 않습니다 ({value!r}).", "YYYY-MM 형식으로 입력하세요. 예: 2024-01") from None


def positive_int(value: str, field: str) -> int:
    try:
        if re.fullmatch(r"[0-9]+", value.strip()):
            number = int(value)
            if number > 0:
                return number
    except ValueError:
        pass
    raise LedgerError(f"{field} 값이 올바르지 않습니다 ({value!r}).", "0보다 큰 정수를 입력하세요. 예: 15000")


def valid_type(value: str) -> TransactionType:
    value = value.strip()
    if value == "income":
        return "income"
    if value == "expense":
        return "expense"
    raise LedgerError(f"지원하지 않는 거래 타입입니다 ({value!r}).", "수입은 income, 지출은 expense를 입력하세요.")


def valid_category(value: str) -> str:
    value = value.strip()
    if not value or not value.isprintable():
        raise LedgerError("카테고리 이름이 비어 있거나 제어 문자가 들어 있습니다.", "표시할 수 있는 이름을 입력하세요. 예: food")
    return value


def split_tags(value: str) -> tuple[str, ...]:
    tags = (tag.strip() for tag in value.split(","))
    return tuple(dict.fromkeys(tag for tag in tags if tag))


def field_text(row: dict[str, object], field: str) -> str:
    value = row[field]
    if not isinstance(value, str):
        raise ValueError(f"{field} 필드는 문자열이어야 합니다.")
    return value


def field_int(row: dict[str, object], field: str) -> int:
    value = row[field]
    if type(value) is not int or value <= 0:
        raise ValueError(f"{field} 필드는 양수 정수여야 합니다.")
    return value


@dataclass(frozen=True)
class TransactionDetails:
    type: TransactionType
    amount: int
    category: str
    memo: str = ""
    tags: tuple[str, ...] = ()

    @classmethod
    def from_row(cls, row: dict[str, object]) -> TransactionDetails:
        tags = row.get("tags", [])
        memo = row.get("memo", "")
        if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
            raise ValueError("tags 필드는 문자열 배열이어야 합니다.")
        if not isinstance(memo, str):
            raise ValueError("memo 필드는 문자열이어야 합니다.")
        return cls(
            valid_type(field_text(row, "type")),
            field_int(row, "amount"),
            valid_category(field_text(row, "category")),
            memo,
            tuple(tags),
        )


@dataclass(frozen=True, kw_only=True)
class Transaction(TransactionDetails):
    id: str
    date: str
    created_at: str

    @classmethod
    def create(cls, date_value: str, details: TransactionDetails, transaction_id: str | None = None) -> Transaction:
        return cls(
            details.type, details.amount, details.category, details.memo, details.tags,
            id=transaction_id or f"TX-{uuid4().hex}", date=date_value,
            created_at=datetime.now(timezone.utc).isoformat(timespec="microseconds"),
        )

    @classmethod
    def from_row(cls, row: dict[str, object]) -> Transaction:
        details = TransactionDetails.from_row(row)
        transaction_id = field_text(row, "id")
        if not transaction_id.strip():
            raise ValueError("거래 ID가 비어 있습니다.")
        return cls(
            details.type, details.amount, details.category, details.memo, details.tags,
            id=transaction_id, date=valid_date(field_text(row, "date")),
            created_at=field_text(row, "created_at") if "created_at" in row else "",
        )

    @property
    def order_key(self) -> tuple[str, str, str]:
        return self.date, self.created_at, self.id


@dataclass(frozen=True)
class RecurringRule:
    id: str
    day: int
    details: TransactionDetails

    @classmethod
    def from_row(cls, row: dict[str, object]) -> RecurringRule:
        day = field_int(row, "day")
        details = row["details"]
        if day > 31 or not isinstance(details, dict):
            raise ValueError("반복 규칙에는 1~31 사이의 일자와 거래 정보가 필요합니다.")
        return cls(field_text(row, "id"), day, TransactionDetails.from_row(details))

    def to_row(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class DateWindow:
    start: str | None = None
    end: str | None = None
    month: str | None = None

    def contains(self, value: str) -> bool:
        return (
            (self.start is None or value >= self.start)
            and (self.end is None or value <= self.end)
            and (self.month is None or value.startswith(self.month))
        )


@dataclass(frozen=True)
class TransactionFilter:
    window: DateWindow = DateWindow()
    category: str | None = None
    type: TransactionType | None = None
    query: str | None = None
    tag: str | None = None

    def matches(self, item: Transaction) -> bool:
        return (
            self.window.contains(item.date)
            and (self.category is None or self.category == item.category)
            and (self.type is None or self.type == item.type)
            and (self.query is None or self.query.casefold() in item.memo.casefold())
            and (self.tag is None or any(self.tag.casefold() == tag.casefold() for tag in item.tags))
        )
