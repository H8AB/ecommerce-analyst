import io
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from analyze import aggregate, calc, load, load_stream, make_report, money


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load(ROOT / "examples" / "sample-operations.csv")

    def test_site_contribution_and_currency_separation(self):
        groups = aggregate(self.rows, ("platform", "site", "currency", "period"))
        self.assertEqual(calc(groups[("Amazon", "US", "USD", "2026-09")])["contribution"], 3820)
        self.assertEqual(calc(groups[("Amazon", "US", "USD", "2026-10")])["contribution"], 2320)
        self.assertEqual(calc(groups[("Shopee", "MY", "MYR", "2026-09")])["contribution"], 14280)
        self.assertEqual(calc(groups[("Shopee", "MY", "MYR", "2026-10")])["contribution"], 17510)

    def test_report_marks_simulation_and_escapes_source(self):
        html = make_report(self.rows, "演示", "simulated", "<script>alert(1)</script>", "zh")
        self.assertIn("模拟案例 · 非真实市场结论", html)
        self.assertNotIn("<script>", html)
        self.assertIn("USD 2,320", html)
        self.assertIn("MYR 17,510", html)
        self.assertIn('class="bridge-chart"', html)
        self.assertNotIn("USD+MYR", html)

    def test_rejects_duplicate_grain(self):
        text = (ROOT / "examples" / "sample-operations.csv").read_text(encoding="utf-8")
        duplicate = text + text.splitlines()[1] + "\n"
        with self.assertRaisesRegex(ValueError, "duplicate grain"):
            load_stream(io.StringIO(duplicate))

    def test_observed_report_does_not_claim_simulation(self):
        html = make_report(self.rows, "经营诊断", "observed", "用户导出 2026-09 至 2026-10", "zh")
        self.assertIn("用户提供数据", html)
        self.assertNotIn("本报告只展示分析方法", html)
        self.assertNotIn("品类名称是演示映射", html)

    def test_recommendation_follows_actual_signals(self):
        rows = [dict(row) for row in self.rows]
        for row in rows:
            if row["platform"] == "Amazon" and row["period"] == "2026-10":
                row["ad_spend"] = 0
                row["cogs"] += 3000
        html = make_report(rows, "经营诊断", "simulated", "合成数据", "zh")
        self.assertIn("定位贡献下降的实际来源", html)
        self.assertNotIn("排查广告增量与转化下滑", html)

    def test_default_report_is_english_and_chinese_is_optional(self):
        html = make_report(self.rows, "Operating diagnosis", "simulated", "Synthetic records")
        self.assertIn('<html lang="en">', html)
        self.assertIn("Simulated example", html)
        self.assertIn("USD 2,320", html)
        self.assertIn("MYR 17,510", html)
        self.assertIn("Signed effects sum to USD -1,500", html)
        self.assertNotIn("经营诊断", html)
        with self.assertRaisesRegex(ValueError, "lang must be en or zh"):
            make_report(self.rows, "Test", "simulated", "Synthetic records", "fr")

    def test_zero_visits_with_orders_is_rejected(self):
        text = (ROOT / "examples" / "sample-operations.csv").read_text(encoding="utf-8")
        lines = text.splitlines()
        fields = lines[1].split(",")
        fields[6] = "0"
        lines[1] = ",".join(fields)
        with self.assertRaisesRegex(ValueError, "orders exceed visits"):
            load_stream(io.StringIO("\n".join(lines)))

    def test_money_preserves_fractional_amounts(self):
        from decimal import Decimal
        self.assertEqual(money(Decimal("12.34"), "USD"), "USD 12.34")


if __name__ == "__main__":
    unittest.main()
