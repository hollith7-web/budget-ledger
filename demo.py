"""Interactive peer-review walkthrough using the real CLI and disposable data."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent


def check(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def walkthrough(folder: Path) -> None:
    data = folder / "ledger"
    transactions = data / "transactions.jsonl"
    number = 0

    def step(title: str, goal: str) -> None:
        nonlocal number
        if number:
            if input(f"\n[Enter] 다음 · {title}    [Q] 종료  ").strip().lower() == "q":
                raise SystemExit(0)
        number += 1
        print(f"\n{'=' * 68}\n{number:02d}  {title}\n{goal}\n{'=' * 68}", flush=True)

    def run(command: str, answers: str = "", *, expected: str = "",
            error: bool = False, store: Path = data) -> str:
        print(f"\n> {command}")
        if answers:
            print("  자동 입력  " + answers.replace("\n", " → "))
        result = subprocess.run(
            [sys.executable, "-m", "budget_app", "--data-dir", str(store), *command.split()],
            cwd=folder, env={**os.environ, "PYTHONPATH": str(ROOT), "PYTHONIOENCODING": "utf-8"},
            input=answers + "\n" if answers else "", encoding="utf-8", capture_output=True,
        )
        output = result.stdout + result.stderr
        print(output.rstrip())
        check(result.returncode == int(error) and expected in output, f"예상과 다른 결과 · {command}")
        if error:
            check("[오류]" in output and "[힌트]" in output and "Traceback" not in output,
                  "오류 안내 형식을 확인하세요.")
            print("[예상한 오류] 종료 코드 1 확인")
        return output

    print("용돈 기입장 | 동료평가 데모\n명령 앞의 python -m budget_app 및 임시 경로는 생략합니다.")
    print("각 명령은 새 프로세스에서 실행됩니다. 입력값은 자동으로 채웁니다.")
    step("카테고리 관리", "네 가지 카테고리를 등록하고, 사용하지 않는 practice는 삭제합니다.")
    for name in ("food", "transport", "rent", "salary", "practice"):
        run("category add", name)
    run("category remove", "practice")
    check("practice" not in run("category list"), "삭제한 카테고리가 남았습니다.")

    step("CSV 가져오기와 최신순 목록", "1월 거래 5건을 저장하고 새 프로세스에서 다시 읽습니다.")
    (folder / "january.csv").write_bytes((ROOT / "examples/january.csv").read_bytes())
    run("import --from january.csv", expected="imported=5")
    listing = run("list")
    check(listing.count("TX-") == 5, "거래 건수 불일치")
    print("\n저장 파일  " + ", ".join(sorted(p.name for p in data.glob("*.jsonl"))))

    step("목록 제한과 복합 검색", "최신 2건만 읽고, 식비 중 weekdays 태그가 붙은 거래를 찾습니다.")
    run("list --limit 2")
    run("search --category food --tag weekdays", expected="15,000")

    step("거래 추가", "간식비를 등록하고 방금 발급된 ID로 다음 단계에서 수정합니다.")
    saved = run("add", "2024-01-31\nexpense\nfood\n3500\n간식\ndemo", expected="id=TX-")
    tx = saved.split("id=")[-1].strip()
    run("search --tag demo", expected="3,500")

    step("거래 수정", "같은 ID를 유지하면서 금액을 3,500원에서 4,500원으로 바꿉니다.")
    run(f"update --id {tx} --amount 4500")
    run("search --tag demo", expected="4,500")

    step("거래 삭제", "간식비를 삭제하고 다시 검색해 원래 5건만 남았는지 확인합니다.")
    run(f"delete --id {tx}")
    run("search --tag demo", expected="데이터 없음")
    check(transactions.read_bytes().count(b"TX-") == 5, "거래 건수 불일치")

    step("월 예산과 지출 순위", "예산 50만 원 중 215,000원을 사용했습니다. 사용률은 43%입니다.")
    run("budget set --month 2024-01 --amount 500000")
    run("budget get --month 2024-01", expected="500,000")
    run("summary --month 2024-01 --top 3", expected="43.0%")

    step("예산 초과", "예산을 20만 원으로 낮추면 15,000원 초과 경고가 나옵니다.")
    run("budget set --month 2024-01 --amount 200000")
    run("summary --month 2024-01 --top 3", expected="예산 초과 (15,000원)")

    step("CSV 내보내기", "기간을 지정해 두 건을 내보내고 쉼표가 든 메모와 태그를 확인합니다.")
    run("export --from 2024-01-15 --to 2024-01-30 --out period.csv", expected="(2건)")
    print((folder / "period.csv").read_text(encoding="utf-8"))

    step("삭제 보호와 오류 처리", "아래 세 오류는 의도한 시연입니다. 오류와 힌트, 종료 코드를 확인하세요.")
    run("category remove", "food", error=True)
    run("list --limit 0", error=True)
    run("import --from missing.csv", error=True)

    step("잘못된 CSV 전체 취소", "정상 거래 다음에 금액 0인 행을 넣고 저장 파일을 바이트 단위로 비교합니다.")
    bad = "date,type,category,amount\n2024-01-01,expense,food,500\n2024-01-02,expense,food,0\n"
    print(bad)
    (folder / "bad.csv").write_text(bad, encoding="utf-8")
    original = transactions.read_bytes()
    run("import --from bad.csv", error=True, expected="3행")
    check(original == transactions.read_bytes(), "원본 변경 감지")
    print("[확인] 반영 0건 · 원본과 동일")

    step("데코레이터와 실행 시간", "디버그 모드로 실행 시작, 소요 시간, 완료 로그를 확인합니다.")
    run("--debug list --limit 1", expected="elapsed_ms=")

    step("반복 거래", "31일 월세를 윤년 2월에 두 번 적용합니다. 말일인 29일에 한 건만 생성됩니다.")
    run("recurring add", "31\nexpense\nrent\n150000\n월세\nmonthly")
    run("recurring list")
    run("recurring apply --month 2024-02", expected="생성=1건")
    run("recurring apply --month 2024-02", expected="기존=1건")
    run("search --tag monthly", expected="2024-02-29")

    step("ZIP 백업과 복구", "별도 폴더에 복원하고 파일 4개의 내용과 1월 예산을 확인합니다.")
    run("backup")
    restored = folder / "restored"
    with ZipFile(next((data / "backups").glob("*.zip"))) as archive:
        archive.extractall(restored)
    files = list(data.glob("*.jsonl"))
    check(len(files) == 4 and all(p.read_bytes() == (restored / p.name).read_bytes() for p in files),
          "복원 결과 불일치")
    print("[확인] JSONL 4개 모두 원본과 동일 · 아래 명령은 복원본 사용")
    run("budget get --month 2024-01", store=restored, expected="200,000")

    step("원자적 저장과 잠금", "파일 교체 실패와 동시에 실행되는 명령을 기존 테스트로 검증합니다.")
    for case in ("atomic_replace", "file_lock"):
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests",
                        "-k", case, "-v"], cwd=ROOT, check=True)

    print(f"\n[완료] {number}단계 시연을 마쳤습니다.")
    if input("[Enter] 종료    [B] 10만 건 성능 비교 추가 실행 (수 분 소요)  ").strip().lower() == "b":
        subprocess.run([sys.executable, "-m", "tools.compare_performance"], cwd=ROOT, check=True)
        input("\n[Enter] 종료  ")


if __name__ == "__main__":
    try:
        with TemporaryDirectory(prefix="ledger-demo-") as temp:
            walkthrough(Path(temp))
    except (KeyboardInterrupt, EOFError):
        print("\n시연을 종료합니다.")
    except (RuntimeError, OSError, subprocess.CalledProcessError) as exc:
        print(f"\n[시연 중단] {exc}", file=sys.stderr)
        sys.exit(1)
