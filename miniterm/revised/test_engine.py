"""Run from the MiniTerm folder with: python -m unittest test_engine -v
Copy command_engine.py and this file next to plugin_manager.py first."""
import unittest
import webbrowser
import command_engine as ce


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.out = []
        self.opened = []
        self._orig = webbrowser.open
        webbrowser.open = lambda url, *a, **k: self.opened.append(url)
        self.engine = ce.CommandEngine(self.out.append, None)

    def tearDown(self):
        webbrowser.open = self._orig

    def run_cmd(self, line):
        self.out.clear()
        self.engine.execute(line)
        return " ".join(str(x) for x in self.out)

    def test_calc_basic(self):
        self.assertEqual(self.run_cmd("calc 2+3*4"), "14")

    def test_calc_division_by_zero(self):
        self.assertIn("division by zero", self.run_cmd("calc 10/0"))

    def test_calc_refuses_code(self):
        msg = self.run_cmd("calc __import__('os').system('echo hi')")
        self.assertIn("only basic arithmetic", msg)

    def test_calc_huge_exponent(self):
        self.assertIn("too large", self.run_cmd("calc 2**9999999"))

    def test_calc_unclosed_bracket_is_friendly(self):
        msg = self.run_cmd("calc (1+2")
        self.assertIn("incomplete or invalid", msg)
        self.assertNotIn("<unknown>", msg)

    def test_open_plain_domain(self):
        self.run_cmd("open example.com")
        self.assertEqual(self.opened, ["https://example.com"])

    def test_open_full_url(self):
        self.run_cmd("open http://example.com/a")
        self.assertEqual(self.opened, ["http://example.com/a"])

    def test_open_rejects_javascript(self):
        msg = self.run_cmd("open javascript:alert(1)")
        self.assertEqual(self.opened, [])
        self.assertIn("valid http or https", msg)

    def test_open_rejects_ftp_and_empty_host(self):
        self.run_cmd("open ftp://example.com")
        self.run_cmd("open https://")
        self.assertEqual(self.opened, [])

    def test_unknown_command(self):
        self.assertIn("Unknown command", self.run_cmd("foo"))


if __name__ == "__main__":
    unittest.main()
