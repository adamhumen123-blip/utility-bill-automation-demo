import unittest
import tempfile
from pathlib import Path
from streamlit.testing.v1 import AppTest

class DashboardTests(unittest.TestCase):
    def test_initial_render(self):
        app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"professional/dashboard.py")).run(timeout=30)
        self.assertEqual(len(app.exception),0)
        self.assertEqual(app.title[0].value,"Utility Bill Automation")

    def test_result_filter_download_and_clear(self):
        from professional.core import parse
        from professional.excel import export_workbook
        from test_professional import BILL
        rows = [dict(parse(BILL), source_id=1)]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.xlsx"
            export_workbook(rows, path)
            app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/"professional/dashboard.py"))
            app.session_state["result"] = (rows, path.read_bytes())
            app.run(timeout=30)
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(app.metric[0].value, "1")
            app.selectbox[0].select("review").run()
            self.assertEqual(len(app.exception), 0)
            app.button[-1].click().run()
            self.assertNotIn("result", app.session_state)
