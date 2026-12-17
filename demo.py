"""Peer review demo. One independent sandbox per question, in document order."""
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
from tempfile import TemporaryDirectory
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


def seed(folder: Path) -> None:
    files = DataFiles(folder)
    with files.session():
        service = LedgerService(files)
        for name in ("food", "transport", "rent", "salary"):
            service.add_category(name)
        check(service.import_csv(SAMPLE) == 5, "샘플 준비 실패")
        service.set_budget("2024-01", 500000)


class Demo:
    def __init__(self, folder: Path, template: Path, step: bool):
        self.step = step
        self.number = 0
        self.folder = folder
        self.data = folder / "ledger"
        shutil.copytree(template, self.data)
        self.files = DataFiles(self.data)
        self.tx = self.files.transactions
        shutil.copyfile(SAMPLE, folder / "january.csv")

    def action(self, title: str, command: str, inputs: str = "") -> None:
        if self.step and self.number:
            if input("\n[Enter] 다음 실행  [Q] 종료  ").strip().lower() == "q":
                raise SystemExit(0)
        self.number += 1
        print(f"\n── {self.number:02d} · {title} " + "─" * 36)
        print(command)
        if inputs:
            print("[자동 입력]", inputs.replace("\n", " → "))
        print("[실행 결과]", flush=True)

    def run(self, command: str, answers: str = "", *, expected: str = "",
            error: bool = False, store: Path | None = None) -> str:
        relative = (store or self.data).relative_to(self.folder)
        args = ["-m", "budget_app", "--data-dir", str(relative), *command.split()]
        self.action("명령 실행" + (" · 오류 시연" if error else ""),
                    "python " + subprocess.list2cmdline(args), answers)
        result = subprocess.run(
            [sys.executable, *args], cwd=self.folder,
            env={**os.environ, "PYTHONPATH": str(ROOT), "PYTHONIOENCODING": "utf-8"},
            input=answers + "\n" if answers else "", encoding="utf-8",
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        output = result.stdout
        print(output.rstrip())
        print(f"[종료 코드] {result.returncode}" + (" · 예상한 오류" if error and result.returncode == 1 else ""))
        check(result.returncode == int(error) and expected in output, f"예상과 다른 결과 · {command}")
        if error:
            check("[오류]" in output and "[힌트]" in output and "Traceback" not in output,
                  "오류 안내 형식을 확인하세요.")
        return output

    def test(self, name: str) -> None:
        args = ["-m", "unittest", "discover", "-s", "tests", "-k", name, "-v"]
        self.action("검증 테스트 · 저장소 루트", "python " + " ".join(args))
        result = subprocess.run([sys.executable, *args], cwd=ROOT, stderr=subprocess.STDOUT,
                                stdout=subprocess.PIPE, encoding="utf-8",
                                env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        print(result.stdout.rstrip())
        print(f"[종료 코드] {result.returncode}")
        check(result.returncode == 0 and "Ran 1 test " in result.stdout, name)

    def q1_1(self):
        print("빈 거래 파일에서 시작해 8개 명령을 실행합니다. 추가한 간식비는 삭제합니다.")
        self.tx.write_bytes(b"")
        self.run("import --from january.csv", expected="imported=5")
        saved = self.run("add", "2024-01-31\nexpense\nfood\n3500\n간식\ndemo", expected="id=TX-")
        tx = saved.split("id=")[-1].strip()
        self.run(f"update --id {tx} --amount 4500")
        self.run("search --tag demo", expected="4,500")
        self.run(f"delete --id {tx}")
        self.run("search --tag demo", expected="데이터 없음")
        rows = self.run("list --limit 3")
        check(rows.index("01-30") < rows.index("01-15") < rows.index("01-14"), "목록 순서")
        self.run("search --category food --tag weekdays --q 점심", expected="15,000")
        self.run("summary --month 2024-01 --top 3", expected="215,000")
        self.run("export --from 2024-01-15 --to 2024-01-30 --out range.csv", expected="(2건)")
        check(len(self.tx.read_bytes().splitlines()) == 5, "잔여 거래 수")
        return "추가 → 4,500원 수정 → 삭제 후 원래 5건 · 1월 지출 215,000원 · 기간 내보내기 2건"

    def q1_2(self):
        print("각 명령은 새 프로세스에서 같은 임시 폴더를 엽니다.")
        self.action("Python · 저장 파일 확인", 'sorted(data.glob("*.jsonl"))')
        files = sorted(self.data.glob("*.jsonl"))
        for path in files:
            print(path.name, path.stat().st_size, "bytes")
        check(len(files) == 4, "저장 파일 수")
        self.run("list --limit 1", expected="30,000")
        self.run("category list", expected="food")
        self.run("budget get --month 2024-01", expected="500,000")
        return "JSONL 4개 · 재실행 후 거래, 카테고리, 예산 유지"

    def q1_3(self):
        self.run("category add", "practice")
        self.run("category list", expected="practice")
        self.run("category remove", "practice")
        self.run("category remove", "food", error=True, expected="사용 중")
        check("practice" not in self.run("category list", expected="food"), "삭제 실패")
        return "미사용 practice 삭제 · 거래에서 참조한 food 삭제 차단"

    def q1_4(self):
        for amount, rate in [(500000, "43.0%"), (215000, "100.0%"), (200000, "107.5%")]:
            self.run(f"budget set --month 2024-01 --amount {amount}")
            report = self.run("summary --month 2024-01 --top 3", expected=rate)
            check(("[경고]" in report) == (amount < 215000), "경고 경계")
        return "100%까지 경고 없음 · 107.5%에서 15,000원 초과"

    def q1_5(self):
        self.run("export --out lunch.csv --from 2024-01-15 --to 2024-01-15", expected="(1건)")
        self.action("Python · 내보낸 파일 확인", 'Path("lunch.csv").read_text(encoding="utf-8")')
        text = (self.folder / "lunch.csv").read_text(encoding="utf-8")
        print(text)
        check(text.startswith("date,type,category,amount,memo,tags\n"), "CSV 헤더")
        old = json.loads(self.tx.read_text(encoding="utf-8").splitlines()[1])
        self.tx.write_bytes(b"")
        self.run("import --from lunch.csv", expected="imported=1")
        self.run("list", expected="점심, 음료 포함")
        new = json.loads(self.tx.read_text(encoding="utf-8"))
        check(old["id"] != new["id"] and all(old[k] == new[k] for k in
              ("date", "type", "category", "amount", "memo", "tags")), "CSV 왕복")
        return "UTF-8 6열 · 쉼표가 포함된 메모와 태그 두 개 보존 · 새 ID 발급"

    def q1_6(self):
        self.run("list --limit 0", error=True)
        self.run("import --from missing.csv", error=True)
        return "입력 오류와 파일 오류 모두 [오류]와 [힌트] 출력 · 스택트레이스 없음"

    def q1_7(self):
        self.run("list --limit 0", error=True)
        self.run("list --limit 1")
        return "프로세스 종료 코드 비교 · 잘못된 한도 1, 정상 조회 0"

    def q2_1(self):
        print("수정 명령의 호출 흐름과 각 모듈의 역할")
        print("cli.py         update · 명령 인자 수집")
        print("service.py     LedgerService.update · 수정할 필드 선택")
        print("models.py      positive_int · 금액 검증, Transaction · 거래 표현")
        print("storage.py     TransactionRepository.rewrite · 최신순 파일 교체")
        print("formatting.py  print_transactions · 수정 결과 표 출력")
        print("diagnostics.py log_execution / measure_time · 실행 로그와 시간")
        print("날짜를 바꾸면 조회 순서도 바뀌는지 통합 테스트로 확인합니다.")
        self.test("test_update_delete_and_protection")
        return "핵심 모듈 6개 · 1월 7일로 수정한 5,000원 거래가 6일 거래보다 먼저 표시됨"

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
        return "입력값과 식별 가능한 거래를 분리 · 수정본을 만들어 원본 보존"

    def q2_3(self):
        print("잠금 → ID 확인 → 임시 파일 작성 → fsync → os.replace")
        print("① 다른 프로세스의 접근 차단 및 잠금 해제 후 재시도")
        self.test("test_file_lock")
        print("② 삭제 도중 교체 실패를 주입해 원본과 임시 파일 상태 검증")
        self.test("test_atomic_replace")
        return "동시 실행 차단 · 교체 실패 시 원본 보존"

    def q3_1(self):
        print("둘째 행을 일부러 손상시킵니다. 한도 1과 2에서 어디까지 읽는지 비교하세요.")
        first = self.tx.read_bytes().splitlines()[0]
        self.tx.write_bytes(first + b"\nbroken\n")
        self.run("list --limit 1", expected="30,000")
        self.run("list --limit 2", error=True)
        print("검색은 별도 정상 파일에서 여러 조건을 통과한 거래의 순서를 검사합니다.")
        self.test("test_search_combines")
        return "yield와 islice로 필요한 만큼만 읽음 · 검색은 일치 행만 전달하며 끝까지 읽을 수 있음"

    def q3_2(self):
        print("log_execution → measure_time → 명령 실행 · 예외는 handle_errors가 처리합니다.")
        self.run("--debug list --limit 1", expected="elapsed_ms=")
        out = self.run("--debug list --limit 0", error=True, expected="elapsed_ms=")
        check(out.index("start") < out.index("timing") < out.index("failed") < out.index("[오류]"), "로그 순서")
        return "실패해도 finally에서 시간을 기록하고 예외를 사용자 안내로 변환"

    def q3_3(self):
        self.action("Python · 타입 선언 조회와 입력 검증",
                    'get_type_hints(TransactionDetails)["amount"]\n'
                    'get_type_hints(LedgerService.search)["return"]\n'
                    'positive_int(value, "금액")', '15000\n0\n-1\n1.5')
        hint = get_type_hints(TransactionDetails)["amount"]
        value = positive_int("15000", "금액")
        print("TransactionDetails.amount 선언", hint)
        print('positive_int("15000", "금액") 결과', value, type(value))
        print("LedgerService.search 반환형", get_type_hints(LedgerService.search)["return"])
        check(hint is type(value) is int, "금액 타입")
        for raw in ("0", "-1", "1.5"):
            try:
                positive_int(raw, "금액")
            except LedgerError as exc:
                print("입력 거부", exc)
            else:
                raise RuntimeError("잘못된 금액 허용")
        return "타입 힌트로 기대 자료형을 확인 · 양수 범위는 실행 중 별도 검증"

    def q4_1(self):
        self.run("export --out lunch.csv --from 2024-01-15 --to 2024-01-15")
        self.action("Python · 동일 거래 비교",
                    'Path("lunch.csv").read_text(encoding="utf-8")\n'
                    'next(line for line in tx.read_text(encoding="utf-8").splitlines() if "weekdays" in line)')
        print("CSV · 헤더를 한 번만 쓰고 표에서 열기 쉬움 · 태그 셀 분리 필요")
        print((self.folder / "lunch.csv").read_text(encoding="utf-8"))
        print("JSONL · 필드명이 반복되지만 정수와 배열을 직접 저장")
        row = next(line for line in self.tx.read_text(encoding="utf-8").splitlines() if "weekdays" in line)
        print(row)
        check(json.loads(row)["tags"] == ["meal", "weekdays"], "태그 배열")
        return "내부 저장은 정수·배열·중첩 객체를 보존하는 JSONL, 표 교환은 CSV"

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
        print("정렬 묶음 1,024 → 8,192건 · 임시 파일 98 → 13개 · 중간 병합 한 단계 절약")
        print("날짜 하한에서 조기 종료하면 오래된 구간의 손상을 놓칠 수 있습니다.")
        return "최근 월 조회에 유리 · 전체 순회에는 이득 없음 · 메모리 증가로 기본 앱은 유지"

    def q4_3(self):
        bad = "date,type,category,amount\n2024-01-01,expense,food,500\n2024-01-02,expense,food,0\n"
        print("정상 행 뒤에 금액이 0인 행을 섞었습니다.\n" + bad)
        (self.folder / "bad.csv").write_text(bad, encoding="utf-8")
        before = hashlib.sha256(self.tx.read_bytes()).hexdigest()
        self.run("import --from bad.csv", error=True, expected="3행")
        after = hashlib.sha256(self.tx.read_bytes()).hexdigest()
        print("[원본 검증] hashlib.sha256(tx.read_bytes()).hexdigest()")
        print("저장 전 SHA-256", before, "\n저장 후 SHA-256", after)
        check(before == after, "원본 변경")
        return "첫 오류의 행 번호·원인·힌트 보고 · 전체 취소로 0건 반영 · 수정 후 전체 재시도 가능"

    def q5_1(self):
        self.run("backup")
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
        self.run("budget get --month 2024-01", store=restored, expected="500,000")
        return "ZIP에서 JSONL 4개 복원 · 1월 예산 500,000원 확인"

    def q5_2(self):
        self.run("recurring add", "31\nexpense\nrent\n150000\n월세\nmonthly")
        self.run("recurring list")
        self.run("recurring apply --month 2024-02", expected="생성=1건")
        self.run("recurring apply --month 2024-02", expected="기존=1건")
        check(self.run("search --tag monthly", expected="2024-02-29").count("TX-") == 1, "중복 생성")
        return "31일 규칙을 윤년 2월 29일로 조정 · 두 번 적용해도 한 건"

    def q5_3(self):
        rows = self.run("list --limit 3")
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
        self.run("list --limit 1", expected=item)
        return "교체 실패 후에도 원래 거래 유지 · 임시 파일 정리"


def walkthrough(folder: Path, start: str, step: bool) -> None:
    document = (ROOT / "docs/evaluation-answers.md").read_text(encoding="utf-8")
    questions = dict(re.findall(r"^### (\d+-\d+)\. (.+)$", document, re.M))
    keys = list(questions)
    check(keys == [f"{i}-{j}" for i, n in enumerate((7, 3, 3, 3, 4), 1)
                   for j in range(1, n + 1)], "문서와 데모의 평가 문항 구성을 확인하세요.")
    template = folder / "template"
    seed(template)
    print("용돈 기입장 동료평가 · 필수 16문항 + 보너스 4문항")
    print("문항마다 새 임시 폴더에서 실행합니다. ledger는 시연 원본, restored는 복원본입니다.")
    print("1 기능  |  2 설계  |  3 Python  |  4 선택과 성능  |  5 보너스")
    check(start in keys, "시작 문항을 확인하세요. 예시 · python demo.py 3-1")
    index = keys.index(start)
    while index < len(keys):
        key = keys[index]
        group = "보너스" if key.startswith("5-") else "필수"
        print(f"\n{'=' * 72}\n[{index + 1:02d}/20 · {group}] {key}. {questions[key]}\n{'=' * 72}", flush=True)
        with TemporaryDirectory(dir=folder) as sandbox:
            demo = Demo(Path(sandbox), template, step)
            result = getattr(demo, "q" + key.replace("-", "_"))()
        print(f"\n[확인 {key}] {result}")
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
        with TemporaryDirectory(prefix="ledger-demo-") as temp:
            walkthrough(Path(temp), options.start, options.step)
    except (KeyboardInterrupt, EOFError):
        print("\n시연을 종료합니다.")
    except (RuntimeError, OSError, subprocess.CalledProcessError) as exc:
        print(f"\n[시연 중단] {exc}", file=sys.stderr)
        sys.exit(1)
