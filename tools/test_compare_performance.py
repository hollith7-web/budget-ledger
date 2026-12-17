"""Boundary and failure cases for the isolated performance experiment."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from budget_app import storage
from budget_app.models import DateWindow, LedgerError, TransactionFilter
from budget_app.service import LedgerService
from tools.compare_performance import CHUNK, EarlyStopLedger


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.files = storage.DataFiles(root / "data")
        self.enterContext(self.files.session())
        self.base = LedgerService(self.files)
        self.trial = EarlyStopLedger(self.files)
        self.base.add_category("food")
        self.source = root / "input.csv"
        self.source.write_text(
            "date,type,category,amount,memo,tags\n"
            "2024-02-29,expense,food,100,lunch,meal\n"
            "2024-03-01,income,food,200,salary,work\n"
            "2024-02-01,expense,food,300,lunch,meal\n"
            "2024-01-31,expense,food,400,lunch,meal\n", encoding="utf-8")
        self.base.import_csv(self.source)

    def test_inclusive_boundaries_and_filters(self):
        for window in (DateWindow(), DateWindow(month="2024-02"),
                       DateWindow(start="2024-02-01", end="2024-02-29"),
                       DateWindow(end="2024-01-31"), DateWindow(start="2025-01-01")):
            with self.subTest(window=window):
                criteria = TransactionFilter(window=window, tag="meal", query="LUNCH")
                self.assertEqual(list(self.base.search(criteria)), list(self.trial.search(criteria)))
        self.base.set_budget("2024-02", 350)
        self.assertEqual(self.base.summary("2024-02", 3), self.trial.summary("2024-02", 3))

    def test_skipped_tail_is_not_validated(self):
        with self.files.transactions.open("a", encoding="utf-8") as stream:
            stream.write("broken\n")
        with self.assertRaises(LedgerError):
            self.base.summary("2024-02", 3)
        self.assertEqual(self.trial.summary("2024-02", 3).expense, 400)
        with self.assertRaises(LedgerError):
            list(self.trial.search(TransactionFilter()))

    def test_bad_row_after_first_chunk_keeps_original(self):
        before = self.files.transactions.read_bytes()
        self.source.write_text("date,type,category,amount\n" +
                               "2024-01-01,expense,food,1\n" * CHUNK +
                               "2024-01-01,expense,food,0\n", encoding="utf-8")
        with patch.object(storage, "SORT_CHUNK", CHUNK), self.assertRaises(LedgerError):
            self.trial.import_csv(self.source)
        self.assertEqual(before, self.files.transactions.read_bytes())
        self.assertFalse(list(self.files.directory.glob(".import-*")))
