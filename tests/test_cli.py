"""실제 CLI 동작과 실패 시 데이터 보존을 표준 unittest로 검증한다."""

from __future__ import annotations

import csv
import os
import re
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from budget_app.cli import main
from budget_app.storage import DataFiles

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "january.csv"


class LedgerCliTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.data = self.base / "data"
        self.files = DataFiles(self.data)

    def run_cli(self, *args: str, input_text: str | None = None, code: int = 0,
                use_default: bool = False) -> subprocess.CompletedProcess[str]:
        command = [sys.executable, "-X", "utf8", "-m", "budget_app"]
        if not use_default:
            command.extend(("--data-dir", str(self.data)))
        env = {**os.environ, "PYTHONPATH": str(ROOT)}
        result = subprocess.run([*command, *args], input=input_text or "", capture_output=True,
                                encoding="utf-8", cwd=self.base, env=env, timeout=20)
        self.assertEqual(result.returncode, code, (args, result.stdout, result.stderr))
        self.assertNotIn("Traceback", result.stderr)
        if code:
            self.assertIn("[오류]", result.stderr)
            self.assertIn("[힌트]", result.stderr)
        return result

    def register(self, *names: str) -> None:
        for name in names:
            self.run_cli("category", "add", input_text=f"{name}\n")

    def add(self, date: str, category: str = "food", memo: str = "점심", tags: str = "Meal,work") -> str:
        result = self.run_cli("add", input_text=f"{date}\nexpense\n{category}\n15000\n{memo}\n{tags}\n")
        match = re.search(r"id=(TX-[0-9a-f]{32})", result.stdout)
        self.assertIsNotNone(match, result.stdout)
        return match.group(1)

    def import_example(self) -> None:
        self.register("food", "transport", "rent", "salary")
        self.assertIn("imported=5", self.run_cli("import", "--from", str(EXAMPLE)).stdout)

    def test_search_unknown_category_and_empty_registered_category(self) -> None:
        self.register("food")
        self.assertIn("데이터 없음", self.run_cli("search", "--category", "food").stdout)
        error = self.run_cli("search", "--category", "foood", code=1)
        self.assertIn("등록되지 않은 카테고리", error.stderr)

    def test_export_preserves_existing_backup(self) -> None:
        self.run_cli("backup")
        archive, = (self.data / "backups").glob("ledger_*.zip")
        original = archive.read_bytes()
        self.run_cli("export", "--month", "2024-01", "--out", str(archive), code=1)
        self.assertEqual(archive.read_bytes(), original)

    def test_list_limit_stops_before_decoding_next_record(self) -> None:
        self.register("food")
        first = self.add("2024-01-15")
        with self.files.transactions.open("a", encoding="utf-8") as stream:
            stream.write("invalid JSON\n")
        self.assertIn(first, self.run_cli("list", "--limit", "1").stdout)
        error = self.run_cli("list", "--limit", "2", code=1)
        self.assertIn("transactions.jsonl 2행", error.stderr)

    def test_all_help_commands_before_initialization(self) -> None:
        self.assertIn("--debug", self.run_cli("--help").stdout)
        command_paths = ("", "add", "list", "search", "summary", "update", "delete", "import", "export", "backup",
                         "budget", "budget set", "budget get", "category", "category add", "category list",
                         "category remove", "recurring", "recurring add", "recurring list", "recurring apply", "recurring remove")
        for name in command_paths:
            with self.subTest(command=name):
                self.assertIn("usage:", self.run_cli(*name.split(), "--help").stdout)
        self.assertFalse(self.data.exists())

    def test_debug_logging_and_time_on_success_and_error(self) -> None:
        self.assertEqual(self.run_cli("list").stderr, "")
        first = self.run_cli("--debug", "budget", "set", "--month", "2024-01", "--amount", "1")
        self.assertIn("complete command=set_budget code=0", first.stderr)
        second = self.run_cli("--debug", "budget", "set", "--month", "2024-01", "--amount", "2")
        self.assertIn("previous=1 new=2", second.stderr)
        failed = self.run_cli("--debug", "list", "--limit", "0", code=1)
        self.assertIn("failed command=list_transactions error=LedgerError", failed.stderr)
        self.assertRegex(failed.stderr, r"elapsed_ms=\d+\.\d+")

    def test_default_path_and_empty_category_policy(self) -> None:
        self.assertIn("category add", self.run_cli("category", "list", use_default=True).stdout)
        self.assertTrue(all(path.is_file() for path in self.files.records))
        self.assertIn("category add", self.run_cli("add", code=1).stderr)
        self.assertIn("거래 데이터 없음", self.run_cli("list").stdout)

    def test_add_list_latest_first_with_same_day_and_limit(self) -> None:
        self.register("food")
        first = self.add("2024-02-29")
        old = self.add("2024-01-02")
        newest = self.add("2024-02-29")
        output = self.run_cli("list", "--limit", "2").stdout
        self.assertLess(output.index(newest), output.index(first))
        self.assertNotIn(old, output)
        self.assertIn(old, self.run_cli("list").stdout)
        self.run_cli("list", "--limit", "0", code=1)

    def test_validation_and_interrupted_input_preserve_existing_data(self) -> None:
        self.register("food")
        self.add("2024-01-15")
        before = self.files.transactions.read_bytes()
        bad_inputs = ("2023-02-29\n", "2024-1-15\n", "2024-01-15\nother\n",
                      "2024-01-15\nexpense\nunknown\n", "2024-01-15\nexpense\nfood\n-1\n",
                      "2024-01-15\nexpense\nfood\n0\n", "2024-01-15\nexpense\nfood\n1.5\n", "2024-01-15\n")
        for value in bad_inputs:
            with self.subTest(value=value):
                self.run_cli("add", input_text=value, code=1)
                self.assertEqual(self.files.transactions.read_bytes(), before)
        self.run_cli("list", "-limit", "1", code=1)
        self.run_cli("summary", "--month", "2024-13", code=1)

    def test_search_combines_all_conditions_and_keeps_order(self) -> None:
        self.register("food", "transport")
        early = self.add("2024-01-10", memo="점심 LUNCH")
        late = self.add("2024-01-31", memo="도시락 Lunch")
        wrong_tag = self.add("2024-01-29", memo="Lunch", tags="mealtime")
        wrong_category = self.add("2024-01-29", category="transport", memo="Lunch")
        wrong_date = self.add("2024-02-01", memo="Lunch")
        wrong_type = self.add("2024-01-30", memo="Lunch")
        self.run_cli("update", "--id", wrong_type, "--type", "income")
        output = self.run_cli("search", "--from", "2024-01-10", "--to", "2024-01-31", "--type", "expense",
                              "--category", "food", "--q", "lunch", "--tag", "meal").stdout
        self.assertLess(output.index(late), output.index(early))
        for transaction_id in (wrong_tag, wrong_category, wrong_date, wrong_type):
            self.assertNotIn(transaction_id, output)
        self.assertIn("데이터 없음", self.run_cli("search", "--q", "없는 메모").stdout)
        self.run_cli("search", "--from", "2024-03-01", "--to", "2024-01-01", code=1)

    def test_update_delete_and_protection_of_referenced_category(self) -> None:
        self.register("food", "transport")
        item = self.add("2024-01-05")
        comparator = self.add("2024-01-06", category="transport")
        self.run_cli("category", "add", input_text="food\n", code=1)
        self.run_cli("category", "remove", input_text="food\n", code=1)
        self.run_cli("update", "--id", item, code=1)
        before = self.files.transactions.read_bytes()
        self.run_cli("update", "--id", item, "--amount", "0", code=1)
        self.assertEqual(self.files.transactions.read_bytes(), before)
        self.run_cli("update", "--id", item, "--date", "2024-01-07", "--category", "transport",
                     "--type", "income", "--amount", "5000", "--memo=", "--tags=")
        output = self.run_cli("list").stdout
        self.assertLess(output.index(item), output.index(comparator))
        self.assertRegex(output, rf"{item}.*2024-01-07.*income.*transport.*5,000")
        self.assertNotIn(item, self.run_cli("search", "--tag", "meal", "--type", "income").stdout)
        self.run_cli("category", "remove", input_text="food\n")
        self.assertNotIn("food", self.run_cli("category", "list").stdout)
        self.run_cli("delete", "--id", item)
        self.assertNotIn(item, self.run_cli("list").stdout)
        self.run_cli("delete", "--id", item, code=1)
        self.run_cli("update", "--id", item, "--amount", "33", code=1)

    def test_budget_summary_top_empty_and_boundary_rates(self) -> None:
        self.import_example()
        self.run_cli("budget", "set", "--month", "2024-01", "--amount", "500000")
        self.assertIn("500,000원", self.run_cli("budget", "get", "--month", "2024-01").stdout)
        output = self.run_cli("summary", "--month", "2024-01", "--top", "2").stdout
        for expected in ("3,000,000원", "215,000원", "2,785,000원", "43.0%", "1) rent 150,000원", "2) food 45,000원"):
            self.assertIn(expected, output)
        self.assertNotIn("transport", output)
        self.run_cli("budget", "set", "--month", "2024-01", "--amount", "215000")
        equal = self.run_cli("summary", "--month", "2024-01").stdout
        self.assertIn("100.0%", equal)
        self.assertNotIn("[경고]", equal)
        self.run_cli("budget", "set", "--month", "2024-01", "--amount", "200000")
        self.assertIn("[경고] 예산 초과 (15,000원)", self.run_cli("summary", "--month", "2024-01").stdout)
        self.assertIn("예산 미설정", self.run_cli("budget", "get", "--month", "2024-02").stdout)
        self.run_cli("budget", "set", "--month", "2024-02", "--amount", "10000")
        empty = self.run_cli("summary", "--month", "2024-02").stdout
        self.assertIn("데이터 없음", empty)
        self.assertIn("0.0%", empty)
        self.run_cli("summary", "--month", "2024-01", "--top", "0", code=1)

    def test_csv_round_trip_and_period_validation(self) -> None:
        self.import_example()
        output = self.base / "round-trip.csv"
        self.run_cli("export", "--out", str(output), code=1)
        self.run_cli("export", "--out", str(output), "--from", "2024-01-15", code=1)
        self.assertFalse(output.exists())
        self.run_cli("export", "--out", str(output), "--month", "2024-01", "--from", "2024-01-15", "--to", "2024-01-30")
        self.assertFalse(output.read_bytes().startswith(b"\xef\xbb\xbf"))
        with output.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(reader.fieldnames, ["date", "type", "category", "amount", "memo", "tags"])
            rows = list(reader)
        self.assertEqual([row["date"] for row in rows], ["2024-01-30", "2024-01-15"])
        self.assertEqual(rows[1]["memo"], "점심, 음료 포함")
        self.assertEqual(rows[1]["tags"], "meal,weekdays")
        self.run_cli("export", "--out", str(output), "--from", "2024-01-15", "--to", "2024-01-15")
        self.assertIn("imported=1", self.run_cli("import", "--from", str(output)).stdout)
        ids = re.findall(r"TX-[0-9a-f]{32}", self.run_cli("search", "--from", "2024-01-15", "--to", "2024-01-15").stdout)
        self.assertEqual(len(set(ids)), 2)
        self.run_cli("export", "--out", str(output), "--month", "2024-02")
        self.assertEqual(output.read_text(encoding="utf-8").splitlines(), ["date,type,category,amount,memo,tags"])

    def test_bad_csv_rolls_back_even_after_staging_valid_records(self) -> None:
        self.register("food")
        self.add("2024-01-10")
        before = self.files.transactions.read_bytes()
        source = self.base / "bad.csv"
        source.write_text("date,type,category,amount\n2024-01-20,expense,food,13\n2024-01-21,expense,food,0\n", encoding="utf-8-sig")
        stderr = StringIO()
        with patch("budget_app.storage.SORT_CHUNK", 1), redirect_stderr(stderr):
            self.assertEqual(main(["--data-dir", str(self.data), "import", "--from", str(source)]), 1)
        self.assertIn("CSV 3행", stderr.getvalue())
        self.assertEqual(self.files.transactions.read_bytes(), before)
        self.assertFalse(list(self.data.glob(".import-*")))
        source.write_text("date,type,category\n", encoding="utf-8")
        self.assertIn("필수 CSV 열", self.run_cli("import", "--from", str(source), code=1).stderr)

    def test_import_merges_multiple_sorted_runs(self) -> None:
        self.register("food")
        source = self.base / "batch.csv"
        with source.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["date", "type", "category", "amount", "memo"])
            writer.writerows((f"2024-01-{day:02}", "expense", "food", 1, "첫째 줄\n둘째 줄") for day in (4, 2, 5, 1, 7, 3, 6))
        stdout = StringIO()
        with patch("budget_app.storage.SORT_CHUNK", 1), patch("budget_app.storage.MERGE_FAN_IN", 2), redirect_stdout(stdout):
            self.assertEqual(main(["--data-dir", str(self.data), "import", "--from", str(source)]), 0)
        self.assertIn("imported=7", stdout.getvalue())
        output = self.run_cli("list").stdout
        self.assertEqual(re.findall(r"2024-01-\d\d", output), [f"2024-01-{day:02}" for day in range(7, 0, -1)])
        self.assertIn(r"첫째 줄\n둘째 줄", output)

    def test_atomic_replace_failure_and_protected_export_path(self) -> None:
        self.register("food")
        item = self.add("2024-01-10")
        before = self.files.transactions.read_bytes()
        with patch("budget_app.storage.os.replace", side_effect=PermissionError("교체 실패")), redirect_stderr(StringIO()):
            self.assertEqual(main(["--data-dir", str(self.data), "delete", "--id", item]), 1)
        self.assertEqual(self.files.transactions.read_bytes(), before)
        self.assertFalse(list(self.data.glob("*.tmp")))
        self.run_cli("export", "--out", str(self.files.transactions), "--month", "2024-01", code=1)
        self.assertEqual(self.files.transactions.read_bytes(), before)

    def test_file_lock_prevents_concurrent_command_and_releases(self) -> None:
        with self.files.session():
            self.assertIn("사용 중", self.run_cli("list", code=1).stderr)
        self.run_cli("list")

    def test_recurring_last_day_idempotence_and_backup_snapshot(self) -> None:
        self.register("rent")
        created = self.run_cli("recurring", "add", input_text="31\nexpense\nrent\n50000\n월세\nmonthly\n").stdout
        rule_id = re.search(r"RC-[0-9a-f]{32}", created).group()
        self.assertIn(rule_id, self.run_cli("recurring", "list").stdout)
        self.run_cli("category", "remove", input_text="rent\n", code=1)
        self.assertIn("생성=1건", self.run_cli("recurring", "apply", "--month", "2024-02").stdout)
        self.assertIn("기존=1건", self.run_cli("recurring", "apply", "--month", "2024-02").stdout)
        listed = self.run_cli("list").stdout
        self.assertEqual(listed.count("2024-02-29"), 1)
        self.run_cli("budget", "set", "--month", "2024-02", "--amount", "50000")
        self.run_cli("backup")
        archives = list((self.data / "backups").glob("ledger_*.zip"))
        self.assertEqual(len(archives), 1)
        self.assertRegex(archives[0].name, r"ledger_\d{8}T\d{6}_\d{6}Z\.zip")
        with ZipFile(archives[0]) as archive:
            self.assertEqual(set(archive.namelist()), {item.name for item in self.files.records})
            self.assertIsNone(archive.testzip())
            for item in self.files.records:
                self.assertEqual(archive.read(item.name), item.read_bytes())
        self.run_cli("recurring", "remove", "--id", rule_id)
        self.assertIn("2024-02-29", self.run_cli("list").stdout)


if __name__ == "__main__":
    unittest.main()
