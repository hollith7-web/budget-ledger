"""명령 정의, 대화형 입력, 사용자 메시지와 종료 코드."""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Callable
from contextlib import closing
from decimal import Decimal
from functools import wraps
from itertools import islice
from pathlib import Path
from typing import ParamSpec

from .formatting import printable, print_transactions
from .diagnostics import log_execution, logger, measure_time
from .models import (
    DateWindow, LedgerError, TransactionDetails, TransactionFilter, positive_int, split_tags,
    valid_date, valid_month, valid_type,
)
from .service import LedgerService, require_category
from .storage import DataFiles

P = ParamSpec("P")
Command = Callable[[LedgerService, argparse.Namespace], None]
EDITABLE_FIELDS = ("date", "type", "category", "amount", "memo", "tags")


def handle_errors(function: Callable[P, int]) -> Callable[P, int]:
    @wraps(function)
    def wrapped(*args: P.args, **kwargs: P.kwargs) -> int:
        exit_code = 1
        try:
            return function(*args, **kwargs)
        except LedgerError as error:
            reason, hint = str(error), error.hint
        except (KeyboardInterrupt, EOFError) as error:
            reason, hint = "입력이 중단되었습니다.", "명령을 다시 실행하고 입력을 끝까지 완료하세요."
            exit_code = 130 if isinstance(error, KeyboardInterrupt) else 1
        except UnicodeDecodeError as error:
            reason, hint = f"UTF-8 데이터를 읽을 수 없습니다 ({error.reason}).", "파일을 UTF-8로 저장한 뒤 다시 시도하세요."
        except OSError as error:
            reason, hint = f"파일 또는 장치에 접근할 수 없습니다 ({error}).", "경로, 접근 권한, 여유 공간과 다른 프로그램에서 파일을 열었는지 확인하세요."
        except Exception as error:
            reason, hint = f"처리 중 오류가 발생했습니다 ({type(error).__name__}: {error}).", "입력과 저장 폴더를 확인한 뒤 다시 실행하세요."
        print(f"[오류] {printable(reason)}", file=sys.stderr)
        print(f"[힌트] {printable(hint)}", file=sys.stderr)
        return exit_code

    return wrapped


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise LedgerError(f"명령 또는 옵션이 올바르지 않습니다 ({message}).", f"{self.prog} --help로 사용법을 확인하세요.")


def date_window(args: argparse.Namespace, *, exporting: bool = False) -> DateWindow:
    start = valid_date(args.start) if args.start is not None else None
    end = valid_date(args.end) if args.end is not None else None
    month = valid_month(args.month) if exporting and args.month is not None else None
    if start and end and start > end:
        raise LedgerError("시작일이 종료일보다 늦습니다.", "--from을 --to와 같거나 이전인 날짜로 입력하세요.")
    if exporting and ((start is None) != (end is None) or (month is None and start is None)):
        raise LedgerError("내보내기에 조회 기간이 필요합니다.", "--month YYYY-MM 또는 --from YYYY-MM-DD --to YYYY-MM-DD를 지정하세요.")
    return DateWindow(start=start, end=end, month=month)


def available_categories(service: LedgerService) -> set[str]:
    categories = service.categories()
    if not categories:
        raise LedgerError("등록된 카테고리가 없습니다.", "category add로 하나 이상 등록한 뒤 다시 실행하세요.")
    return categories


def ask_details(categories: set[str]) -> TransactionDetails:
    type_value = valid_type(input("타입(income/expense): "))
    print(f"등록 카테고리: {', '.join(sorted(categories))}")
    category_name = require_category(input("카테고리: "), categories)
    amount = positive_int(input("금액(양수 정수): "), "금액")
    memo = input("메모(선택): ")
    tags = split_tags(input("태그(쉼표로 구분, 선택): "))
    return TransactionDetails(type_value, amount, category_name, memo, tags)


def add(service: LedgerService, args: argparse.Namespace) -> None:
    categories = available_categories(service)
    date_value = valid_date(input("날짜(YYYY-MM-DD): "))
    result = service.add(date_value, ask_details(categories))
    print(f"[저장 완료] id={result.id}")


def list_transactions(service: LedgerService, args: argparse.Namespace) -> None:
    limit = positive_int(args.limit, "조회 건수")
    with closing(service.repository.iter_transactions()) as rows:
        print_transactions(islice(rows, min(limit, sys.maxsize)), service.categories())


def search(service: LedgerService, args: argparse.Namespace) -> None:
    categories = service.categories()
    criteria = TransactionFilter(
        window=date_window(args),
        category=require_category(args.category, categories) if args.category is not None else None,
        type=valid_type(args.type) if args.type is not None else None,
        query=args.q,
        tag=args.tag.strip() if args.tag is not None else None,
    )
    with closing(service.search(criteria)) as rows:
        print_transactions(rows, categories)


