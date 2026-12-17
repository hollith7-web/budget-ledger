"""CLI를 거치지 않는 호출과 계층 사이의 계약을 확인한다."""
from contextlib import ExitStack, redirect_stdout
import io
import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from budget_app.cli import ask_details
from budget_app.csv_io import csv_transactions
from budget_app.models import LedgerError, TransactionDetails
from budget_app.service import LedgerService
from budget_app.storage import DataFiles


class ServiceTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.files = DataFiles(Path(temp.name))
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(self.files.session())
        self.service = LedgerService(self.files)
        self.service.add_category("food")
        self.details = TransactionDetails("expense", 15000, "food")
        self.item = self.service.add("2024-01-15", self.details)

    def test_direct_transaction_validation(self):
        before = self.files.transactions.read_bytes()
        for amount in (0, -1, True, 1.5, "1000"):
            with self.subTest(amount=amount), self.assertRaises(LedgerError):
                self.service.add("2024-01-01", TransactionDetails("expense", amount, "food"))
        with self.assertRaises(LedgerError):
            self.service.update(self.item.id, {"amount": "0"})
        self.assertEqual(self.files.transactions.read_bytes(), before)
        self.assertEqual(list(self.service.latest(1)), [self.item])

    def test_invalid_budget_preserves_previous_value(self):
        self.service.set_budget("2024-01", 50000)
        before = self.files.budgets.read_bytes()
        for month, amount in (("2024-13", 1), ("2024-01", 0), ("2024-01", -5), ("2024-01", True)):
            with self.subTest(month=month, amount=amount), self.assertRaises(LedgerError):
                self.service.set_budget(month, amount)
        self.assertEqual(self.files.budgets.read_bytes(), before)
        self.assertEqual(self.service.budget("2024-01"), 50000)

    def test_summary_boundary_and_rounding(self):
        empty = self.service.summary("2024-01", 3)
        self.assertIsNone(empty.usage_rate)
        self.assertEqual(empty.over_budget_by, 0)
        for budget, excess in ((30000, 0), (15000, 0), (14999, 1)):
            self.service.set_budget("2024-01", budget)
            report = self.service.summary("2024-01", 3)
            self.assertEqual(report.usage_rate, Decimal(1500000) / budget)
            self.assertEqual(report.over_budget_by, excess)
        self.assertEqual(f"{report.usage_rate:.1f}", "100.0")

    def test_interactive_and_csv_fields_match(self):
        responses = ["expense", "food", "15000", "점심", "meal, work, meal"]
        with patch("builtins.input", side_effect=responses), redirect_stdout(io.StringIO()):
            details = ask_details({"food"})
        source = self.files.directory / "input.csv"
        source.write_text('date,type,category,amount,memo,tags\n'
                          '2024-01-15,expense,food,15000,점심,"meal, work, meal"\n', encoding="utf-8")
        row, = csv_transactions(source, {"food"})
        self.assertEqual(details.tags, ("meal", "work"))
        self.assertEqual(details, TransactionDetails(row.type, row.amount, row.category, row.memo, row.tags))

    def test_rule_and_category_stores(self):
        self.service.add_category("rent")
        details = TransactionDetails("expense", 100, "rent")
        for day in (0, 32, True, 2.5):
            with self.assertRaises(LedgerError):
                self.service.add_rule(day, details)
        self.assertEqual(self.service.rules(), [])
        rule = self.service.add_rule(31, details)
        reopened = LedgerService(self.files)
        self.assertEqual(reopened.rules(), [rule])
        with self.assertRaises(LedgerError):
            reopened.remove_category("rent")
        reopened.remove_rule(rule.id)
        reopened.remove_category("rent")
        self.assertEqual(self.service.categories(), {"food"})
        self.assertEqual(self.service.rules(), [])

    def test_invalid_category_cannot_be_saved(self):
        before = self.files.transactions.read_bytes()
        with self.assertRaises(LedgerError):
            self.service.add("2024-01-15", TransactionDetails("income", 1, "unknown"))
        self.assertEqual(before, self.files.transactions.read_bytes())
