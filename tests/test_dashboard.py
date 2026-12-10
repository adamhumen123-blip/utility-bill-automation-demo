import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

class DashboardTests(unittest.TestCase):
    def test_initial_render(self):
        app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"professional/dashboard.py")).run(timeout=30)
        self.assertEqual(len(app.exception),0)
        self.assertEqual(app.title[0].value,"Utility Bill Automation")