def update(service: LedgerService, args: argparse.Namespace) -> None:
    changes = {key: getattr(args, key) for key in EDITABLE_FIELDS if getattr(args, key) is not None}
    transaction = service.update(args.id, changes)
    print(f"[수정 완료] id={transaction.id}")


def delete(service: LedgerService, args: argparse.Namespace) -> None:
    service.delete(args.id)
    print(f"[삭제 완료] id={args.id}")


def summary(service: LedgerService, args: argparse.Namespace) -> None:
    month = valid_month(args.month)
    top = positive_int(args.top, "순위 건수")
    report = service.summary(month, top)
    print(f"[{month} 월별 요약]")
    if report.count == 0:
        print("데이터 없음")
    print(f"총 수입: {report.income:,}원")
    print(f"총 지출: {report.expense:,}원")
    print(f"잔액: {report.balance:,}원")
    if report.budget is not None:
        used = Decimal(report.expense) * 100 / report.budget
        print(f"예산: {report.budget:,}원 (사용률 {used:.1f}%)")
        if report.expense > report.budget:
            print(f"[경고] 예산 초과 ({report.expense - report.budget:,}원)")
        else:
            print("예산 초과 아님")
    print(f"지출 TOP {top}")
    if not report.top_expenses:
        print("지출 데이터 없음")
    for rank, (category_name, amount) in enumerate(report.top_expenses, 1):
        print(f"{rank}) {category_name} {amount:,}원")


def set_budget(service: LedgerService, args: argparse.Namespace) -> None:
    month = valid_month(args.month)
    amount = positive_int(args.amount, "예산")
    service.set_budget(month, amount)
    print(f"[저장 완료] {month} 예산 {amount:,}원")


def get_budget(service: LedgerService, args: argparse.Namespace) -> None:
    month = valid_month(args.month)
    amount = service.budget(month)
    print(f"{month} 예산 미설정" if amount is None else f"{month} 예산: {amount:,}원")


def add_category(service: LedgerService, args: argparse.Namespace) -> None:
    name = service.add_category(input("카테고리명: "))
    print(f"[저장 완료] category={name}")


def list_categories(service: LedgerService, args: argparse.Namespace) -> None:
    categories = service.categories()
    if not categories:
        print("등록된 카테고리가 없습니다. category add로 먼저 등록하세요.")
    for name in sorted(categories):
        print(f"- {name}")


def remove_category(service: LedgerService, args: argparse.Namespace) -> None:
    name = service.remove_category(input("삭제할 카테고리명: "))
    print(f"[삭제 완료] category={name}")


def import_csv(service: LedgerService, args: argparse.Namespace) -> None:
    count = service.import_csv(args.source)
    print(f"[완료] imported={count}, skipped=0")


def export_csv(service: LedgerService, args: argparse.Namespace) -> None:
    count = service.export_csv(args.out, date_window(args, exporting=True))
    print(f"[완료] {printable(str(args.out))} ({count}건)")


def backup(service: LedgerService, args: argparse.Namespace) -> None:
    print(f"[백업 완료] {printable(str(service.backup()))}")


def add_rule(service: LedgerService, args: argparse.Namespace) -> None:
    categories = available_categories(service)
    day = positive_int(input("매월 일자(1~31): "), "반복 일자")
    if day > 31:
        raise LedgerError("반복 일자가 올바르지 않습니다.", "1~31 사이의 정수를 입력하세요.")
    rule = service.add_rule(day, ask_details(categories))
    print(f"[저장 완료] rule={rule.id}")


def list_rules(service: LedgerService, args: argparse.Namespace) -> None:
    rules = service.rules()
    if not rules:
        print("등록된 반복 규칙이 없습니다.")
    for rule in rules:
        details = rule.details
        print(f"{rule.id} | 매월 {rule.day}일 | {details.type} | {details.category} | {details.amount:,}원 | {printable(details.memo)} | {printable(', '.join(details.tags))}")


def remove_rule(service: LedgerService, args: argparse.Namespace) -> None:
    service.remove_rule(args.id)
    print(f"[삭제 완료] rule={args.id}")


def apply_rules(service: LedgerService, args: argparse.Namespace) -> None:
    created, skipped = service.apply_rules(args.month)
    print(f"[완료] 생성={created}건, 기존={skipped}건")


def command(subcommands: argparse._SubParsersAction, name: str, description: str, handler: Command | None = None) -> argparse.ArgumentParser:
    parser = subcommands.add_parser(name, help=description, description=description, allow_abbrev=False, add_help=False)
    parser.add_argument("--help", action="help", help="사용법 표시")
    if handler is not None:
        parser.set_defaults(handler=handler)
    return parser


