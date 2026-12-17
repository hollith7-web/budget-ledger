"""Compare two isolated ledger variants. Run with python -m tools.compare_performance."""
import csv
import hashlib
import json
import platform
import subprocess
import sys
from collections.abc import Iterator
from contextlib import closing
from dataclasses import asdict
from datetime import date, timedelta
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from budget_app import storage
from budget_app.models import DateWindow, Transaction, TransactionFilter
from budget_app.service import LedgerService

ROWS = 100_000
ROUNDS = 4
CHUNK = 8192


class EarlyStopLedger(LedgerService):
    """Assumes a valid newest-first file. Skipped rows are not checked for damage."""

    def search(self, criteria: TransactionFilter) -> Iterator[Transaction]:
        window = criteria.window
        lower = max(window.start or "", window.month or "")
        if not lower:
            yield from super().search(criteria)
            return
        with closing(self.repository.iter_transactions()) as rows:
            for row in rows:
                if row.date < lower:
                    break
                if criteria.matches(row):
                    yield row


def peak_mib() -> float:
    if sys.platform == "win32":
        import ctypes as c
        from ctypes.wintypes import DWORD, HANDLE

        class Counters(c.Structure):
            _fields_ = [("size", DWORD), ("faults", DWORD), ("peak", c.c_size_t),
                        ("other", c.c_size_t * 7)]

        current = c.windll.kernel32.GetCurrentProcess
        current.restype = HANDLE
        read = c.windll.psapi.GetProcessMemoryInfo
        read.argtypes = [HANDLE, c.POINTER(Counters), DWORD]
        counters = Counters()
        if not read(current(), c.byref(counters), c.sizeof(counters)):
            raise c.WinError()
        return counters.peak / 2**20
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (2**20 if sys.platform == "darwin" else 1024)


def generate(path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("date", "type", "category", "amount", "memo"))
        for i in range(ROWS):
            day = date(2024, 1, 1) + timedelta(days=i * 71 % 366)
            writer.writerow((day, "income" if i % 5 == 0 else "expense", "food",
                             i + 1, "lunch" if i % 7 == 0 else "other"))


def fingerprint(service: LedgerService) -> str:
    # Iteration also checks newest-first order. IDs and timestamps vary per import.
    digest = hashlib.sha256()
    count = 0
    for row in service.repository.iter_transactions():
        digest.update(repr((row.date, row.type, row.category, row.amount, row.memo, row.tags)).encode())
        count += 1
    if count != ROWS:
        raise ValueError(count)
    return digest.hexdigest()


def worker(directory: str, variant: str, task: str) -> None:
    files = storage.DataFiles(Path(directory))
    service = LedgerService(files) if variant == "base" else EarlyStopLedger(files)
    if variant == "trial":
        storage.SORT_CHUNK = CHUNK  # Only in this child process.
    results = {}
    with files.session():
        if task == "import":
            service.add_category("food")
            start = perf_counter()
            count = service.import_csv(files.directory.parent / "input.csv")
            results["import"] = [perf_counter() - start, peak_mib(), count]
            results["digest"] = fingerprint(service)
        else:
            for name, criteria in [
                ("dec_search", TransactionFilter(window=DateWindow(start="2024-12-01"), query="lunch")),
                ("absent", TransactionFilter(query="absent")),
            ]:
                start = perf_counter()
                ids = [row.id for row in service.search(criteria)]
                elapsed = perf_counter() - start
                results[name] = [elapsed, len(ids), hashlib.sha256("".join(ids).encode()).hexdigest()]
            for month in ("2024-12", "2024-01"):
                start = perf_counter()
                report = service.summary(month, 3)
                results[month] = [perf_counter() - start, asdict(report)]
            results["query_peak"] = [peak_mib()]
    print(json.dumps(results))


def run() -> None:
    print(platform.system(), platform.release(), platform.python_version(), ROWS, CHUNK, flush=True)
    samples = {"base": [], "trial": []}
    with TemporaryDirectory() as directory:
        root = Path(directory)
        generate(root / "input.csv")
        for i in range(ROUNDS):
            order = ("base", "trial") if i % 2 == 0 else ("trial", "base")
            pair = {v: {} for v in order}
            for task in ("import", "query"):
                for v in order:
                    # Both query workers read exactly the same file, including IDs.
                    folder = root / f"{i}-{v if task == 'import' else 'base'}"
                    output = subprocess.check_output(
                        [sys.executable, "-m", "tools.compare_performance", str(folder), v, task])
                    pair[v].update(json.loads(output))
                    print(i + 1, v, task, output.decode().strip(), flush=True)
            a, b = pair["base"], pair["trial"]
            if a["digest"] != b["digest"] or a["import"][2] != ROWS or b["import"][2] != ROWS:
                raise ValueError("Import mismatch")
            for key in ("dec_search", "absent", "2024-12", "2024-01"):
                if a[key][1:] != b[key][1:]:
                    raise ValueError(f"Query mismatch: {key}")
            for v in order:
                samples[v].append(pair[v])
    for key, index in [("import", 0), ("dec_search", 0), ("absent", 0), ("2024-12", 0),
                       ("2024-01", 0), ("import", 1), ("query_peak", 0)]:
        before, after = (median(row[key][index] for row in group) for group in samples.values())
        print(key, index, f"{before:.4f} -> {after:.4f} ({(1-after/before)*100:+.2f}% reduction)")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        run()
    else:
        worker(*sys.argv[1:])
