"""거래를 한 행씩 출력하는 콘솔 테이블."""

from collections.abc import Iterable
from unicodedata import category, east_asian_width

from .models import Transaction


def printable(text: str) -> str:
    return "".join(character if character.isprintable() else repr(character)[1:-1] for character in text)


def display_width(text: str) -> int:
    width = 0
    for character in text:
        if category(character) not in {"Mn", "Me"}:
            width += 2 if east_asian_width(character) in {"F", "W"} else 1
    return width


def align(text: str, width: int, *, right: bool = False) -> str:
    padding = " " * max(0, width - display_width(text))
    return padding + text if right else text + padding


def print_transactions(records: Iterable[Transaction], categories: Iterable[str]) -> None:
    category_width = max(10, max((display_width(name) for name in categories), default=0))

    def format_row(transaction_id: str, date: str, kind: str, name: str, amount: str, memo: str, tags: str) -> str:
        cells = (align(transaction_id, 35), align(date, 10), align(kind, 7), align(name, category_width),
                 align(amount, 13, right=True), memo, tags)
        return " | ".join(cells)

    found = False
    for item in records:
        if not found:
            header = format_row("ID", "날짜", "타입", "카테고리", "금액(원)", "메모", "태그")
            print(header)
            print("-" * display_width(header))
            found = True
        print(format_row(printable(item.id), item.date, item.type, item.category, f"{item.amount:,}",
                         printable(item.memo), printable(", ".join(item.tags))))
    if not found:
        print("거래 데이터 없음")