def add_period(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--from", dest="start", metavar="YYYY-MM-DD", help="시작일 포함")
    parser.add_argument("--to", dest="end", metavar="YYYY-MM-DD", help="종료일 포함")


def add_month(parser: argparse.ArgumentParser, *, required: bool = True) -> None:
    parser.add_argument("--month", required=required, metavar="YYYY-MM", help="조회 또는 설정할 월")


def build_parser() -> Parser:
    parser = Parser(prog="python -m budget_app", description="나만의 용돈 기입장", allow_abbrev=False, add_help=False)
    parser.add_argument("--help", action="help", help="사용법 표시")
    parser.add_argument("--debug", action="store_true", help="실행 로그와 소요 시간을 stderr에 표시")
    parser.add_argument("--data-dir", type=Path, default=Path("data"), help="저장 폴더, 명령 앞에서 지정 (기본: ./data)")
    commands = parser.add_subparsers(title="명령", required=True, metavar="<command>")
    command(commands, "add", "대화형으로 거래 등록", add)
    listing = command(commands, "list", "최신순 거래 조회", list_transactions)
    listing.add_argument("--limit", default="20", metavar="N", help="최대 조회 건수 (기본: 20)")

    looking = command(commands, "search", "기간, 카테고리, 타입, 메모, 태그 검색", search)
    add_period(looking)
    looking.add_argument("--category", help="카테고리 이름")
    looking.add_argument("--type", metavar="TYPE", help="income 또는 expense")
    looking.add_argument("--q", help="메모에서 찾을 문자열")
    looking.add_argument("--tag", help="일치하는 태그 이름")

    editing = command(commands, "update", "ID로 거래 수정 (명시한 옵션만 수정)", update)
    editing.add_argument("--id", required=True, help="거래 ID")
    editing.add_argument("--date", metavar="YYYY-MM-DD", help="변경할 거래일")
    editing.add_argument("--type", metavar="TYPE", help="income 또는 expense")
    editing.add_argument("--category", help="등록된 카테고리 이름")
    editing.add_argument("--amount", metavar="N", help="양수 정수 금액")
    editing.add_argument("--memo", help="변경할 메모 (--memo= 로 비우기)")
    editing.add_argument("--tags", help="쉼표로 구분할 태그 (--tags= 로 비우기)")
    command(commands, "delete", "ID로 거래 삭제", delete).add_argument("--id", required=True, help="거래 ID")

    monthly = command(commands, "summary", "월별 집계와 예산 사용률", summary)
    add_month(monthly)
    monthly.add_argument("--top", default="5", metavar="N", help="지출 카테고리 순위 개수 (기본: 5)")

    budgets = command(commands, "budget", "월 예산 관리").add_subparsers(required=True, metavar="<action>")
    setting = command(budgets, "set", "해당 월 예산을 저장 또는 변경", set_budget)
    add_month(setting)
    setting.add_argument("--amount", required=True, metavar="N", help="양수 정수 예산")
    add_month(command(budgets, "get", "해당 월의 예산 조회", get_budget))

    categories = command(commands, "category", "카테고리 관리").add_subparsers(required=True, metavar="<action>")
    command(categories, "add", "대화형으로 카테고리 추가", add_category)
    command(categories, "list", "등록된 카테고리 조회", list_categories)
    command(categories, "remove", "대화형으로 미사용 카테고리 삭제", remove_category)

    importing = command(commands, "import", "UTF-8 CSV 가져오기", import_csv)
    importing.add_argument("--from", dest="source", type=Path, required=True, metavar="CSV", help="가져올 파일")
    exporting = command(commands, "export", "--month 또는 --from과 --to로 기간을 지정해 CSV 내보내기", export_csv)
    exporting.add_argument("--out", type=Path, required=True, metavar="CSV", help="생성할 파일")
    add_month(exporting, required=False)
    add_period(exporting)

    command(commands, "backup", "현재 데이터 파일을 타임스탬프가 붙은 ZIP에 보관", backup)
    recurring = command(commands, "recurring", "매월 반복 거래 관리").add_subparsers(required=True, metavar="<action>")
    command(recurring, "add", "대화형으로 반복 규칙 등록", add_rule)
    command(recurring, "list", "반복 규칙 조회", list_rules)
    command(recurring, "remove", "ID로 반복 규칙 삭제", remove_rule).add_argument("--id", required=True, help="반복 규칙 ID")
    add_month(command(recurring, "apply", "해당 월에 반복 거래 생성", apply_rules))
    return parser


@log_execution
@measure_time
def execute(args: argparse.Namespace) -> int:
    files = DataFiles(args.data_dir.resolve())
    with files.session():
        args.handler(LedgerService(files), args)
    return 0


@handle_errors
def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.debug:
        return execute(args)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    previous_level = logger.level
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    try:
        return execute(args)
    finally:
        logger.removeHandler(handler)
        logger.setLevel(previous_level)
        handler.close()
