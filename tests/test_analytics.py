import unittest
from professional.analytics import analyze, month_key

class AnalyticsTests(unittest.TestCase):
    def test_month(self):
        self.assertEqual(month_key("Jan 2026"),"2026-01")
        self.assertIsNone(month_key("2026-13"))
    def test_separation_and_alert(self):
        rows=[dict(status="accepted",period=f"2026-0{i}",amount=str(a),currency="USD",provider="P",account="A",source_id=i) for i,a in enumerate([100,100,100,160],1)]
        rows.append(dict(rows[0],currency="EUR",source_id=5))
        rows.append(dict(rows[0],status="review",amount="9999"))
        result=analyze(rows)
        self.assertEqual(len(result["monthly"]),5)
        self.assertEqual(len(result["alerts"]),1)
        self.assertEqual(result["alerts"][0]["source_id"],4)
