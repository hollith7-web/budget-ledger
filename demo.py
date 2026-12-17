"""Peer review demo. Keep each run and question in its own demo-data folder."""
import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from statistics import median
from datetime import datetime
from typing import get_type_hints
from zipfile import ZipFile

from budget_app.formatting import display_width
from budget_app.models import LedgerError, Transaction, TransactionDetails, positive_int
from budget_app.service import LedgerService
from budget_app.storage import DataFiles

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "examples/january.csv"


def check(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def seed(folder: Path, *, import_sample: bool = True) -> None:
    files = DataFiles(folder)
    with files.session():
        service = LedgerService(files)
        for name in ("food", "transport", "rent", "salary"):
            service.add_category(name)
        if import_sample:
            check(service.import_csv(SAMPLE) == 5, "샘플 준비 실패")
        service.set_budget("2024-01", 500000)


class Demo:
    def __init__(self, folder: Path, step: bool, key: str):
        self.key = key
        self.step = step
        self.number = 0
        self.folder = folder
        self.data = folder / "ledger"
        seed(self.data, import_sample=key != "1-1")
        self.files = DataFiles(self.data)
        self.tx = self.files.transactions
        shutil.copyfile(SAMPLE, folder / "january.csv")

    def action(self, title: str, command: str, *, goal: str = "",
               fields: tuple[tuple[str, str], ...] = ()) -> None:
        if self.step and self.number:
            if input(f"\n[Enter] 다음 · {title}    [Q] 종료  ").strip().lower() == "q":
                raise SystemExit(0)
        self.number += 1
        print(f"\n{'─' * 64}\n  {self.key}   /   {self.number:02d}    {title}")
        if goal:
            print(f"  {goal}")
        print("─" * 64)
        print("\n[실행 명령]" if command.startswith("python ") else "\n[실행 코드]")
        print(command)
        if fields:
            print("\n[입력 데이터]")
            for name, value in fields:
                print("  " + name + " " * (14 - display_width(name)) + value)
        print("\n[실행 결과]", flush=True)

    @staticmethod
    def inputs(command: str, answers: str) -> tuple[tuple[str, str], ...]:
        if not answers:
            return ()
        if command.startswith("category "):
            return (("카테고리", answers),)
        first, kind, category, amount, memo, tags = answers.split("\n")
        day = ("반복일", f"매월 {first}일") if command == "recurring add" else ("거래일", first)
        return (day, ("거래 유형", {"expense": "지출 (expense)", "income": "수입 (income)"}[kind]),
                ("카테고리", {"food": "식비 (food)", "rent": "월세 (rent)"}.get(category, category)),
                ("금액", f"{int(amount):,}원"), ("메모", memo), ("태그", tags))

    def run(self, title: str, goal: str, command: str, answers: str = "", *, expected: str = "",
            error: bool = False, store: Path | None = None) -> str:
        relative = (store or self.data).relative_to(self.folder)
        args = ["-m", "budget_app", "--data-dir", str(relative), *command.split()]
        self.action(title + (" · 오류 시연" if error else ""),
                    "python " + subprocess.list2cmdline(args), goal=goal,
                    fields=self.inputs(command, answers))
        result = subprocess.run(
            [sys.executable, *args], cwd=self.folder,
            env={**os.environ, "PYTHONPATH": str(ROOT), "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"},
            input=answers + "\n" if answers else "", encoding="utf-8",
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        output = result.stdout
        # Piped stdin leaves CLI prompts concatenated. The labelled fields above replace them.
        visible = output
        if answers:
            marker = re.search(r"\[(?:저장 완료|삭제 완료|오류)\]", output)
            if marker:
                visible = output[marker.start():]
        lines = visible.rstrip().splitlines()
        narrow = self.key != "5-3" and any(
            line.startswith("TX-") and display_width(line) > shutil.get_terminal_size().columns
            for line in lines
        )
        for line in lines:
            # Keep the complete ID, memo and tags readable in a narrow console.
            if narrow and (line.startswith("ID ") or line.startswith("-----")):
                continue
            if narrow and line.startswith("TX-"):
                cells = [cell.strip() for cell in line.split(" | ", 6)]
                if len(cells) == 7:
                    item, day, kind, category, amount, memo, tags = cells
                    print(f"  {day}   {kind}   {category}   {amount}원")
                    print(f"  ID    {item}\n  메모  {memo}    태그  {tags}")
                    continue
            print(line)
        if result.returncode != int(error) or expected not in output:
            print(f"[검증 실패] 종료 코드 {result.returncode} · 기대한 출력 {expected!r}")
        check(result.returncode == int(error) and expected in output, f"예상과 다른 결과 · {command}")
        if error:
            check("[오류]" in output and "[힌트]" in output and "Traceback" not in output,
                  "오류 안내 형식을 확인하세요.")
        verdict = "예상한 오류와 해결 힌트 확인" if error else "정상 실행"
        print(f"\n[검증] {verdict}  ·  종료 코드 {result.returncode}")
        return output

    def test(self, name: str) -> None:
        args = ["-m", "unittest", "discover", "-s", "tests", "-k", name, "-v"]
        self.action("통합 테스트", "python " + " ".join(args), goal={
            "test_file_lock": "잠금 중에는 다른 명령을 차단하고 해제 후에는 허용하는지 확인합니다.",
            "test_atomic_replace": "파일 교체 실패 시 원본 보존과 임시 파일 정리를 확인합니다.",
            "test_search_combines": "여러 검색 조건을 만족하는 두 거래의 최신순 정렬을 확인합니다.",
            "test_update_delete_and_protection": "거래 수정 후 목록 순서와 카테고리 삭제 보호를 확인합니다.",
        }[name])
        result = subprocess.run([sys.executable, *args], cwd=ROOT, stderr=subprocess.STDOUT,
                                stdout=subprocess.PIPE, encoding="utf-8",
                                env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        if result.returncode != 0:
            print(result.stdout.rstrip())
        else:
            print(f"{name} · 테스트 1개 통과" if "Ran 1 test " in result.stdout else result.stdout.rstrip())
        print(f"[종료 코드] {result.returncode}")
        check(result.returncode == 0 and "Ran 1 test " in result.stdout, name)

    def q1_1(self):
        print("빈 거래 파일에서 시작해 8개 명령을 실행합니다. 추가한 간식비는 삭제합니다.")
        self.run(
            "CSV 가져오기", "1월 샘플 5건이 모두 등록되는지 확인합니다.",
            "import --from january.csv", expected="imported=5")
        saved = self.run(
            "거래 추가", "간식비 3,500원을 등록하고 새 거래 ID를 확인합니다.",
            "add", "2024-01-31\nexpense\nfood\n3500\n간식\ndemo", expected="id=TX-")
        tx = saved.split("id=")[-1].strip()
        self.run(
            "거래 수정", "방금 발급된 ID의 금액을 4,500원으로 바꿉니다.",
            f"update --id {tx} --amount 4500")
        self.run(
            "수정 결과 조회", "demo 태그로 검색해 변경한 금액을 확인합니다.",
            "search --tag demo", expected="4,500")
        self.run(
            "거래 삭제", "간식비 거래를 같은 ID로 삭제합니다.",
            f"delete --id {tx}")
        self.run(
            "삭제 결과 조회", "demo 태그로 다시 검색하면 거래가 없어야 합니다.",
            "search --tag demo", expected="데이터 없음")
        rows = self.run(
            "최신순 목록", "최근 3건의 날짜가 30일, 15일, 14일 순인지 확인합니다.",
            "list --limit 3")
        check(rows.index("01-30") < rows.index("01-15") < rows.index("01-14"), "목록 순서")
        self.run(
            "복합 검색", "식비 중 weekdays 태그와 점심 메모를 모두 가진 거래를 찾습니다.",
            "search --category food --tag weekdays --q 점심", expected="15,000")
        self.run(
            "월별 요약", "간식비 삭제 후 1월 지출이 215,000원인지 확인합니다.",
            "summary --month 2024-01 --top 3", expected="215,000")
        self.run(
            "기간별 내보내기", "1월 15일부터 30일까지의 거래 2건을 CSV로 저장합니다.",
            "export --from 2024-01-15 --to 2024-01-30 --out range.csv", expected="(2건)")
        check(len(self.tx.read_bytes().splitlines()) == 5, "잔여 거래 수")
        return "추가 → 4,500원 수정 → 삭제 후 원래 5건 · 1월 지출 215,000원 · 기간 내보내기 2건"

    def q1_2(self):
        print("각 명령은 새 프로세스에서 같은 시연 폴더를 엽니다.")
        self.action("Python · 저장 파일 확인", 'sorted(data.glob("*.jsonl"))')
        files = sorted(self.data.glob("*.jsonl"))
        for path in files:
            print(path.name, path.stat().st_size, "bytes")
        check(len(files) == 4, "저장 파일 수")
        self.run(
            "거래 유지", "다시 실행해 가장 최근 식비 30,000원을 확인합니다.",
            "list --limit 1", expected="30,000")
        self.run(
            "카테고리 유지", "재실행 후에도 food를 포함한 카테고리가 남아 있는지 봅니다.",
            "category list", expected="food")
        self.run(
            "예산 유지", "저장한 1월 예산 500,000원을 다시 읽습니다.",
            "budget get --month 2024-01", expected="500,000")
        return "JSONL 4개 · 재실행 후 거래, 카테고리, 예산 유지"

    def q1_3(self):
        self.run(
            "카테고리 추가", "연습용 카테고리를 등록합니다.",
            "category add", "practice")
        self.run(
            "등록 확인", "목록에 practice가 추가됐는지 확인합니다.",
            "category list", expected="practice")
        self.run(
            "미사용 카테고리 삭제", "거래에 쓰이지 않은 practice를 삭제합니다.",
            "category remove", "practice")
        self.run(
            "사용 중인 카테고리 보호", "기존 거래가 참조하는 food의 삭제가 거부돼야 합니다.",
            "category remove", "food", error=True, expected="사용 중")
        check("practice" not in self.run(
            "삭제 결과 조회", "practice는 사라지고 food는 남아야 합니다.",
            "category list", expected="food"), "삭제 실패")
        return "미사용 practice 삭제 · 거래에서 참조한 food 삭제 차단"

    def q1_4(self):
        for amount, rate in [(500000, "43.0%"), (215000, "100.0%"), (200000, "107.5%")]:
            self.run(
                "월 예산 설정", f"1월 예산을 {amount:,}원으로 설정합니다.",
                f"budget set --month 2024-01 --amount {amount}")
            report = self.run(
                "예산 사용률 확인", f"같은 지출 215,000원에서 사용률 {rate}와 초과 경고 여부를 확인합니다.",
                "summary --month 2024-01 --top 3", expected=rate)
            check(("[경고]" in report) == (amount < 215000), "경고 경계")
        return "100%까지 경고 없음 · 107.5%에서 15,000원 초과"

    def q1_5(self):
        self.run(
            "점심 거래 내보내기", "쉼표가 포함된 메모와 태그가 있는 한 건을 CSV로 저장합니다.",
            "export --out lunch.csv --from 2024-01-15 --to 2024-01-15", expected="(1건)")
        self.action("Python · 내보낸 파일 확인", 'Path("lunch.csv").read_text(encoding="utf-8")')
        text = (self.folder / "lunch.csv").read_text(encoding="utf-8")
        print(text)
        check(text.startswith("date,type,category,amount,memo,tags\n"), "CSV 헤더")
        old = json.loads(self.tx.read_text(encoding="utf-8").splitlines()[1])
        imported = self.folder / "imported"
        seed(imported, import_sample=False)
        self.run(
            "CSV 다시 가져오기", "원본 5건은 유지하고 imported 폴더에 한 건을 등록합니다.",
            "import --from lunch.csv", expected="imported=1", store=imported)
        self.run(
            "왕복 결과 비교", "가져온 거래의 메모와 태그가 원래 값과 같아야 합니다.",
            "list", expected="점심, 음료 포함", store=imported)
        new = json.loads(DataFiles(imported).transactions.read_text(encoding="utf-8"))
        check(old["id"] != new["id"] and all(old[k] == new[k] for k in
              ("date", "type", "category", "amount", "memo", "tags")), "CSV 왕복")
        return "UTF-8 6열 · 쉼표가 포함된 메모와 태그 두 개 보존 · 새 ID 발급"

    def q1_6(self):
        self.run(
            "잘못된 조회 한도", "0을 입력하면 양수 입력 안내가 나오는지 확인합니다.",
            "list --limit 0", error=True)
        self.run(
            "없는 파일 읽기", "파일을 찾지 못하면 경로 확인 방법을 알려줘야 합니다.",
            "import --from missing.csv", error=True)
        return "입력 오류와 파일 오류 모두 [오류]와 [힌트] 출력 · 스택트레이스 없음"

    def q1_7(self):
        self.run(
            "오류 종료 코드", "잘못된 조회 한도를 지정해 종료 코드 1을 확인합니다.",
            "list --limit 0", error=True)
        self.run(
            "정상 종료 코드", "한도를 1로 고쳐 종료 코드 0을 확인합니다.",
            "list --limit 1")
        return "프로세스 종료 코드 비교 · 잘못된 한도 1, 정상 조회 0"

    def q2_1(self):
        print("8개 핵심 모듈 · 거래 수정과 후속 조회에 쓰이는 기능, CSV·백업 전용 기능")
        print("cli.py         update · 명령 인자 수집")
        print("service.py     LedgerService.update · 수정할 필드 선택")
        print("models.py      positive_int · 금액 검증, Transaction · 거래 표현")
        print("storage.py     TransactionRepository.rewrite · 최신순 파일 교체")
        print("formatting.py  print_transactions · 수정 결과 표 출력")
        print("diagnostics.py log_execution / measure_time · 실행 로그와 시간")
        print("csv_io.py      CSV 한 행을 거래로 변환하고 파일로 내보내기")
        print("backup.py      ZIP 생성과 백업 경로 보호")
        print("날짜를 바꾸면 조회 순서도 바뀌는지 통합 테스트로 확인합니다.")
        self.test("test_update_delete_and_protection")
        self.action("공통 입력 처리", 'TransactionDetails.from_input("expense", "food", amount, "점심", "meal, work, meal")',
                    goal="CLI가 넘기는 정수와 CSV가 넘기는 문자열로 같은 거래 내용이 만들어지는지 비교합니다.")
        direct = TransactionDetails.from_input("expense", "food", 15000, "점심", "meal, work, meal")
        imported = TransactionDetails.from_input("expense", "food", "15000", "점심", "meal, work, meal")
        print("CLI 입력 결과", direct)
        print("CSV 입력 결과", imported)
        check(direct == imported and direct.tags == ("meal", "work"), "공통 변환 결과 불일치")
        return "수정 후 최신순 유지 · 두 입력 경로의 금액과 중복 제거된 태그가 일치합니다."

    def q2_2(self):
        self.action("Python · 객체 생성과 수정본 비교",
                    'details = TransactionDetails("expense", 15000, "food")\n'
                    'original = Transaction.create("2024-01-15", details)\n'
                    'edited = replace(original, amount=2500)')
        details = TransactionDetails("expense", 15000, "food")
        original = Transaction.create("2024-01-15", details)
        edited = replace(original, amount=2500)
        print("TransactionDetails · 입력한 금액, 유형, 카테고리", details)
        print("Transaction · 날짜와 ID를 부여한 거래", original)
        print("replace(original, amount=2500) →", edited)
        print("원본 금액 / 수정 금액 / 같은 ID / 같은 객체")
        print(original.amount, edited.amount, original.id == edited.id, original is edited)
        check(original.amount == 15000 and edited.id == original.id and original is not edited, "객체 복사")
        self.action("모델과 서비스의 검증 경계",
                    'TransactionDetails("expense", 0, "food")\n'
                    'service.add("2024-01-15", TransactionDetails("expense", 1000, "unknown"))\n'
                    'service.set_budget("2024-01", 0)',
                    goal="CLI를 거치지 않고 호출해도 잘못된 값을 저장 전에 차단하는지 확인합니다.")
        with self.files.session():
            service = LedgerService(self.files)
            before = [path.read_bytes() for path in self.files.records]
            for label, operation in (
                ("모델 · 0원 거래", lambda: TransactionDetails("expense", 0, "food")),
                ("서비스 · 미등록 카테고리", lambda: service.add(
                    "2024-01-15", TransactionDetails("expense", 1000, "unknown"))),
                ("서비스 · 0원 예산", lambda: service.set_budget("2024-01", 0)),
            ):
                try:
                    operation()
                except LedgerError as error:
                    print(f"  {label} → 거부 · {error}")
                else:
                    raise RuntimeError(f"{label} 검증 누락")
            check(before == [path.read_bytes() for path in self.files.records], "원본 변경")
            print("[검증] JSONL 4개의 내용이 모두 그대로입니다.")

        self.action("정상 수정과 저장소 재조회",
                    'service.update(item.id, {"amount": "2500"})\n'
                    'LedgerService(files).repository.get(item.id)',
                    goal="시연용 1월 15일 식비를 수정하고 저장된 금액과 ID를 새 저장소에서 확인합니다.")
        with self.files.session():
            service = LedgerService(self.files)
            item = next(t for t in service.latest(5) if t.date == "2024-01-15")
            service.update(item.id, {"amount": "2500"})
        with self.files.session():
            saved = LedgerService(self.files).repository.get(item.id)
        check(saved.amount == 2500 and saved.id == item.id and saved.created_at == item.created_at,
              "수정 결과 불일치")
        print(f"  {saved.id} · {item.amount:,}원 → {saved.amount:,}원 · 등록 시각 유지")
        return "모델은 한 건의 값, 서비스는 업무 규칙, 저장소는 파일 반영과 재조회를 맡습니다."

    def q2_3(self):
        print("잠금 → ID 확인 → 임시 파일 작성 → fsync → os.replace")
        self.test("test_file_lock")
        self.test("test_atomic_replace")
        return "동시 실행 차단 · 교체 실패 시 원본 보존"

    def q3_1(self):
        print("목록과 검색은 이미 최신순인 JSONL에서 거래를 한 건씩 받습니다. 조회 중 정렬하지 않습니다.")
        print("broken 폴더의 복사본에서 둘째 행을 손상시킵니다. 한도 1과 2에서 어디까지 읽는지 비교하세요.")
        first = self.tx.read_bytes().splitlines()[0]
        broken = self.folder / "broken"
        shutil.copytree(self.data, broken)
        DataFiles(broken).transactions.write_bytes(first + b"\nbroken\n")
        self.run(
            "첫 행만 읽기", "한도가 1이면 손상된 둘째 행을 읽기 전에 멈춥니다.",
            "list --limit 1", expected="30,000", store=broken)
        self.run(
            "둘째 행까지 읽기", "한도를 2로 늘려 손상된 행의 오류를 확인합니다.",
            "list --limit 2", error=True, store=broken)
        self.test("test_search_combines")
        return "yield와 islice로 필요한 만큼만 읽음 · 검색은 일치 행만 전달하며 끝까지 읽을 수 있음"

    def q3_2(self):
        print("왜 분리했나요? 각 명령에 로그와 타이머를 복사하면 실패 경로에서 기록을 빠뜨리기 쉽습니다.")
        print("main은 오류 안내를 맡고, execute는 모든 명령에 같은 실행 로그와 시간 측정을 적용합니다.")
        normal = self.run(
            "정상 실행 로그", "명령 시작, 경과 시간, 완료 로그를 확인합니다.",
            "--debug list --limit 1", expected="elapsed_ms=")
        check(normal.index("start command=") < normal.index("timing command=") <
              normal.index("complete command="), "정상 로그 순서")
        print("  시작 → 경과 시간 → 완료")
        out = self.run(
            "실패 실행 로그", "오류가 나도 경과 시간과 실패 이유가 기록되는지 확인합니다.",
            "--debug list --limit 0", error=True, expected="elapsed_ms=")
        check(out.index("start") < out.index("timing") < out.index("failed") < out.index("[오류]"), "로그 순서")
        print("  시작 → 경과 시간 → 실패 기록 → 오류와 힌트")
        invalid = self.run(
            "옵션 해석 오류", "execute에 도달하기 전에 실패해도 main에서 해결 방법을 안내합니다.",
            "--debug list --unknown", error=True)
        check("start command=" not in invalid and "elapsed_ms=" not in invalid, "명령 실행 전 로그")
        return "실행한 명령은 성공·실패 모두 시간 기록 · 옵션 오류에도 같은 안내와 종료 코드 적용"

    def q3_3(self):
        from budget_app.models import TransactionFilter
        from budget_app.csv_io import csv_transactions

        self.action("금액의 타입이 왜 중요할까요?",
                    'get_type_hints(TransactionDetails)["amount"]\n'
                    'positive_int(row["amount"], "금액")',
                    goal="같은 식비 두 건을 CSV 원문과 실제 가져오기 결과로 비교합니다.")
        source = self.folder / "january.csv"
        with source.open(encoding="utf-8", newline="") as stream:
            left, right = [row["amount"] for row in csv.DictReader(stream) if row["category"] == "food"]
        hint = get_type_hints(TransactionDetails)["amount"]
        amounts = [t.amount for t in csv_transactions(source, LedgerService(self.files).categories())
                   if t.category == "food"]
        print(f"  CSV 원문을 그대로 더하면   {left!r} + {right!r} = {left + right!r}  (문자열 연결)")
        print(f"  모델의 금액 선언           amount: {hint.__name__}")
        print(f"  가져온 금액을 더하면       {amounts[0]:,} + {amounts[1]:,} = {sum(amounts):,}원")
        check(hint is int and all(type(n) is hint for n in amounts) and sum(amounts) == 45000,
              "금액 선언과 변환 결과 확인")
        print("[검증] 두 값 모두 int입니다. 변환은 positive_int()가 수행합니다.")

        self.action("검색 결과를 어떻게 사용하나요?",
                    'get_type_hints(LedgerService.search)["return"]\n'
                    'sum(t.amount for t in service.search(criteria))',
                    goal="실제 저장된 거래를 하나씩 더해 월별 요약의 식비와 대조합니다.")
        service = LedgerService(self.files)
        criteria = TransactionFilter(category="food", type="expense")
        total = sum(t.amount for t in service.search(criteria))
        food = dict(service.summary("2024-01", 3).top_expenses)["food"]
        print("  검색 반환형   ", get_type_hints(LedgerService.search)["return"])
        print(f"  검색 합계      {total:,}원\n  월 요약 식비    {food:,}원")
        check(total == food == sum(amounts), "식비 합계 불일치")
        print("[검증] CSV 변환값, 검색 합계, 월 요약의 식비가 일치합니다.")

        self.action("정수이면 모두 유효한 금액인가요?", 'positive_int(value, "금액")',
                    goal="0과 음수는 정수여도 이 가계부에서는 허용하지 않습니다.")
        for raw in ("0", "-1", "1.5"):
            try:
                positive_int(raw, "금액")
            except LedgerError as exc:
                print("  입력 거부", exc)
            else:
                raise RuntimeError("잘못된 금액 허용")
        return "타입 힌트는 필요한 자료형을 알려주고, positive_int()는 변환과 양수 검사를 수행합니다."

    def q4_1(self):
        self.run(
            "저장 형식 비교", "같은 점심 거래를 CSV로 내보내 내부 JSONL과 비교합니다.",
            "export --out lunch.csv --from 2024-01-15 --to 2024-01-15")
        self.action("금액과 태그를 읽은 직후의 자료형 비교",
                    'flat = next(csv.DictReader(stream))\nrecord = json.loads(line)',
                    goal="같은 거래의 금액을 더하고 태그를 검색하려면 어떤 변환이 필요할까요?")
        with (self.folder / "lunch.csv").open(encoding="utf-8", newline="") as stream:
            flat = next(csv.DictReader(stream))
        line = next(line for line in self.tx.read_text(encoding="utf-8").splitlines() if "weekdays" in line)
        record = json.loads(line)
        for label, item in (("JSONL", record), ("CSV", flat)):
            print(f"  {label}")
            for key, name in (("amount", "금액"), ("tags", "태그")):
                print(f"    {name}   {item[key]!r}  ({type(item[key]).__name__})")
        check(type(record["amount"]) is int and record["amount"] == int(flat["amount"])
              and record["tags"] == flat["tags"].split(",") == ["meal", "weekdays"]
              and record["memo"] == flat["memo"], "금액·태그·메모 불일치")
        print("\n  JSONL   배열과 정수를 유지하지만 행마다 필드명이 반복됩니다.")
        print("  CSV     표로 열기 쉽지만 금액 변환과 태그 분리가 필요합니다.")
        print("\n[검증] CSV의 금액과 태그를 변환한 뒤 메모까지 세 필드가 일치합니다.")
        return "두 형식 모두 합산과 검색이 가능합니다. 반복 규칙을 한 객체에 담기 쉬워 JSONL을 골랐습니다."

    def q4_2(self):
        self.action("Python · 기존 측정 자료 분석", 'csv.DictReader(f)  # docs/performance-results.csv\n'
                    'median(float(r[key]) for r in rows if r["variant"] == v)')
        print("저장된 10만 건 실험 결과 · docs/performance-results.csv · 각 4회 중앙값")
        print("현재 실행에서 새로 측정하려면 아래에서 B를 입력하세요.")
        with (ROOT / "docs/performance-results.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        for key, label in [("import_s", "가져오기"), ("dec_search_s", "12월 검색"),
                           ("dec_summary_s", "12월 요약"), ("jan_summary_s", "1월 요약"),
                           ("absent_s", "전체 불일치 검색"), ("import_peak_mib", "가져오기 최대 메모리")]:
            before, after = (median(float(r[key]) for r in rows if r["variant"] == v)
                             for v in ("base", "trial"))
            unit = "초" if key.endswith("_s") else " MiB"
            print(f"{label}  {before:.4f}{unit} → {after:.4f}{unit}  ({(after/before-1)*100:+.1f}%)")
        print("\n[날짜순 조회] 두 방식 모두 첫 줄에서 시작합니다. 월별 인덱스는 없습니다.")
        print("  기본   12월 8,471건 → 11월 → … → 1월 끝까지 총 100,000건 검사")
        print("  실험   12월 8,471건 → 11월 30일 한 건에서 종료 · 총 8,472건 검사")
        print("  검증   두 방식 모두 12월 지출 338,712,654원 · 실험에서 91,528건 생략")
        print("  식비만 찾으면 모든 달을 읽고, 12월 식비라면 11월을 만날 때 멈춥니다.")
        print("\n[CSV 가져오기] 정렬 묶음을 1,024건에서 8,192건으로 늘렸습니다.")
        print("  처음 만든 임시 파일 98개 → 13개 · 중간 병합 한 단계 절약")
        return "별도 실험 결과입니다. 메모리 증가와 생략 구간의 손상 감지 한계로 기본 앱은 유지했습니다."

    def q4_3(self):
        bad = "date,type,category,amount\n2024-01-01,expense,food,500\n2024-01-02,expense,food,0\n"
        print("정상 행 뒤에 금액이 0인 행을 섞었습니다.\n" + bad)
        (self.folder / "bad.csv").write_text(bad, encoding="utf-8")
        before = hashlib.sha256(self.tx.read_bytes()).hexdigest()
        self.run(
            "잘못된 CSV 가져오기", "3행에 오류가 있으면 앞의 정상 행도 저장되지 않아야 합니다.",
            "import --from bad.csv", error=True, expected="3행")
        after = hashlib.sha256(self.tx.read_bytes()).hexdigest()
        print("[원본 검증] hashlib.sha256(tx.read_bytes()).hexdigest()")
        print("저장 전 SHA-256", before, "\n저장 후 SHA-256", after)
        check(before == after, "원본 변경")
        return "첫 오류의 행 번호·원인·힌트 보고 · 전체 취소로 0건 반영 · 수정 후 전체 재시도 가능"

    def q5_1(self):
        self.run(
            "ZIP 백업", "현재 가계부의 JSONL 파일 4개를 압축합니다.",
            "backup")
        restored = self.folder / "restored"
        backup = next((self.data / "backups").glob("*.zip"))
        self.action("Python · ZIP 복원과 원본 대조",
                    f'with ZipFile("{backup.relative_to(self.folder).as_posix()}") as archive:\n'
                    '    archive.extractall("restored")')
        with ZipFile(backup) as archive:
            archive.extractall(restored)
        for path in self.files.records:
            check(path.read_bytes() == (restored / path.name).read_bytes(), "복원 불일치")
            print(path.name, "원본과 동일")
        print("복원한 폴더에서 예산 조회")
        self.run(
            "복원본 확인", "복원한 폴더에서 1월 예산 500,000원을 읽습니다.",
            "budget get --month 2024-01", store=restored, expected="500,000")
        return "ZIP에서 JSONL 4개 복원 · 1월 예산 500,000원 확인"

    def q5_2(self):
        self.run(
            "반복 거래 등록", "매월 31일에 지출할 월세를 등록합니다.",
            "recurring add", "31\nexpense\nrent\n150000\n월세\nmonthly")
        self.run(
            "반복 규칙 목록", "월세 금액과 매월 적용할 날짜를 확인합니다.",
            "recurring list")
        self.run(
            "첫 번째 적용", "31일이 없는 2월에는 말일에 월세를 한 건 생성합니다.",
            "recurring apply --month 2024-02", expected="생성=1건")
        self.run(
            "두 번째 적용", "같은 달에 다시 적용해도 중복 생성되지 않아야 합니다.",
            "recurring apply --month 2024-02", expected="기존=1건")
        check(self.run(
            "반복 거래 확인", "윤년인 2024년 2월 29일에 월세 한 건만 있는지 확인합니다.",
            "search --tag monthly", expected="2024-02-29").count("TX-") == 1, "중복 생성")
        return "31일 규칙을 윤년 2월 29일로 조정 · 두 번 적용해도 한 건"

    def q5_3(self):
        rows = self.run(
            "금액 열 정렬", "금액의 자릿수가 달라도 오른쪽 끝이 같은 위치에 오는지 확인합니다.",
            "list --limit 3")
        print('[정렬 검증] display_width(line.split(" | ")[4])')
        widths = [display_width(line.split(" | ")[4]) for line in rows.splitlines() if " | " in line]
        print("헤더와 거래 3건의 금액 칸 표시 폭", widths)
        check(widths == [13] * 4, "표 정렬")
        return "한글 표시 폭 반영 · 30,000원, 15,000원, 3,000,000원 오른쪽 정렬"

    def q5_4(self):
        from unittest.mock import patch
        from budget_app.cli import main

        item = json.loads(self.tx.read_bytes().splitlines()[0])["id"]
        before = self.tx.read_bytes()
        print("삭제할 ID", item, "\n최종 os.replace 호출에서 강제로 권한 오류를 발생시킵니다.")
        args = ["--data-dir", str(self.data), "delete", "--id", item]
        self.action("Python · 교체 실패 주입", 'with patch("budget_app.storage.os.replace", '
                    'side_effect=PermissionError("교체 실패")):\n    main(' + repr(args) + ')')
        with patch("budget_app.storage.os.replace", side_effect=PermissionError("교체 실패")) as swap:
            code = main(args)
        same = before == self.tx.read_bytes()
        count = len(list(self.data.glob("*.tmp")))
        print("종료 코드", code, "· 원본 바이트 동일", same, "· 남은 임시 파일", count)
        check(swap.called and code == 1 and same and count == 0, "원자적 저장 실패")
        self.run(
            "교체 실패 후 조회", "삭제하려던 원래 거래 ID가 남아 있는지 확인합니다.",
            "list --limit 1", expected=item)
        return "교체 실패 후에도 원래 거래 유지 · 임시 파일 정리"


def walkthrough(folder: Path, start: str, step: bool) -> None:
    document = (ROOT / "docs/evaluation-answers.md").read_text(encoding="utf-8")
    questions = dict(re.findall(r"^### (\d+-\d+)\. (.+)$", document, re.M))
    keys = list(questions)
    check(keys == [f"{i}-{j}" for i, n in enumerate((7, 3, 3, 3, 4), 1)
                   for j in range(1, n + 1)], "문서와 데모의 평가 문항 구성을 확인하세요.")
    visits: dict[str, int] = {}
    print("용돈 기입장 동료평가 · 필수 16문항 + 보너스 4문항")
    print(f"[저장 위치] {folder}\n종료 후에도 문항별 폴더에 파일이 남습니다.")
    print("1 기능  |  2 설계  |  3 Python  |  4 선택과 성능  |  5 보너스")
    check(start in keys, "시작 문항을 확인하세요. 예시 · python demo.py 3-1")
    index = keys.index(start)
    while index < len(keys):
        key = keys[index]
        group = "보너스" if key.startswith("5-") else "필수"
        print(f"\n{'=' * 72}\n[{index + 1:02d}/20 · {group}] {key}. {questions[key]}\n{'=' * 72}", flush=True)
        visits[key] = visits.get(key, 0) + 1
        name = key if visits[key] == 1 else f"{key}-repeat-{visits[key]}"
        question = folder / name
        question.mkdir()
        print(f"[문항 폴더] {question.relative_to(ROOT)}")
        demo = Demo(question, step, key)
        result = getattr(demo, "q" + key.replace("-", "_"))()
        print(f"\n[파일 보관] {question}  ·  JSONL은 ledger 폴더에 있습니다.")
        print(f"\n[문항 {key} 확인 결과]\n  {result}")
        next_label = f"다음 {keys[index + 1]}" if index + 1 < len(keys) else "마치기"
        while True:
            extra = "  [B] 10만 건 재측정 (수 분)" if key == "4-2" else ""
            choice = input(f"\n[Enter] {next_label}  [문항 번호] 이동  [R] 다시  [Q] 종료{extra}  ").strip().lower()
            if not choice:
                index += 1
                break
            if choice == "q":
                return
            if choice == "r":
                break
            if choice in questions:
                index = keys.index(choice)
                break
            if choice == "b" and key == "4-2":
                print("\n[실시간 측정] python -m tools.compare_performance\n[실행 결과]", flush=True)
                measured = subprocess.run([sys.executable, "-m", "tools.compare_performance"], cwd=ROOT)
                print(f"[종료 코드] {measured.returncode}")
                measured.check_returncode()
            else:
                print("예시 · 3-1 입력 후 Enter로 스트리밍 시연에 이동합니다.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="동료평가 문항별 시연")
    parser.add_argument("start", nargs="?", default="1-1", help="시작 문항 번호")
    parser.add_argument("--step", action="store_true", help="같은 문항 안에서도 실행마다 Enter로 진행")
    options = parser.parse_args()
    try:
        run_folder = ROOT / "demo-data" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        run_folder.mkdir(parents=True)
        walkthrough(run_folder, options.start, options.step)
    except (KeyboardInterrupt, EOFError):
        print("\n시연을 종료합니다.")
    except (RuntimeError, OSError, subprocess.CalledProcessError) as exc:
        print(f"\n[시연 중단] {exc}", file=sys.stderr)
        sys.exit(1)
