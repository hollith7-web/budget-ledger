"""거래 CSV의 열 구성, 행 검증과 내보내기."""

import csv
from collections.abc import Iterable, Iterator
from pathlib import Path

from .models import LedgerError, Transaction, TransactionDetails, require_category, valid_date
from .storage import atomic_path

CSV_REQUIRED = ("date", "type", "category", "amount")
CSV_COLUMNS = (*CSV_REQUIRED, "memo", "tags")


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
                details = TransactionDetails.from_input(
                    row["type"], row["category"], row["amount"], row.get("memo") or "", row.get("tags") or "",
                )
                require_category(details.category, categories)
                yield Transaction.create(valid_date(row["date"]), details)
        except LedgerError as error:
            raise LedgerError(f"CSV {reader.reader.line_num or 1}행. {error}", error.hint) from None
        except csv.Error as error:
            raise LedgerError(f"CSV {reader.reader.line_num or 1}행을 해석할 수 없습니다 ({error}).", "올바른 UTF-8 CSV인지 확인하고 셀의 큰따옴표를 짝지으세요.") from None


def write_csv(target: Path, rows: Iterable[Transaction]) -> int:
    count = 0
    with atomic_path(target) as staged:
        with staged.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(CSV_COLUMNS)
            for row in rows:
                writer.writerow((row.date, row.type, row.category, row.amount, row.memo, ",".join(row.tags)))
                count += 1
    return count
