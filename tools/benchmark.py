"""Run the 100,000-row evaluation in a fresh temporary data directory."""
import csv
from datetime import date, timedelta
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        store = folder / "data"
        source = folder / "input.csv"
        with source.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(("date", "type", "category", "amount"))
            for index in range(100_000):
                day = date(2024, 1, 1) + timedelta(days=index * 71 % 366)
                writer.writerow((day, "expense", "food", 1000))

        def run(*args: str, data: str = "") -> str:
            start = perf_counter()
            result = subprocess.run(
                [sys.executable, "-X", "utf8", "-m", "budget_app", "--data-dir", str(store), *args],
                cwd=root, input=data, encoding="utf-8", capture_output=True, check=True,
            )
            print(f"{args[0]} {perf_counter() - start:.3f} s")
            return result.stdout

        run("category", "add", data="food\n")
        assert "imported=100000" in run("import", "--from", str(source))
        assert run("list", "--limit", "20").count("TX-") == 20
        assert "데이터 없음" in run("search", "--q", "absent")
        assert "지출 TOP" in run("summary", "--month", "2024-01")
        print(f"CSV {source.stat().st_size} B, JSONL {(store / 'transactions.jsonl').stat().st_size} B")


if __name__ == "__main__":
    main()
